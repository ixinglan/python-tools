#!/usr/bin/env python3
"""
根据 Python 源码的抽象语法树（AST）自动生成 Mermaid 流程图。

用途：
    当一段代码的控制流程比较复杂（if / for / while / try / with 混合）时，
    手工画流程图很容易出错，这个脚本可以自动把函数内部的控制流画出来。

用法示例：
    python3 tools/make_flowchart.py app/services/streaks.py compute_streak
    python3 tools/make_flowchart.py app/services/streaks.py compute_streak --markdown

参数说明：
    file_path      要分析的 Python 文件路径
    function_names 可选的函数名列表；不填则分析文件里的全部函数
    --output       把结果写入文件（默认打印到终端）
    --markdown     用 ```mermaid 代码块包装输出，方便直接放进 Markdown
"""

from __future__ import annotations

import argparse
import ast
from pathlib import Path
from typing import Optional


def clean_text(text: str, max_len: int = 40) -> str:
    """把 AST 节点文本清理成适合放进 Mermaid 标签的字符串。"""
    text = text.replace("\n", " ").replace('"', "'")
    text = " ".join(text.split())
    if len(text) > max_len:
        text = text[: max_len - 3] + "..."
    return text


class FlowchartBuilder:
    """把函数的 AST 语句树转换成 Mermaid 节点和边的清单。"""

    def __init__(self, func_name: str) -> None:
        self.func_name = func_name
        self.lines: list[str] = ["flowchart TD"]
        self.edges: list[str] = []
        self.counter = 0
        # 记录所有 return / raise 节点，最后统一连接到"结束"节点
        self.terminals: list[str] = []

    def new_node(self, label: str, diamond: bool = False, terminal: bool = False) -> str:
        """生成一个新节点，返回节点编号。"""
        self.counter += 1
        node_id = f"n{self.counter}"
        label = clean_text(label)
        if diamond:
            self.lines.append(f'    {node_id}{{{label}}}')
        elif terminal:
            self.lines.append(f'    {node_id}(["{label}"])')
        else:
            self.lines.append(f'    {node_id}["{label}"]')
        return node_id

    def add_edge(self, start: str, end: str, label: Optional[str] = None) -> None:
        """在两个节点之间加一条边，可选分支标签。"""
        if label:
            label = clean_text(label, 14)
            self.edges.append(f"    {start} -->|{label}| {end}")
        else:
            self.edges.append(f"    {start} --> {end}")

    def build_block(self, statements: list[ast.stmt]) -> tuple[Optional[str], Optional[list[str]]]:
        """按顺序处理一组语句，返回（入口节点, 开放出口列表）。

        开放出口指的是"执行到这里后流程还可以继续往下走"的节点；
        如果语句以 return/raise 结尾，开放出口为 None（流程已经终止）。
        """
        open_nodes: list[str] = []
        entry: Optional[str] = None

        for stmt in statements:
            stmt_entry, stmt_exits = self.build_statement(stmt)
            if stmt_entry is None:
                continue
            if entry is None:
                entry = stmt_entry
            # 前面还"活着"的流程，全部汇入这条新语句
            for old in open_nodes:
                self.add_edge(old, stmt_entry)
            # 语句全部终止时，后面的语句不可达，但不报错（AST 仍会列出它们）
            open_nodes = list(stmt_exits) if stmt_exits is not None else []

        if entry is None:
            return None, []
        return entry, (open_nodes if open_nodes else None)

    def build_statement(self, stmt: ast.stmt) -> tuple[Optional[str], Optional[list[str]]]:
        """把单条语句转换成节点，返回（入口节点, 开放出口列表）。"""

        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
            # 文档字符串（docstring）是 Expr 节点，但对流程图没有意义，跳过它
            return None, None

        if isinstance(stmt, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Expr, ast.Import, ast.ImportFrom)):
            # 普通语句：赋值、表达式调用、import 等，画成一个矩形节点
            label = ast.unparse(stmt)
            node = self.new_node(label)
            return node, [node]

        if isinstance(stmt, ast.Return):
            label = f"返回: {ast.unparse(stmt.value) if stmt.value else 'None'}"
            node = self.new_node(label, terminal=True)
            self.terminals.append(node)
            return node, None

        if isinstance(stmt, ast.Raise):
            node = self.new_node("抛出异常", terminal=True)
            self.terminals.append(node)
            return node, None

        if isinstance(stmt, ast.If):
            return self.build_if(stmt)

        if isinstance(stmt, (ast.For, ast.While)):
            return self.build_loop(stmt)

        if isinstance(stmt, ast.Try):
            return self.build_try(stmt)

        if isinstance(stmt, ast.With):
            return self.build_with(stmt)

        # 其余少见语句（如 match、global）先用一个占位节点表示，保证流程不中断
        label = f"其他语句: {ast.unparse(stmt)}"
        node = self.new_node(label)
        return node, [node]

    def build_if(self, stmt: ast.If) -> tuple[str, Optional[list[str]]]:
        """if / elif / else 结构：条件菱形节点 + 各分支块。"""
        cond = self.new_node(f"条件: {ast.unparse(stmt.test)}", diamond=True)
        body_entry, body_exits = self.build_block(stmt.body)
        orelse_entry, orelse_exits = self.build_block(stmt.orelse)
        if body_entry:
            self.add_edge(cond, body_entry, "是")
        if orelse_entry:
            self.add_edge(cond, orelse_entry, "否")
        exits = (list(body_exits or []) if body_exits else []) + (list(orelse_exits or []) if orelse_exits else [])
        if not stmt.orelse:
            # 没有 else 时，条件不成立会直接落到后面的语句，所以条件节点本身也是出口
            exits.append(cond)
        if not exits:
            return cond, None
        return cond, exits

    def build_loop(self, stmt: ast.stmt) -> tuple[str, list[str]]:
        """for / while 循环：条件节点 + 循环体 + 回到条件的回路。"""
        if isinstance(stmt, ast.For):
            cond_label = f"循环条件: for {ast.unparse(stmt.target)} in {ast.unparse(stmt.iter)}"
        else:
            cond_label = f"循环条件: while {ast.unparse(stmt.test)}"
        cond = self.new_node(cond_label, diamond=True)
        body_entry, body_exits = self.build_block(stmt.body)
        if body_entry:
            self.add_edge(cond, body_entry, "进入循环")
        if body_exits:
            for exit_node in body_exits:
                self.add_edge(exit_node, cond, "回到条件")
        after = self.new_node("循环结束，继续向后执行")
        self.add_edge(cond, after, "循环结束")
        # 循环的入口是条件节点；出口是"循环结束"节点
        return cond, [after]

    def build_try(self, stmt: ast.Try) -> tuple[str, list[str]]:
        """try / except：主流程和每个异常处理分支最后汇合。"""
        try_node = self.new_node("try: 尝试执行")
        body_entry, body_exits = self.build_block(stmt.body)
        if body_entry:
            self.add_edge(try_node, body_entry)

        after = self.new_node("try / except 结束")
        all_exits = list(body_exits or [])

        for handler in stmt.handlers:
            type_name = ast.unparse(handler.type) if handler.type else "Exception"
            handler_label = f"except {type_name}"
            handler_node = self.new_node(handler_label, diamond=True)
            self.add_edge(try_node, handler_node)
            handler_body_entry, handler_body_exits = self.build_block(handler.body)
            if handler_body_entry:
                self.add_edge(handler_node, handler_body_entry)
            if handler_body_exits:
                for exit_node in handler_body_exits:
                    self.add_edge(exit_node, after)
                all_exits.extend(handler_body_exits)
            # except 分支内直接 return/raise 时没有开放出口，不会流回 after

        if body_exits:
            for exit_node in body_exits:
                self.add_edge(exit_node, after)
        if not all_exits:
            return try_node, None
        return try_node, [after]

    def build_with(self, stmt: ast.With) -> tuple[str, list[str]]:
        """with 资源管理块。"""
        with_label = f"with {ast.unparse(stmt.items)}"
        with_node = self.new_node(with_label)
        body_entry, body_exits = self.build_block(stmt.body)
        if body_entry:
            self.add_edge(with_node, body_entry)
        after = self.new_node("with 块结束，资源已释放")
        if body_exits:
            for exit_node in body_exits:
                self.add_edge(exit_node, after)
            return with_node, [after]
        # with 块内直接 return/raise 时，没有开放出口
        return with_node, None
        return with_node, [after]

    def render(self) -> str:
        """把节点和边合并成最终 Mermaid 文本。"""
        return "\n".join(self.lines + self.edges)


