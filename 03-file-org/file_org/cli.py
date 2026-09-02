"""命令行入口。"""

from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.table import Table
import typer

from .duplicates import find_duplicate_groups
from .organizer import archive_by_month, organize_folder, undo

app = typer.Typer(help="文件管家：按规则整理文件夹")
console = Console()


@app.command()
def run(
    directory: Path = typer.Argument(..., help="要整理的文件夹"),
    rules_file: Optional[Path] = typer.Option(None, "--rules", "-r", help="自定义规则 JSON"),
    apply: bool = typer.Option(False, "--apply", help="真正移动文件；不加这个参数只预览"),
) -> None:
    """整理文件夹。默认只预览（dry-run），加 --apply 才执行。"""
    if not directory.is_dir():
        console.print(f"[red]错误：{directory} 不是有效文件夹[/red]")
        raise typer.Exit(code=1)

    log_path = directory / ".file-org-undo.json"
    actions = organize_folder(directory, rules_file=rules_file, dry_run=not apply, log_path=log_path)

    table = Table(title="文件整理预览" if not apply else "文件整理结果")
    table.add_column("状态")
    table.add_column("原位置")
    table.add_column("目标位置")
    for action in actions:
        table.add_row(action.status, str(action.source), str(action.destination))
    console.print(table)
    console.print(f"共处理 {len(actions)} 个文件")


@app.command()
def rollback(
    directory: Path = typer.Argument(..., help="整理过的文件夹"),
) -> None:
    """撤销上一次整理：把文件移回原位置。"""
    log_path = directory / ".file-org-undo.json"
    actions = undo(log_path)
    console.print(f"已撤销 {len(actions)} 个文件的移动")


@app.command()
def archive(
    directory: Path = typer.Argument(..., help="要归档的文件夹"),
    apply: bool = typer.Option(False, "--apply", help="真正移动文件；不加只预览"),
) -> None:
    """按修改时间的"年-月"归档到 YYYY-MM/ 子文件夹。"""
    if not directory.is_dir():
        console.print(f"[red]错误：{directory} 不是有效文件夹[/red]")
        raise typer.Exit(code=1)
    log_path = directory / ".file-org-undo.json"
    actions = archive_by_month(directory, dry_run=not apply, log_path=log_path)
    table = Table(title="日期归档预览" if not apply else "日期归档结果")
    table.add_column("状态")
    table.add_column("原位置")
    table.add_column("目标位置")
    for action in actions:
        table.add_row(action.status, str(action.source), str(action.destination))
    console.print(table)
    console.print(f"共处理 {len(actions)} 个文件")


@app.command()
def dedupe(
    directory: Path = typer.Argument(..., help="要扫描重复文件的文件夹"),
    move_to: Optional[Path] = typer.Option(None, "--move-to", "-m", help="把重复副本移动到的目录，默认只报告"),
) -> None:
    """找出内容完全相同的重复文件。

    默认只列出重复文件，不删除任何东西；
    传入 --move-to 时把每组中的重复副本移进指定目录，便于人工核对后处理。
    """
    if not directory.is_dir():
        console.print(f"[red]错误：{directory} 不是有效文件夹[/red]")
        raise typer.Exit(code=1)
    groups = find_duplicate_groups(directory)
    if not groups:
        console.print("[green]未发现重复文件[/green]")
        return

    table = Table(title="重复文件组")
    table.add_column("分组")
    table.add_column("文件")
    moved_count = 0
    for group_index, group in enumerate(groups, start=1):
        for path_index, path in enumerate(group):
            table.add_row(f"组 {group_index}", str(path))
            # 每组保留第一个作为"原件"，其余视为重复副本
            if move_to and path_index > 0:
                move_to.mkdir(parents=True, exist_ok=True)
                from .organizer import build_destination

                target = build_destination(path, move_to)
                path.rename(target)
                moved_count += 1
                table.add_row("", f"  -> 移动到 {target}")
    console.print(table)
    console.print(f"共发现 {len(groups)} 组重复文件" + (f"，移动 {moved_count} 个重复副本" if moved_count else ""))


if __name__ == "__main__":
    app()
