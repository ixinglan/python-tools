## get_current_user

```mermaid
flowchart TD
    n1["开始: get_current_user()"]
    n2{条件: credentials is None}
    n3(["抛出异常"])
    n4["payload = decode_access_token(credent..."]
    n5{条件: payload is None or 'sub' not in p...}
    n6(["抛出异常"])
    n7["user = db.get(User, int(payload['sub']))"]
    n8{条件: user is None or not user.is_active}
    n9(["抛出异常"])
    n10(["返回: user"])
    n11["结束"]
    n2 -->|是| n3
    n2 --> n4
    n5 -->|是| n6
    n4 --> n5
    n5 --> n7
    n8 -->|是| n9
    n7 --> n8
    n8 --> n10
    n3 --> n11
    n6 --> n11
    n9 --> n11
    n10 --> n11
```

## require_admin

```mermaid
flowchart TD
    n1["开始: require_admin()"]
    n2{条件: not any((role.code == 'admin' for...}
    n3(["抛出异常"])
    n4(["返回: current_user"])
    n5["结束"]
    n2 -->|是| n3
    n2 --> n4
    n3 --> n5
    n4 --> n5
```
