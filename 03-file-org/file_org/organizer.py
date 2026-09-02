"""核心整理逻辑：与命令行无关，方便测试和复用。"""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

from . import undo_log
from .rules import classify, load_rules


@dataclass
class MoveAction:
    """一次"计划中/已执行"的文件移动。"""

    source: Path
    destination: Path
    status: str  # "计划" 表示 dry-run，只预览不执行；"已移动" 表示真的移动了


def build_destination(source: Path, target_dir: Path) -> Path:
    """计算目标路径，并处理重名冲突：加 (1)、(2) 后缀。"""
    candidate = target_dir / source.name
    counter = 1
    while candidate.exists():
        # 例如 photo.png 冲突后变成 photo (1).png
        candidate = target_dir / f"{source.stem} ({counter}){source.suffix}"
        counter += 1
    return candidate


def organize_folder(
    directory: Path,
    rules_file: Optional[Path] = None,
    dry_run: bool = True,
    log_path: Optional[Path] = None,
) -> list[MoveAction]:
    """整理一个文件夹，返回全部动作列表。

    dry_run=True 只打印计划，不真正移动文件（默认，安全）；
    dry_run=False 执行移动，并把动作写进撤销日志。
    """
    rules = load_rules(rules_file)
    actions: list[MoveAction] = []

    for path in sorted(directory.iterdir()):
        # 跳过文件夹、隐藏文件（以 . 开头）、以及本工具生成的日志
        if path.is_dir() or path.name.startswith("."):
            continue
        if log_path and path.resolve() == log_path.resolve():
            continue

        folder_name = classify(path, rules)
        if folder_name is None:
            # 不认识扩展名的文件保持原位，绝不动它
            continue

        target_dir = directory / folder_name
        destination = build_destination(path, target_dir)
        if dry_run:
            actions.append(MoveAction(source=path, destination=destination, status="计划"))
            continue

        # 真正执行：先建分类目录，再移动文件
        target_dir.mkdir(parents=True, exist_ok=True)
        path.rename(destination)
        actions.append(MoveAction(source=path, destination=destination, status="已移动"))
        if log_path:
            undo_log.append_action(log_path, str(path), str(destination))

    return actions


def undo(log_path: Path) -> list[MoveAction]:
    """根据日志把文件移回原位置，然后清空日志。"""
    records = undo_log.read_log(log_path)
    actions: list[MoveAction] = []
    for record in reversed(records):
        source = Path(record["source"])
        destination = Path(record["destination"])
        # 目标还在才需要移回；用户手动删掉的文件直接跳过
        if destination.exists():
            source.parent.mkdir(parents=True, exist_ok=True)
            destination.rename(source)
            actions.append(MoveAction(source=destination, destination=source, status="已撤销"))
    undo_log.clear_log(log_path)
    return actions


def archive_by_month(
    directory: Path,
    dry_run: bool = True,
    log_path: Optional[Path] = None,
) -> list[MoveAction]:
    """按文件修改时间归档：把文件移到 YYYY-MM/ 子文件夹。

    与 organize_folder 共用 MoveAction 和撤销日志，保持撤销能力一致。
    """
    actions: list[MoveAction] = []
    for path in sorted(directory.iterdir()):
        if path.is_dir() or path.name.startswith("."):
            continue
        if log_path and path.resolve() == log_path.resolve():
            continue

        # 用文件系统保存的修改时间归档
        modified = path.stat().st_mtime
        month_dir = directory / datetime.fromtimestamp(modified).strftime("%Y-%m")
        destination = build_destination(path, month_dir)

        if dry_run:
            actions.append(MoveAction(source=path, destination=destination, status="计划"))
            continue
        month_dir.mkdir(parents=True, exist_ok=True)
        path.rename(destination)
        actions.append(MoveAction(source=path, destination=destination, status="已移动"))
        if log_path:
            undo_log.append_action(log_path, str(path), str(destination))
    return actions
