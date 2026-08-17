# 03 文件管家（File Organizer）

一个命令行工具：把"下载文件夹/桌面"里乱七八糟的文件，按扩展名自动分类到 `图片/`、`文档/`、`压缩包/` 等子文件夹。它默认只预览不移动，确认无误后加 `--apply` 执行，随时可以用 `rollback` 撤销。

## 技术栈

- Python 标准库 `pathlib`：现代、面向对象的文件路径操作方式
- Typer：命令行参数与帮助文档
- pytest：单元测试，保证整理逻辑不破坏文件

## 快速开始

```bash
cd 03-file-org
uv sync

# 先预览（安全模式，不会移动任何文件）
uv run file-org run ~/Downloads

# 确认后真正整理
uv run file-org run ~/Downloads --apply

# 后悔了？一键撤销
uv run file-org rollback ~/Downloads
```

## 阶段路线图

### 阶段 0：项目骨架（已完成）

- 学习目标：CLI 项目结构、pyproject 打包配置

### 阶段 1：核心整理（已完成）

- 学习目标：`pathlib` 遍历目录、文件重命名、重名冲突处理、dry-run 预览、撤销日志
- 产出：整理、预览、撤销三条完整链路，配有 pytest 测试
- 尝试练习：给整理命令加 `--verbose`，输出每个文件移动的原因

### 阶段 2：自定义规则

- 学习目标：配置文件设计、JSON 读写、规则合并
- 产出：用 `--rules my-rules.json` 自定义分类
- 尝试练习：支持 YAML 格式规则，按文件名关键词（如 `invoice`）分类

### 阶段 3：智能整理

- 学习目标：哈希算法、批量去重、按日期归档
- 产出：`dedupe` 命令找出重复文件；支持按"年/月"子目录归档

### 阶段 4：发布

- 学习目标：打包成可安装命令、完善错误处理、覆盖率测试
- 产出：`uv build` 后全局安装使用

## 项目结构

```text
file_org/
  rules.py       分类规则
  organizer.py   核心整理逻辑
  undo_log.py    撤销日志
  cli.py         命令行入口
tests/           单元测试
```

## 复杂逻辑流程图

[查看 AST 自动生成的流程图](docs/flowcharts.md)，重点看 `organize_folder` 的完整整理流程。
