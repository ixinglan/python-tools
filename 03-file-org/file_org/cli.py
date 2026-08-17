"""命令行入口。"""

from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.table import Table
import typer

from .organizer import organize_folder, undo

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


if __name__ == "__main__":
    app()
