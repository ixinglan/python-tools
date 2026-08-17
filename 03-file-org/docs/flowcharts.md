## build_destination

```mermaid
flowchart TD
    n1["开始: build_destination()"]
    n2["candidate = target_dir / source.name"]
    n3["counter = 1"]
    n4{循环条件: while candidate.exists()}
    n5["candidate = target_dir / f'{source.st..."]
    n6["counter += 1"]
    n7["循环结束，继续向后执行"]
    n8(["返回: candidate"])
    n9["结束"]
    n2 --> n3
    n5 --> n6
    n4 -->|进入循环| n5
    n6 -->|回到条件| n4
    n4 -->|循环结束| n7
    n3 --> n4
    n7 --> n8
    n8 --> n9
```

## organize_folder

```mermaid
flowchart TD
    n1["开始: organize_folder()"]
    n2["rules = load_rules(rules_file)"]
    n3["actions: list[MoveAction] = []"]
    n4{循环条件: for path in sorted(directory.it...}
    n5{条件: path.is_dir() or path.name.starts...}
    n6["其他语句: continue"]
    n7{条件: log_path and path.resolve() == lo...}
    n8["其他语句: continue"]
    n9["folder_name = classify(path, rules)"]
    n10{条件: folder_name is None}
    n11["其他语句: continue"]
    n12["target_dir = directory / folder_name"]
    n13["destination = build_destination(path,..."]
    n14{条件: dry_run}
    n15["actions.append(MoveAction(source=path..."]
    n16["其他语句: continue"]
    n17["target_dir.mkdir(parents=True, exist_..."]
    n18["path.rename(destination)"]
    n19["actions.append(MoveAction(source=path..."]
    n20{条件: log_path}
    n21["undo_log.append_action(log_path, str(..."]
    n22["循环结束，继续向后执行"]
    n23(["返回: actions"])
    n24["结束"]
    n2 --> n3
    n5 -->|是| n6
    n7 -->|是| n8
    n6 --> n7
    n5 --> n7
    n8 --> n9
    n7 --> n9
    n10 -->|是| n11
    n9 --> n10
    n11 --> n12
    n10 --> n12
    n12 --> n13
    n15 --> n16
    n14 -->|是| n15
    n13 --> n14
    n16 --> n17
    n14 --> n17
    n17 --> n18
    n18 --> n19
    n20 -->|是| n21
    n19 --> n20
    n4 -->|进入循环| n5
    n21 -->|回到条件| n4
    n20 -->|回到条件| n4
    n4 -->|循环结束| n22
    n3 --> n4
    n22 --> n23
    n23 --> n24
```

## undo

```mermaid
flowchart TD
    n1["开始: undo()"]
    n2["records = undo_log.read_log(log_path)"]
    n3["actions: list[MoveAction] = []"]
    n4{循环条件: for record in reversed(records)}
    n5["source = Path(record['source'])"]
    n6["destination = Path(record['destinatio..."]
    n7{条件: destination.exists()}
    n8["source.parent.mkdir(parents=True, exi..."]
    n9["destination.rename(source)"]
    n10["actions.append(MoveAction(source=dest..."]
    n11["循环结束，继续向后执行"]
    n12["undo_log.clear_log(log_path)"]
    n13(["返回: actions"])
    n14["结束"]
    n2 --> n3
    n5 --> n6
    n8 --> n9
    n9 --> n10
    n7 -->|是| n8
    n6 --> n7
    n4 -->|进入循环| n5
    n10 -->|回到条件| n4
    n7 -->|回到条件| n4
    n4 -->|循环结束| n11
    n3 --> n4
    n11 --> n12
    n12 --> n13
    n13 --> n14
```
