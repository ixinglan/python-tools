"""连续打卡天数计算。

这是一个"纯函数"模块：不碰数据库、不碰界面，
输入什么就输出什么，所以最容易写单元测试。
"""

from datetime import date, timedelta


def compute_streak(checked_dates: set[date], today: date | None = None) -> int:
    """计算当前连续打卡天数。

    规则：
      1. 今天已经打卡，从今天往前数连续天数；
      2. 今天还没打卡，从昨天往前数（给用户留出"今天还没打"的宽限）；
      3. 中断一天就重新计数。

    参数：
      checked_dates: 已经打过卡的全部日期集合
      today: 今天，不传则使用真实日期（测试时可以传入固定日期）
    """
    if today is None:
        today = date.today()

    # 今天没打卡就从昨天开始数，今天打卡了就从今天开始数
    cursor = today if today in checked_dates else today - timedelta(days=1)
    streak = 0

    # 从 cursor 开始每天往前推，只要当天在打卡集合里就 +1
    while cursor in checked_dates:
        streak += 1
        cursor -= timedelta(days=1)

    return streak


def recent_days(checked_dates: set[date], days: int = 14, today: date | None = None) -> list[dict]:
    """生成最近 N 天的打卡日历数据，供页面渲染。

    返回类似：
      [{"date": date(2026, 8, 1), "checked": True}, ...]
    """
    if today is None:
        today = date.today()
    return [
        {"date": today - timedelta(days=offset), "checked": (today - timedelta(days=offset)) in checked_dates}
        for offset in range(days)
    ]
