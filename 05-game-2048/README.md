# 05 2048 游戏

用 pygame 写一个能玩的 2048。游戏核心逻辑（移动、合并、胜负判断）是纯 Python，不依赖 pygame，所以可以写单元测试；界面层单独放一个文件，负责窗口、绘制和键盘。

## 技术栈

- [pygame](https://www.pygame.org/)：Python 最经典的 2D 游戏库
- 纯 Python 逻辑层：类、数据结构、算法

## 快速开始

```bash
cd 05-game-2048
uv sync
uv run game-2048
```

操作方式：方向键或 WASD 移动，U 撤销一步，R 重新开始，Q 退出。

打包成独立应用：

```bash
uv run pyinstaller game2048.spec
open dist/game-2048
```

## 阶段路线图

### 阶段 0：项目骨架（已完成）

- 学习目标：pygame 窗口、事件循环、FPS

### 阶段 1：核心玩法逻辑（已完成）

- 学习目标：数据结构和算法：列表压缩、相同数字合并、二维数组读写
- 产出：可在终端单元测试的完整棋盘逻辑

### 阶段 2：界面与交互（已完成）

- 学习目标：绘制、键盘事件、状态显示
- 产出：完整可玩的桌面游戏，带分数和游戏结束提示

### 阶段 3：产品化打磨（已完成）

- 学习目标：持久化、动画、声音
- 产出：最高分 JSON 存档、新方块出现动画、运行时生成音效、撤销一步

### 阶段 4：打包发布（已完成）

- 学习目标：用 PyInstaller 打包成独立应用
- 产出：`game2048.spec` + `uv run pyinstaller game2048.spec` 生成可分发程序

## 项目结构

```text
game2048/
  board.py  核心逻辑（可测试）
  game.py   pygame 界面
  scores.py 最高分存档
  sounds.py 音效生成与播放
  main.py   入口
tests/      逻辑测试
```

## 复杂逻辑流程图

[查看 AST 自动生成的流程图](docs/flowcharts.md)，重点看 `merge_line` 和 `move` 的合并算法。
