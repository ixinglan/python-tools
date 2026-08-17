## check_once

```mermaid
flowchart TD
    n1["开始: check_once()"]
    n2["storage.init_db()"]
    n3["table = Table(title=f'检查时间：{datetime...."]
    n4["table.add_column('商品')"]
    n5["table.add_column('当前价格', justify='rig..."]
    n6["table.add_column('上次价格', justify='rig..."]
    n7["table.add_column('状态')"]
    n8{循环条件: for item in settings.watch_items}
    n9["try: 尝试执行"]
    n10["html = fetch_html(item.url)"]
    n11["price = parse_price(html, item.price_..."]
    n12["try / except 结束"]
    n13{except Exception}
    n14["table.add_row(item.name, '-', '-', f'..."]
    n15["其他语句: continue"]
    n16{条件: price is None}
    n17["table.add_row(item.name, '-', '-', '[..."]
    n18["其他语句: continue"]
    n19["previous = storage.get_latest_price(i..."]
    n20["storage.save_reading(item.name, price)"]
    n21["status = '无历史'"]
    n22{条件: previous is not None}
    n23["status = '上涨' if price > previous els..."]
    n24{条件: item.target_price is not None and...}
    n25["notify(f'{item.name} 当前 ¥{price:.2f}，..."]
    n26["status += ' [bold green]目标达成[/bold gr..."]
    n27["table.add_row(item.name, f'¥{price:.2..."]
    n28["循环结束，继续向后执行"]
    n29["console.print(table)"]
    n30["结束"]
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n5 --> n6
    n6 --> n7
    n10 --> n11
    n9 --> n10
    n9 --> n13
    n14 --> n15
    n13 --> n14
    n15 --> n12
    n11 --> n12
    n17 --> n18
    n16 -->|是| n17
    n12 --> n16
    n18 --> n19
    n16 --> n19
    n19 --> n20
    n20 --> n21
    n22 -->|是| n23
    n21 --> n22
    n25 --> n26
    n24 -->|是| n25
    n23 --> n24
    n22 --> n24
    n26 --> n27
    n24 --> n27
    n8 -->|进入循环| n9
    n27 -->|回到条件| n8
    n8 -->|循环结束| n28
    n7 --> n8
    n28 --> n29
    n29 --> n30
```

## check

```mermaid
flowchart TD
    n1["开始: check()"]
    n2["check_once(Settings())"]
    n3["结束"]
    n2 --> n3
```

## watch

```mermaid
flowchart TD
    n1["开始: watch()"]
    n2["settings = Settings()"]
    n3["console.print(f'[green]开始监控 {len(sett..."]
    n4{循环条件: while True}
    n5["try: 尝试执行"]
    n6["check_once(settings)"]
    n7["try / except 结束"]
    n8{except Exception}
    n9["console.print(f'[red]本轮检查失败：{exc}[/re..."]
    n10["time.sleep(settings.interval_minutes ..."]
    n11["循环结束，继续向后执行"]
    n12["结束"]
    n2 --> n3
    n5 --> n6
    n5 --> n8
    n8 --> n9
    n9 --> n7
    n6 --> n7
    n7 --> n10
    n4 -->|进入循环| n5
    n10 -->|回到条件| n4
    n4 -->|循环结束| n11
    n3 --> n4
    n11 --> n12
```
