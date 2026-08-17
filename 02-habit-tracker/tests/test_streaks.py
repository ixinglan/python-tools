"""连续打卡计算的单元测试。"""

from datetime import date

from app.services.streaks import compute_streak


def test_streak_ends_today():
    dates = {date(2026, 8, 12), date(2026, 8, 13), date(2026, 8, 14)}
    assert compute_streak(dates, today=date(2026, 8, 14)) == 3


def test_today_not_checked_uses_yesterday():
    dates = {date(2026, 8, 12), date(2026, 8, 13)}
    assert compute_streak(dates, today=date(2026, 8, 14)) == 2


def test_broken_streak_restarts():
    dates = {date(2026, 8, 10), date(2026, 8, 12), date(2026, 8, 13)}
    assert compute_streak(dates, today=date(2026, 8, 14)) == 2


def test_no_checks():
    assert compute_streak(set(), today=date(2026, 8, 14)) == 0
