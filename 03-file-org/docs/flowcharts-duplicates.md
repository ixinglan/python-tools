## find_duplicate_groups

```mermaid
flowchart TD
    n1["开始: find_duplicate_groups()"]
    n2["by_size: dict[int, list[Path]] = {}"]
    n3{循环条件: for path in directory.iterdir()}
    n4{条件: path.is_dir() or path.name.starts...}
    n5["其他语句: continue"]
    n6["by_size.setdefault(path.stat().st_siz..."]
    n7["循环结束，继续向后执行"]
    n8["groups: list[list[Path]] = []"]
    n9{循环条件: for (size, paths) in by_size.it...}
    n10{条件: len(paths) < 2}
    n11["其他语句: continue"]
    n12["by_hash: dict[str, list[Path]] = {}"]
    n13{循环条件: for path in paths}
    n14["by_hash.setdefault(file_sha256(path),..."]
    n15["循环结束，继续向后执行"]
    n16{循环条件: for duplicates in by_hash.values()}
    n17{条件: len(duplicates) > 1}
    n18["groups.append(duplicates)"]
    n19["循环结束，继续向后执行"]
    n20["循环结束，继续向后执行"]
    n21(["返回: groups"])
    n22["结束"]
    n4 -->|是| n5
    n5 --> n6
    n4 --> n6
    n3 -->|进入循环| n4
    n6 -->|回到条件| n3
    n3 -->|循环结束| n7
    n2 --> n3
    n7 --> n8
    n10 -->|是| n11
    n11 --> n12
    n10 --> n12
    n13 -->|进入循环| n14
    n14 -->|回到条件| n13
    n13 -->|循环结束| n15
    n12 --> n13
    n17 -->|是| n18
    n16 -->|进入循环| n17
    n18 -->|回到条件| n16
    n17 -->|回到条件| n16
    n16 -->|循环结束| n19
    n15 --> n16
    n9 -->|进入循环| n10
    n19 -->|回到条件| n9
    n9 -->|循环结束| n20
    n8 --> n9
    n20 --> n21
    n21 --> n22
```
