"""重复文件查找：先按文件大小粗筛，再按内容哈希确认。"""

import hashlib
from pathlib import Path


def file_sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """计算文件 SHA-256 哈希（分块读取，避免大文件占满内存）。"""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicate_groups(directory: Path) -> list[list[Path]]:
    """返回内容完全相同的文件分组。

    优化思路：先按文件大小分组；只有同大小的文件才值得继续算哈希。
    文件很小但很多时哈希开销仍存在，所以大小分组能显著提速。
    """
    # 第一步：跳过文件夹和隐藏文件，按大小收集
    by_size: dict[int, list[Path]] = {}
    for path in directory.iterdir():
        if path.is_dir() or path.name.startswith("."):
            continue
        by_size.setdefault(path.stat().st_size, []).append(path)

    # 第二步：同大小文件再按内容哈希分组
    groups: list[list[Path]] = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue  # 只有一份，不可能重复
        by_hash: dict[str, list[Path]] = {}
        for path in paths:
            by_hash.setdefault(file_sha256(path), []).append(path)
        for duplicates in by_hash.values():
            if len(duplicates) > 1:
                groups.append(duplicates)
    return groups
