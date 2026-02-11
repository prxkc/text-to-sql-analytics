from __future__ import annotations

import logging
import time

from src.utils import configure_logging, stable_hash, timer


def test_configure_logging_sets_root_level() -> None:
    configure_logging("DEBUG")
    assert logging.getLogger().level in (logging.DEBUG, logging.NOTSET)


def test_stable_hash_is_deterministic() -> None:
    left = stable_hash("same-input")
    right = stable_hash("same-input")

    assert left == right
    assert len(left) == 64


def test_timer_context_manager_returns_start_time() -> None:
    with timer() as started:
        time.sleep(0.001)

    assert isinstance(started, float)
