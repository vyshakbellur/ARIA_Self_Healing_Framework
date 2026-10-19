"""Persistent, fail-closed reservation ledger for the user-approved $5 pilot.

Amounts are integer micro-USD. Adapters must reserve an upper bound BEFORE sending
a request, constrain request costs to that bound, and settle only verified usage.
Unknown outcomes retain their full reservation. This is not a provider billing cap.
"""

from contextlib import contextmanager
from pathlib import Path
import sqlite3

CAP_MICRO_USD = 5_000_000


def _amount(value):
    if type(value) is not int or value < 0:
        raise ValueError("cost must be a nonnegative integer micro-USD amount")


def initialize(path: Path):
    """Create once; never silently reset an existing ledger."""
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation prevents two initializers replacing the same authorization.
    with path.open("xb"):
        pass
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE budget (cap INTEGER NOT NULL)")
        db.execute("INSERT INTO budget VALUES (?)", (CAP_MICRO_USD,))
        db.execute("CREATE TABLE requests (id TEXT PRIMARY KEY, reserved INTEGER NOT NULL, "
                   "actual INTEGER, state TEXT NOT NULL)")


@contextmanager
def _transaction(path: Path):
    # mode=rw refuses to silently recreate a lost budget database.
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True, timeout=10)
    try:
        db.execute("BEGIN IMMEDIATE")
        caps = db.execute("SELECT cap FROM budget").fetchall()
        if caps != [(CAP_MICRO_USD,)]:
            raise RuntimeError("budget authorization changed or invalid")
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def reserve(path: Path, request_id: str, upper_bound: int, *, minimum_remaining=0,
            scope_prefix=None, scope_cap=None):
    _amount(upper_bound)
    _amount(minimum_remaining)
    if (scope_prefix is None) != (scope_cap is None):
        raise ValueError('Both scope prefix and cap required')
    if scope_cap is not None:
        _amount(scope_cap)
        if not isinstance(scope_prefix, str) or not scope_prefix or not request_id.startswith(scope_prefix):
            raise ValueError('Invalid budget scope')
    if not request_id or not upper_bound:
        raise ValueError("request id and positive reservation required")
    with _transaction(path) as db:
        if db.execute("SELECT 1 FROM requests WHERE state='overrun'").fetchone():
            raise RuntimeError("prior request exceeded reservation; manual review required")
        used = db.execute("SELECT COALESCE(SUM(COALESCE(actual,reserved)),0) FROM requests").fetchone()[0]
        if used + upper_bound + minimum_remaining > CAP_MICRO_USD:
            raise RuntimeError("pilot budget exhausted")
        if scope_cap is not None:
            scoped = db.execute('SELECT COALESCE(SUM(COALESCE(actual,reserved)),0) FROM requests '
                'WHERE substr(id,1,?)=?', (len(scope_prefix), scope_prefix)).fetchone()[0]
            if scoped + upper_bound > scope_cap:
                raise RuntimeError('case budget exhausted')
        db.execute("INSERT INTO requests VALUES (?,?,NULL,'reserved')", (request_id, upper_bound))


def settle(path: Path, request_id: str, actual: int):
    _amount(actual)
    overrun = False
    with _transaction(path) as db:
        row = db.execute("SELECT reserved,state FROM requests WHERE id=?", (request_id,)).fetchone()
        if row is None or row[1] != 'reserved':
            raise ValueError("unknown or already settled request")
        overrun = actual > row[0]
        db.execute("UPDATE requests SET actual=?,state=? WHERE id=?",
                   (actual, 'overrun' if overrun else 'settled', request_id))
    if overrun:
        raise RuntimeError("actual cost exceeded reservation; ledger frozen")


def summary(path: Path):
    with _transaction(path) as db:
        actual, reserved = db.execute(
            "SELECT COALESCE(SUM(actual),0), "
            "COALESCE(SUM(CASE WHEN actual IS NULL THEN reserved ELSE 0 END),0) FROM requests"
        ).fetchone()
        return {"cap_micro_usd": CAP_MICRO_USD, "actual_micro_usd": actual,
                "unsettled_reserved_micro_usd": reserved,
                "remaining_micro_usd": max(0, CAP_MICRO_USD - actual - reserved)}
