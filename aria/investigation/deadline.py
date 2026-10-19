"""Fail-closed dual-clock budgets; cannot cancel a suspended host/backend."""
import math
import time


class DeadlineGate:
    def __init__(self, batch_seconds=720, call_seconds=60, *, wall=time.time, monotonic=time.monotonic):
        if any(not math.isfinite(x) or x <= 0 for x in (batch_seconds, call_seconds)):
            raise ValueError("deadlines must be finite and positive")
        self.wall, self.monotonic = wall, monotonic
        self.batch_seconds, self.call_seconds = batch_seconds, call_seconds
        self.start = self.last = (wall(), monotonic())
        if any(not math.isfinite(x) for x in self.start):
            raise ValueError("initial clocks must be finite")
        self.closed_reason = None
        self.active = None

    def abort(self, reason):
        self.closed_reason = self.closed_reason or reason
        self.active = None

    def _now(self):
        now = (self.wall(), self.monotonic())
        if any(not math.isfinite(x) for x in now) or any(n < old for n, old in zip(now, self.last)):
            self.abort("clock_moved_backwards_or_invalid")
            raise RuntimeError(self.closed_reason)
        self.last = now
        return now

    def begin(self):
        if self.closed_reason:
            raise RuntimeError(self.closed_reason)
        if self.active is not None:
            raise RuntimeError("request already active")
        now = self._now()
        remaining = min(self.batch_seconds - (n-s) for n, s in zip(now, self.start))
        if remaining <= 0:
            self.abort("batch_deadline_exceeded")
            raise RuntimeError(self.closed_reason)
        stamp = {"wall": now[0], "monotonic": now[1], "timeout": min(self.call_seconds, remaining)}
        self.active = stamp.copy()
        return stamp

    def before_fetch(self, stamp):
        if self.closed_reason or self.active != stamp:
            raise RuntimeError(self.closed_reason or "request stamp mismatch")
        now = self._now()
        remaining = min(stamp["timeout"] - max(now[0]-stamp["wall"], now[1]-stamp["monotonic"]),
                        self.batch_seconds - max(n-s for n, s in zip(now, self.start)))
        if remaining <= 0:
            self.abort("pre_send_deadline_exceeded")
            raise RuntimeError(self.closed_reason)
        return remaining

    def finish(self, stamp):
        if self.active != stamp:
            raise RuntimeError("request stamp mismatch")
        now = self._now()
        elapsed = (now[0]-stamp["wall"], now[1]-stamp["monotonic"])
        batch = (now[0]-self.start[0], now[1]-self.start[1])
        late = max(elapsed) > stamp["timeout"] or max(batch) > self.batch_seconds
        self.active = None
        if late:
            self.abort("late_response")
        return {"wall_seconds": elapsed[0], "monotonic_seconds": elapsed[1],
                "batch_wall_seconds": batch[0], "batch_monotonic_seconds": batch[1], "late": late}


def guarded_fetch(gate, stamp, fetch, record):
    """Caller persists the request before this call, then always persists record."""
    try:
        record["socket_timeout"] = gate.before_fetch(stamp)
        record["raw"] = fetch(record["socket_timeout"])
        record["timing"] = gate.finish(stamp)
        if record["timing"]["late"]:
            raise RuntimeError("late response retained; batch closed")
        return record["raw"]
    except Exception as error:
        record["error"] = f"{type(error).__name__}: {error}"
        gate.abort("transport_or_timing_failure")
        raise
