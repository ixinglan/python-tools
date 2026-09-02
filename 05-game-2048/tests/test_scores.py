"""最高分存档测试。"""

from game2048.scores import load_high_score, save_high_score


def test_save_and_load(tmp_path):
    path = tmp_path / "highscore.json"
    save_high_score(500, path)
    assert load_high_score(path) == 500


def test_keeps_highest(tmp_path):
    path = tmp_path / "highscore.json"
    save_high_score(500, path)
    save_high_score(300, path)
    assert load_high_score(path) == 500


def test_missing_file_returns_zero(tmp_path):
    assert load_high_score(tmp_path / "none.json") == 0


def test_corrupt_file_returns_zero(tmp_path):
    path = tmp_path / "highscore.json"
    path.write_text("not-json", encoding="utf-8")
    assert load_high_score(path) == 0
