## alert_reasons

```mermaid
flowchart TD
    n1["开始: alert_reasons()"]
    n2["reasons: list[str] = []"]
    n3{条件: previous_price is not None}
    n4["drop_percent = (previous_price - curr..."]
    n5{条件: drop_percent >= settings.drop_ale...}
    n6["reasons.append(f'{item_name} 较上次降价 {d..."]
    n7["consecutive_rises = 0"]
    n8{循环条件: for (newer, older) in zip(recen...}
    n9{条件: newer > older}
    n10["consecutive_rises += 1"]
    n11["其他语句: break"]
    n12["循环结束，继续向后执行"]
    n13{条件: settings.rise_alert_days and cons...}
    n14["reasons.append(f'{item_name} 已连续上涨 {c..."]
    n15(["返回: reasons"])
    n16["结束"]
    n5 -->|是| n6
    n4 --> n5
    n3 -->|是| n4
    n2 --> n3
    n6 --> n7
    n5 --> n7
    n3 --> n7
    n9 -->|是| n10
    n9 -->|否| n11
    n8 -->|进入循环| n9
    n10 -->|回到条件| n8
    n11 -->|回到条件| n8
    n8 -->|循环结束| n12
    n7 --> n8
    n13 -->|是| n14
    n12 --> n13
    n14 --> n15
    n13 --> n15
    n15 --> n16
```
