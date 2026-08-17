## compute_streak

```mermaid
flowchart TD
    n1["开始: compute_streak()"]
    n2{条件: today is None}
    n3["today = date.today()"]
    n4["cursor = today if today in checked_da..."]
    n5["streak = 0"]
    n6{循环条件: while cursor in checked_dates}
    n7["streak += 1"]
    n8["cursor -= timedelta(days=1)"]
    n9["循环结束，继续向后执行"]
    n10(["返回: streak"])
    n11["结束"]
    n2 -->|是| n3
    n3 --> n4
    n2 --> n4
    n4 --> n5
    n7 --> n8
    n6 -->|进入循环| n7
    n8 -->|回到条件| n6
    n6 -->|循环结束| n9
    n5 --> n6
    n9 --> n10
    n10 --> n11
```

## recent_days

```mermaid
flowchart TD
    n1["开始: recent_days()"]
    n2{条件: today is None}
    n3["today = date.today()"]
    n4(["返回: [{'date': today - timedelta(days=..."])
    n5["结束"]
    n2 -->|是| n3
    n3 --> n4
    n2 --> n4
    n4 --> n5
```
