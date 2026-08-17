"""把扁平的父子记录拼成树形结构。"""


def build_tree(items: list[dict], parent_key: str = "parent_id", children_key: str = "children") -> list[dict]:
    """根据 parent_id 把记录组装成树。

    原理：
      1. 先把每条记录变成节点，节点自带一个 children 空列表；
      2. 遍历所有节点，如果它有父节点，就挂到父节点的 children 下；
      3. 没有父节点（或父节点不在列表里）的记录就是根节点。
    """
    nodes = {item["id"]: {**item, children_key: []} for item in items}
    roots: list[dict] = []
    for node in nodes.values():
        parent_id = node.get(parent_key)
        if parent_id and parent_id in nodes:
            nodes[parent_id][children_key].append(node)
        else:
            roots.append(node)
    return roots
