"""整理逻辑测试：不碰真实文件夹，全部使用 pytest 的临时目录。"""

from pathlib import Path

from file_org.organizer import organize_folder
from file_org.organizer import archive_by_month


def make_files(directory: Path) -> None:
    """在临时目录里造几个测试文件。"""
    (directory / "photo.png").write_text("fake image", encoding="utf-8")
    (directory / "notes.md").write_text("# notes", encoding="utf-8")
    (directory / "unknown.xyz").write_text("?", encoding="utf-8")


def test_dry_run_does_not_move(tmp_path: Path) -> None:
    make_files(tmp_path)
    actions = organize_folder(tmp_path, dry_run=True)
    assert all(action.status == "计划" for action in actions)
    # 原文件一个都不能少
    assert (tmp_path / "photo.png").exists()
    assert (tmp_path / "notes.md").exists()


def test_apply_moves_known_files(tmp_path: Path) -> None:
    make_files(tmp_path)
    actions = organize_folder(tmp_path, dry_run=False)
    assert (tmp_path / "图片" / "photo.png").exists()
    assert (tmp_path / "文档" / "notes.md").exists()
    # 未知扩展名保持原位置
    assert (tmp_path / "unknown.xyz").exists()
    assert len(actions) == 2


def test_duplicate_name_gets_suffix(tmp_path: Path) -> None:
    """目标目录已有同名文件时，新文件自动加 (1)。"""
    make_files(tmp_path)
    (tmp_path / "图片").mkdir()
    (tmp_path / "图片" / "photo.png").write_text("old", encoding="utf-8")
    organize_folder(tmp_path, dry_run=False)
    assert (tmp_path / "图片" / "photo (1).png").exists()


def test_undo_restores_files(tmp_path: Path) -> None:
    make_files(tmp_path)
    log_path = tmp_path / ".file-org-undo.json"
    organize_folder(tmp_path, dry_run=False, log_path=log_path)
    from file_org.organizer import undo

    actions = undo(log_path)
    assert len(actions) == 2
    assert (tmp_path / "photo.png").exists()
    assert (tmp_path / "notes.md").exists()


def test_archive_by_month(tmp_path: Path) -> None:
    """归档按修改时间进入 YYYY-MM 目录。"""
    (tmp_path / "old.log").write_text("old", encoding="utf-8")
    archive_by_month(tmp_path, dry_run=False)
    # 刚创建的临时文件修改时间是今天，应该进入当前年月目录
    import datetime

    month_dir = datetime.date.today().strftime("%Y-%m")
    assert (tmp_path / month_dir / "old.log").exists()
