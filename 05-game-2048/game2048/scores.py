"""最高分持久化：用 JSON 文件把最好成绩保存到本地。"""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DEFAULT_PATH = DATA_DIR / "highscore.json"


def load_high_score(path: Path = DEFAULT_PATH) -> int:
    """读取最高分；没有存档时返回 0。"""
    if not path.exists():
        return 0
    try:
        return int(json.loads(path.read_text(encoding="utf-8")).get("high_score", 0))
    except (ValueError, TypeError, json.JSONDecodeError):
        return 0


def save_high_score(score: int, path: Path = DEFAULT_PATH) -> None:
    """只有新分数更高才写入，否则保持原纪录。"""
    current = load_high_score(path)
    if score > current:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"high_score": score}, ensure_ascii=False), encoding="utf-8")
