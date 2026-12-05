"""Тесты для all_methods/base_method.py."""
import time

import pytest

from all_methods import base_method
from all_methods.base_method import FrameOfLogic


class EndlessMethod(FrameOfLogic):
    """Режим для теста: сам по себе не заканчивается никогда."""

    def _should_continue(self):
        return True

    def worker(self):
        # Вместо сети просто ждём, пока не попросят остановиться.
        # Ограничение в 5 секунд — страховка, чтобы тест не завис.
        deadline = time.monotonic() + 5
        while not self.stop_event.is_set() and time.monotonic() < deadline:
            time.sleep(0.05)


def fake_ctrl_c(futures):
    """Подменяет as_completed: имитирует нажатие Ctrl+C."""
    raise KeyboardInterrupt


def test_ctrl_c_stops_threads_quickly(monkeypatch, tmp_path):
    # Не создаём настоящую папку downloads во время теста
    monkeypatch.setattr(base_method.m, "make_folder", lambda folder: tmp_path)
    monkeypatch.setattr(base_method.concurrent.futures, "as_completed",
                        fake_ctrl_c)
    method = EndlessMethod(prompt="")

    start = time.monotonic()
    with pytest.raises(KeyboardInterrupt):
        method.serc_process(threads_amount=3)
    elapsed = time.monotonic() - start

    assert method.stop_event.is_set()
    assert elapsed < 2
