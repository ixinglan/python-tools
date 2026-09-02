"""分类规则：扩展名 / 文件名关键词映射到目标文件夹名。"""

import json
from pathlib import Path

import yaml

# 默认规则：扩展名使用小写形式存储，匹配时统一转小写
DEFAULT_RULES: dict[str, set[str]] = {
    "图片": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp"},
    "文档": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".md", ".csv"},
    "音视频": {".mp3", ".mp4", ".mov", ".avi", ".mkv", ".wav", ".flac"},
    "压缩包": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "代码": {".py", ".js", ".ts", ".html", ".css", ".json", ".yaml", ".yml", ".sql"},
    "安装包": {".dmg", ".pkg", ".exe", ".msi", ".apk"},
}

# 规则条目有两种写法：
#   ".pdf"    表示扩展名规则，文件后缀匹配即命中
#   "invoice" 表示文件名关键词规则，文件名包含该词即命中


def load_rules(rules_file: Path | None = None) -> dict[str, set[str]]:
    """加载规则。

    支持传入 JSON 或 YAML 文件覆盖/扩展默认规则：
      {"视频剪辑": [".prproj", ".aep"], "财务文件": ["invoice", ".pdf"]}

    没有传文件时直接返回默认规则。
    """
    if rules_file is None:
        return {name: set(patterns) for name, patterns in DEFAULT_RULES.items()}

    # 根据后缀自动选择解析器：.yaml/.yml 用 PyYAML，其余按 JSON
    text = rules_file.read_text(encoding="utf-8")
    if rules_file.suffix.lower() in {".yaml", ".yml"}:
        data = yaml.safe_load(text)
    else:
        data = json.loads(text)

    # 自定义规则放在前面，默认规则补在后面：
    # 同一个文件同时命中自定义和默认规则时，用户自定义分类优先。
    rules: dict[str, set[str]] = {}
    for folder_name, patterns in data.items():
        rules[folder_name] = {str(pattern).lower() for pattern in patterns}
    for folder_name, patterns in DEFAULT_RULES.items():
        # setdefault：用户没定义同名分类时才使用默认值
        rules.setdefault(folder_name, set(patterns))
    return rules


def classify(path: Path, rules: dict[str, set[str]]) -> str | None:
    """判断文件属于哪个分类：先匹配扩展名，再匹配文件名关键词。

    返回 None 表示没有规则命中，调用方应该保持文件原样。
    """
    extension = path.suffix.lower()
    filename = path.name.lower()
    for folder_name, extensions in rules.items():
        for pattern in extensions:
            if pattern.startswith("."):
                # 扩展名规则
                if extension == pattern:
                    return folder_name
            else:
                # 文件名关键词规则（子串匹配）
                if pattern in filename:
                    return folder_name
    return None
