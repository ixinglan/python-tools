## load_user_with_relations

```mermaid
flowchart TD
    n1["开始: load_user_with_relations()"]
    n2["statement = select(User).options(sele..."]
    n3(["返回: db.scalar(statement)"])
    n4["结束"]
    n2 --> n3
    n3 --> n4
```

## login

```mermaid
flowchart TD
    n1["开始: login()"]
    n2["user = db.scalar(select(User).where(U..."]
    n3{条件: user is None or not verify_passwo...}
    n4(["抛出异常"])
    n5{条件: not user.is_active}
    n6(["抛出异常"])
    n7["token = create_access_token(subject=s..."]
    n8["user = load_user_with_relations(db, u..."]
    n9(["返回: TokenResponse(access_token=token,..."])
    n10["结束"]
    n3 -->|是| n4
    n2 --> n3
    n5 -->|是| n6
    n3 --> n5
    n5 --> n7
    n7 --> n8
    n8 --> n9
    n4 --> n10
    n6 --> n10
    n9 --> n10
```

## me

```mermaid
flowchart TD
    n1["开始: me()"]
    n2(["返回: user_to_out(current_user)"])
    n3["结束"]
    n2 --> n3
```

## my_menus

```mermaid
flowchart TD
    n1["开始: my_menus()"]
    n2["menus: dict[int, dict] = {}"]
    n3{循环条件: for role in current_user.roles}
    n4{循环条件: for menu in role.menus}
    n5{条件: not menu.visible}
    n6["其他语句: continue"]
    n7["menus[menu.id] = {'id': menu.id, 'tit..."]
    n8["循环结束，继续向后执行"]
    n9["循环结束，继续向后执行"]
    n10["items = list(menus.values())"]
    n11(["返回: build_tree(items)"])
    n12["结束"]
    n5 -->|是| n6
    n6 --> n7
    n5 --> n7
    n4 -->|进入循环| n5
    n7 -->|回到条件| n4
    n4 -->|循环结束| n8
    n3 -->|进入循环| n4
    n8 -->|回到条件| n3
    n3 -->|循环结束| n9
    n2 --> n3
    n9 --> n10
    n10 --> n11
    n11 --> n12
```
