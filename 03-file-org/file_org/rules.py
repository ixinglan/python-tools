"""分类规则：把文件扩展名映射到目标文件夹名。"""

import json
from pathlib import Path


# 默认规则：扩展名使用小写形式存储，匹配时统一转小写
DEFAULT_RULES: dict[str, set[str]] = {
    "图片": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp"},
    "文档": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".md", ".csv"},
    "音视频": {".mp3", ".mp4", ".mov", ".avi", ".mkv", ".wav", ".flac"},
    "压缩包": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "代码": {".py", ".js", ".ts", ".html", ".css", ".json", ".yaml", ".yml", ".sql"},
    "安装包": {".dmg", ".pkg", ".exe", ".msi", ".apk"},
}


def load_rules(rules_file: Path | None = None) -> dict[str, set[str]]:
    """加载规则。

    支持传入 JSON 文件覆盖/扩展默认规则，JSON 格式：
      {"视频剪辑": [".prproj", ".aep"]}

    没有传文件时直接返回默认规则。
    """
    rules = {name: set(extensions) for name, extensions in DEFAULT_RULES.items()}
    if rules_file is None:
        return rules

    data = json.loads(rules_file.read_text(encoding="utf-8"))
    for folder_name, extensions in data.items():
        # 用户写的扩展名可能带大写，统一转小写存储
        rules[folder_name] = {str(ext).lower() for ext in extensions}
    return rules


def classify(path: Path, rules: dict[str, set[str]]) -> str | None:
    """根据扩展名判断文件属于哪个分类；无法识别时返回 None。"""
    extension = path.suffix.lower()
    for folder_name, extensions in rules.items():
        if extension in extensions:
            return folder_name
    return None
