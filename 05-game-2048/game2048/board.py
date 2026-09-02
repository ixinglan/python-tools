"""2048 核心逻辑。

这个模块不依赖 pygame，保证任何环境下都能测试。
"""

import random
from dataclasses import dataclass, field
from typing import Optional


SIZE = 4  # 棋盘是 4x4


@dataclass
class Board:
    """2048 棋盘：负责方块生成、移动、合并、胜负判断。"""

    grid: list[list[int]] = field(default_factory=lambda: [[0] * SIZE for _ in range(SIZE)])
    score: int = 0
    game_over: bool = False
    # 最近一次生成新方块的位置，界面用它做"出现"动画
    last_spawn: Optional[tuple[int, int]] = None
    # 撤销栈：保存每次移动前的 (grid, score)
    _history: list[tuple[list[list[int]], int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        """初始化后自动生成两个起始方块。"""
        if self.score == 0 and not any(any(row) for row in self.grid):
            self.add_random_tile()
            self.add_random_tile()

    def empty_cells(self) -> list[tuple[int, int]]:
        """返回所有空格子的坐标 [(行, 列), ...]。"""
        return [(r, c) for r in range(SIZE) for c in range(SIZE) if self.grid[r][c] == 0]

    def add_random_tile(self) -> Optional[tuple[int, int]]:
        """在一个随机空格子里生成 2（90%）或 4（10%），返回坐标。"""
        empty = self.empty_cells()
        if not empty:
            return None
        row, col = random.choice(empty)
        self.grid[row][col] = 2 if random.random() < 0.9 else 4
        self.last_spawn = (row, col)
        return self.last_spawn

    @staticmethod
    def merge_line(line: list[int]) -> tuple[list[int], int]:
        """处理一行/一列：把数字推到一端，相同的数字合并。

        返回 (合并后的行, 本次合并得到的分数)。
        例如 [2, 2, 4, 0] -> ([4, 4, 0, 0], 4)
        """
        # 第一步：去掉所有 0，让数字"挤"在一起
        tiles = [value for value in line if value != 0]
        merged: list[int] = []
        gained = 0

        # 第二步：相邻且相同的数字合并成它们的和
        index = 0
        while index < len(tiles):
            if index + 1 < len(tiles) and tiles[index] == tiles[index + 1]:
                merged.append(tiles[index] * 2)
                gained += tiles[index] * 2
                index += 2  # 合并过的一对数字直接跳过
            else:
                merged.append(tiles[index])
                index += 1

        # 第三步：补 0，让行长度始终等于 SIZE
        merged += [0] * (len(line) - len(merged))
        return merged, gained

    def move(self, direction: str, spawn: bool = True) -> bool:
        """向 direction 方向滑动：up / down / left / right。

        返回 True 表示棋盘发生了变化（需要生成新方块），
        返回 False 表示该方向无法移动（按错方向不会浪费方块）。
        spawn=False 时移动后不生成新方块，方便单元测试验证移动结果。
        """
        # 记录移动前的状态，用于撤销
        score_before_move = self.score
        grid_before_move = [list(row) for row in self.grid]

        # 把棋盘按方向取出"一行行"来处理
        lines: list[list[int]] = []
        if direction == "left":
            lines = [list(row) for row in self.grid]
        elif direction == "right":
            lines = [list(reversed(row)) for row in self.grid]
        elif direction == "up":
            lines = [[self.grid[r][c] for r in range(SIZE)] for c in range(SIZE)]
        elif direction == "down":
            lines = [[self.grid[SIZE - 1 - r][c] for r in range(SIZE)] for c in range(SIZE)]
        else:
            raise ValueError(f"未知方向: {direction}")

        moved = False
        new_lines: list[list[int]] = []
        for line in lines:
            merged_line, gained = self.merge_line(line)
            # 行内容变了才算真正移动
            if merged_line != line:
                moved = True
            self.score += gained
            new_lines.append(merged_line)

        if not moved:
            return False

        self._history.append((grid_before_move, score_before_move))
        self._history = self._history[-10:]  # 最多保留最近 10 步

        # 把处理好的行写回 grid（up/down 需要转置回去）
        if direction in ("left", "right"):
            for r in range(SIZE):
                self.grid[r] = list(reversed(new_lines[r])) if direction == "right" else new_lines[r]
        else:
            for c in range(SIZE):
                for r in range(SIZE):
                    source_index = SIZE - 1 - r if direction == "down" else r
                    self.grid[r][c] = new_lines[c][source_index]

        if spawn:
            self.add_random_tile()
        self.game_over = not self.can_move()
        return True

    def undo(self) -> bool:
        """撤销上一步移动。成功返回 True。"""
        if not self._history:
            return False
        self.grid, self.score = self._history.pop()
        self.game_over = False
        return True

    def can_move(self) -> bool:
        """判断是否还有任何可移动/可合并的空间。"""
        if self.empty_cells():
            return True
        for r in range(SIZE):
            for c in range(SIZE):
                current = self.grid[r][c]
                # 右边或下边有相同数字就可以合并
                if c + 1 < SIZE and self.grid[r][c + 1] == current:
                    return True
                if r + 1 < SIZE and self.grid[r + 1][c] == current:
                    return True
        return False

    def __str__(self) -> str:
        """把棋盘格式化成易读文本，方便调试和测试输出。"""
        return "\n".join(" ".join(f"{value:5d}" for value in row) for row in self.grid)
