import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest

from aria.experiments.paid_budget import initialize, reserve, settle, summary


@pytest.fixture
def ledger(tmp_path):
    path = tmp_path / 'budget.sqlite'
    initialize(path)
    return path


def test_settlement_releases_only_unused_reservation(ledger):
    reserve(ledger, 'one', 200_000)
    settle(ledger, 'one', 15_000)
    assert summary(ledger)['remaining_micro_usd'] == 4_985_000
    with pytest.raises(ValueError):
        settle(ledger, 'one', 0)


def test_unknown_outcome_keeps_reservation_and_cannot_reset(ledger):
    reserve(ledger, 'timeout', 5_000_000)
    with pytest.raises(RuntimeError):
        reserve(ledger, 'retry', 1)
    with pytest.raises(FileExistsError):
        initialize(ledger)
    assert summary(ledger)['remaining_micro_usd'] == 0


def test_duplicate_request_rejected(ledger):
    reserve(ledger, 'same', 100)
    with pytest.raises(sqlite3.IntegrityError):
        reserve(ledger, 'same', 100)
    assert summary(ledger)['unsettled_reserved_micro_usd'] == 100


def test_overrun_recorded_and_freezes_future_calls(ledger):
    reserve(ledger, 'bad-estimate', 100)
    with pytest.raises(RuntimeError):
        settle(ledger, 'bad-estimate', 101)
    assert summary(ledger)['actual_micro_usd'] == 101
    with pytest.raises(RuntimeError):
        reserve(ledger, 'next', 1)


@pytest.mark.parametrize('amount', [-1, True, 1.1, '10'])
def test_invalid_amounts_rejected(ledger, amount):
    with pytest.raises(ValueError):
        reserve(ledger, 'invalid', amount)


def test_missing_ledger_never_recreated(tmp_path):
    path = tmp_path / 'missing.sqlite'
    with pytest.raises(sqlite3.OperationalError):
        reserve(path, 'oops', 1)
    assert not path.exists()


def test_parallel_reservations_cannot_overspend(ledger):
    def attempt(i):
        try:
            reserve(ledger, str(i), 1_000_000)
            return True
        except RuntimeError:
            return False
    with ThreadPoolExecutor(max_workers=8) as pool:
        assert sum(pool.map(attempt, range(8))) == 5
    assert summary(ledger)['remaining_micro_usd'] == 0
