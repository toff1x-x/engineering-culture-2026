"""Вікно розмірів списку після спливання WINDOW_SECONDS (постмортем ЛР10)."""

from app.archive import WINDOW_SECONDS, RecentWindow


def test_observe_after_window_expired_does_not_divide_by_zero():
    window = RecentWindow()
    window._started -= WINDOW_SECONDS + 1

    results = [window.observe(5) for _ in range(9)]

    assert results == [None, None, 5.0] * 3


def test_observe_zero_sizes_gives_zero_average():
    window = RecentWindow()

    results = [window.observe(0) for _ in range(3)]

    assert results == [None, None, 0.0]
