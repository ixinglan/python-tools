## current_user

```mermaid
flowchart TD
    n1["开始: current_user()"]
    n2["user_id = request.session.get('user_id')"]
    n3{条件: user_id is None}
    n4(["返回: None"])
    n5(["返回: session.get(User, user_id)"])
    n6["结束"]
    n3 -->|是| n4
    n2 --> n3
    n3 --> n5
    n4 --> n6
    n5 --> n6
```

## check_in_on_date

```mermaid
flowchart TD
    n1["开始: check_in_on_date()"]
    n2["redirect = _redirect_if_anonymous(user)"]
    n3{条件: redirect}
    n4(["返回: redirect"])
    n5["try: 尝试执行"]
    n6["target = date.fromisoformat(check_date)"]
    n7["try / except 结束"]
    n8{except ValueError}
    n9(["返回: RedirectResponse(url=f'/habits/{h..."])
    n10{条件: not date.today() - timedelta(days...}
    n11(["返回: RedirectResponse(url=f'/habits/{h..."])
    n12["_toggle_date(habit_id, target, user, ..."]
    n13(["返回: RedirectResponse(url=f'/habits/{h..."])
    n14["结束"]
    n3 -->|是| n4
    n2 --> n3
    n5 --> n6
    n5 --> n8
    n8 --> n9
    n6 --> n7
    n3 --> n5
    n10 -->|是| n11
    n7 --> n10
    n10 --> n12
    n12 --> n13
    n4 --> n14
    n9 --> n14
    n11 --> n14
    n13 --> n14
```
