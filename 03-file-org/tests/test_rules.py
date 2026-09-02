"""规则模块测试：JSON/YAML 加载与关键词分类。"""

from pathlib import Path

from file_org.rules import classify, load_rules


def test_default_extension_rule():
    rules = load_rules()
    assert classify(Path("photo.PNG"), rules) == "图片"
    assert classify(Path("mystery.xyz"), rules) is None


def test_json_keyword_rule(tmp_path: Path):
    rules_file = tmp_path / "rules.json"
    rules_file.write_text('{"财务文件": ["invoice", ".pdf"]}', encoding="utf-8")
    rules = load_rules(rules_file)
    assert classify(Path("invoice-2026.pdf"), rules) == "财务文件"
    assert classify(Path("INVOICE-2026.png"), rules) == "财务文件"
    assert classify(Path("receipt.pdf"), rules) == "财务文件"


def test_yaml_rule_file(tmp_path: Path):
    rules_file = tmp_path / "rules.yaml"
    rules_file.write_text("备份文件:\n  - .bak\n  - final\n", encoding="utf-8")
    rules = load_rules(rules_file)
    assert classify(Path("backup.bak"), rules) == "备份文件"
    assert classify(Path("report-final.docx"), rules) == "备份文件"
