"""预算模块测试。"""

from expense_tracker import budget


def test_save_and_load_budget(tmp_path, monkeypatch):
    # 把预算文件重定向到临时目录，避免污染真实数据
    fake_file = tmp_path / "budgets.json"
    monkeypatch.setattr(budget, "BUDGET_FILE", fake_file)

    budget.save_budget("2026-08", 3000)
    assert budget.get_budget(2026, 8) == 3000
    assert budget.get_budget(2026, 9) is None
