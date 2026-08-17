"""撤销日志：用 JSON 文件记录每次移动，方便以后一键回滚。"""

import json
from pathlib import Path
from typing import Any


def append_action(log_path: Path, source: str, destination: str) -> None:
    """把一次移动追加到日志末尾。"""
    records = read_log(log_path)
    records.append({"source": source, "destination": destination})
    log_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


def read_log(log_path: Path) -> list[dict[str, Any]]:
    """读取全部历史移动记录；日志不存在时返回空列表。"""
    if not log_path.exists():
        return []
    return json.loads(log_path.read_text(encoding="utf-8"))


def clear_log(log_path: Path) -> None:
    """清空日志（撤销完成后调用）。"""
    log_path.write_text("[]", encoding="utf-8")
