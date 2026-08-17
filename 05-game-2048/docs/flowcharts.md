## merge_line

```mermaid
flowchart TD
    n1["开始: merge_line()"]
    n2["tiles = [value for value in line if v..."]
    n3["merged: list[int] = []"]
    n4["gained = 0"]
    n5["index = 0"]
    n6{循环条件: while index < len(tiles)}
    n7{条件: index + 1 < len(tiles) and tiles[...}
    n8["merged.append(tiles[index] * 2)"]
    n9["gained += tiles[index] * 2"]
    n10["index += 2"]
    n11["merged.append(tiles[index])"]
    n12["index += 1"]
    n13["循环结束，继续向后执行"]
    n14["merged += [0] * (len(line) - len(merg..."]
    n15(["返回: (merged, gained)"])
    n16["结束"]
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n8 --> n9
    n9 --> n10
    n11 --> n12
    n7 -->|是| n8
    n7 -->|否| n11
    n6 -->|进入循环| n7
    n10 -->|回到条件| n6
    n12 -->|回到条件| n6
    n6 -->|循环结束| n13
    n5 --> n6
    n13 --> n14
    n14 --> n15
    n15 --> n16
```

## move

```mermaid
flowchart TD
    n1["开始: move()"]
    n2["lines: list[list[int]] = []"]
    n3{条件: direction == 'left'}
    n4["lines = [list(row) for row in self.grid]"]
    n5{条件: direction == 'right'}
    n6["lines = [list(reversed(row)) for row ..."]
    n7{条件: direction == 'up'}
    n8["lines = [[self.grid[r][c] for r in ra..."]
    n9{条件: direction == 'down'}
    n10["lines = [[self.grid[SIZE - 1 - r][c] ..."]
    n11(["抛出异常"])
    n12["moved = False"]
    n13["new_lines: list[list[int]] = []"]
    n14{循环条件: for line in lines}
    n15["merged_line, gained = self.merge_line..."]
    n16{条件: merged_line != line}
    n17["moved = True"]
    n18["self.score += gained"]
    n19["new_lines.append(merged_line)"]
    n20["循环结束，继续向后执行"]
    n21{条件: not moved}
    n22(["返回: False"])
    n23{条件: direction in ('left', 'right')}
    n24{循环条件: for r in range(SIZE)}
    n25["self.grid[r] = list(reversed(new_line..."]
    n26["循环结束，继续向后执行"]
    n27{循环条件: for c in range(SIZE)}
    n28{循环条件: for r in range(SIZE)}
    n29["source_index = SIZE - 1 - r if direct..."]
    n30["self.grid[r][c] = new_lines[c][source..."]
    n31["循环结束，继续向后执行"]
    n32["循环结束，继续向后执行"]
    n33{条件: spawn}
    n34["self.add_random_tile()"]
    n35["self.game_over = not self.can_move()"]
    n36(["返回: True"])
    n37["结束"]
    n9 -->|是| n10
    n9 -->|否| n11
    n7 -->|是| n8
    n7 -->|否| n9
    n5 -->|是| n6
    n5 -->|否| n7
    n3 -->|是| n4
    n3 -->|否| n5
    n2 --> n3
    n4 --> n12
    n6 --> n12
    n8 --> n12
    n10 --> n12
    n12 --> n13
    n16 -->|是| n17
    n15 --> n16
    n17 --> n18
    n16 --> n18
    n18 --> n19
    n14 -->|进入循环| n15
    n19 -->|回到条件| n14
    n14 -->|循环结束| n20
    n13 --> n14
    n21 -->|是| n22
    n20 --> n21
    n24 -->|进入循环| n25
    n25 -->|回到条件| n24
    n24 -->|循环结束| n26
    n29 --> n30
    n28 -->|进入循环| n29
    n30 -->|回到条件| n28
    n28 -->|循环结束| n31
    n27 -->|进入循环| n28
    n31 -->|回到条件| n27
    n27 -->|循环结束| n32
    n23 -->|是| n24
    n23 -->|否| n27
    n21 --> n23
    n33 -->|是| n34
    n26 --> n33
    n32 --> n33
    n34 --> n35
    n33 --> n35
    n35 --> n36
    n11 --> n37
    n22 --> n37
    n36 --> n37
```

## can_move

```mermaid
flowchart TD
    n1["开始: can_move()"]
    n2{条件: self.empty_cells()}
    n3(["返回: True"])
    n4{循环条件: for r in range(SIZE)}
    n5{循环条件: for c in range(SIZE)}
    n6["current = self.grid[r][c]"]
    n7{条件: c + 1 < SIZE and self.grid[r][c +...}
    n8(["返回: True"])
    n9{条件: r + 1 < SIZE and self.grid[r + 1]...}
    n10(["返回: True"])
    n11["循环结束，继续向后执行"]
    n12["循环结束，继续向后执行"]
    n13(["返回: False"])
    n14["结束"]
    n2 -->|是| n3
    n7 -->|是| n8
    n6 --> n7
    n9 -->|是| n10
    n7 --> n9
    n5 -->|进入循环| n6
    n9 -->|回到条件| n5
    n5 -->|循环结束| n11
    n4 -->|进入循环| n5
    n11 -->|回到条件| n4
    n4 -->|循环结束| n12
    n2 --> n4
    n12 --> n13
    n3 --> n14
    n8 --> n14
    n10 --> n14
    n13 --> n14
```
