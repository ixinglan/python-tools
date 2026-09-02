"""重复文件查找测试。"""

from pathlib import Path

from file_org.duplicates import file_sha256, find_duplicate_groups


def test_find_duplicate_groups(tmp_path: Path):
    content = "hello world" * 100
    (tmp_path / "a.txt").write_text(content, encoding="utf-8")
    (tmp_path / "b.txt").write_text(content, encoding="utf-8")
    (tmp_path / "c.txt").write_text("different", encoding="utf-8")
    groups = find_duplicate_groups(tmp_path)
    assert len(groups) == 1
    assert len(groups[0]) == 2


def test_empty_dir_no_duplicates(tmp_path: Path):
    assert find_duplicate_groups(tmp_path) == []


def test_sha256_is_stable(tmp_path: Path):
    path = tmp_path / "file.bin"
    path.write_bytes(b"stable-content")
    assert file_sha256(path) == file_sha256(path)
