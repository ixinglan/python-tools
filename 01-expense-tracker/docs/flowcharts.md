## get_engine

```mermaid
flowchart TD
    n1["开始: get_engine()"]
    n2(["返回: create_engine(f'sqlite:///{DB_PAT..."])
    n3["结束"]
    n2 --> n3
```

## init_db

```mermaid
flowchart TD
    n1["开始: init_db()"]
    n2["SQLModel.metadata.create_all(engine)"]
    n3["结束"]
    n2 --> n3
```

## add_expense

```mermaid
flowchart TD
    n1["开始: add_expense()"]
    n2["expense = Expense(amount=amount, cate..."]
    n3["with Session(engine) as session"]
    n4["session.add(expense)"]
    n5["session.commit()"]
    n6["session.refresh(expense)"]
    n7["with 块结束，资源已释放"]
    n8(["返回: expense"])
    n9["结束"]
    n4 --> n5
    n5 --> n6
    n3 --> n4
    n6 --> n7
    n2 --> n3
    n7 --> n8
    n8 --> n9
```

## list_expenses

```mermaid
flowchart TD
    n1["开始: list_expenses()"]
    n2["with Session(engine) as session"]
    n3["statement = select(Expense).order_by(..."]
    n4{条件: category}
    n5["statement = statement.where(Expense.c..."]
    n6{条件: limit}
    n7["statement = statement.limit(limit)"]
    n8(["返回: list(session.scalars(statement))"])
    n9["with 块结束，资源已释放"]
    n10["结束"]
    n4 -->|是| n5
    n3 --> n4
    n6 -->|是| n7
    n5 --> n6
    n4 --> n6
    n7 --> n8
    n6 --> n8
    n2 --> n3
    n8 --> n10
```

## monthly_summary

```mermaid
flowchart TD
    n1["开始: monthly_summary()"]
    n2["with Session(engine) as session"]
    n3["by_category = session.exec(select(Exp..."]
    n4["total = sum((row[1] for row in by_cat..."]
    n5(["返回: {'year': year, 'month': month, 't..."])
    n6["with 块结束，资源已释放"]
    n7["结束"]
    n3 --> n4
    n4 --> n5
    n2 --> n3
    n5 --> n7
```