def generate_flowchart(file_path: Path, function_names: list[str]) -> str:
    """解析文件，为指定函数生成流程图；函数名为空时生成全部函数。"""
    source = file_path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    chunks: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if function_names and node.name not in function_names:
            continue
        builder = FlowchartBuilder(node.name)
        start = builder.new_node(f"开始: {node.name}()")
        _, exits = builder.build_block(node.body)
        end = builder.new_node("结束")
        for terminal in builder.terminals:
            builder.add_edge(terminal, end)
        if exits:
            for exit_node in exits:
                builder.add_edge(exit_node, end)
        elif not builder.terminals:
            builder.add_edge(start, end)
        chunks.append(f"## {node.name}\n\n```mermaid\n{builder.render()}\n```")

    if not chunks:
        raise SystemExit(f"没有在 {file_path} 中找到任何函数。")
    return "\n\n".join(chunks)


def main() -> None:
    parser = argparse.ArgumentParser(description="根据 Python AST 生成 Mermaid 流程图")
    parser.add_argument("file_path", type=Path, help="要分析的 Python 文件")
    parser.add_argument("function_names", nargs="*", help="函数名，不填则分析全部函数")
    parser.add_argument("--output", type=Path, help="写入文件而不是打印到终端")
    parser.add_argument("--markdown", action="store_true", help="用 Markdown + mermaid 代码块包装输出")
    args = parser.parse_args()

    result = generate_flowchart(args.file_path, args.function_names)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result + "\n", encoding="utf-8")
    else:
        print(result)


if __name__ == "__main__":
    main()
