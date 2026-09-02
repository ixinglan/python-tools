"""报表层：把统计数据变成图片 / CSV 文件。"""

import csv
from datetime import date
from pathlib import Path

import matplotlib

# Agg 是"无窗口"后端：不弹图形窗口，直接把图保存成文件。
# CLI 工具必须这样设置，否则在没有图形界面的服务器上会报错。
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from . import storage

# macOS / Windows / Linux 常见中文字体，按顺序尝试
plt.rcParams["font.sans-serif"] = ["PingFang SC", "Heiti TC", "Microsoft YaHei", "SimHei", "WenQuanYi Micro Hei"]
plt.rcParams["axes.unicode_minus"] = False  # 让负号正常显示


def make_bar_chart(summary: dict, output_path: Path) -> Path:
    """根据月度汇总生成分类支出柱状图，返回图片路径。"""
    categories = [row["category"] for row in summary["by_category"]]
    amounts = [row["total"] for row in summary["by_category"]]

    # 建图：两张子图并排，左边放柱状图，右边放饼图占比
    fig, (ax_bar, ax_pie) = plt.subplots(1, 2, figsize=(10, 5))

    ax_bar.bar(categories, amounts, color="#4f7dbf")
    ax_bar.set_title(f"{summary['year']}-{summary['month']:02d} 分类支出")
    ax_bar.set_ylabel("金额（元）")
    ax_bar.tick_params(axis="x", rotation=20)

    if amounts:
        ax_pie.pie(amounts, labels=categories, autopct="%1.1f%%", startangle=90)
        ax_pie.set_title("支出占比")
    else:
        ax_pie.text(0.5, 0.5, "本月暂无数据", ha="center", va="center")
        ax_pie.axis("off")

    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)  # 关闭画布，释放内存
    return output_path


def export_csv(year: int, month: int, output_path: Path) -> Path:
    """把某个月的全部消费记录导出成 CSV。"""
    start_date, end_date = storage.month_boundaries(year, month)
    records = storage.list_expenses(
        limit=None,
        start_date=start_date,
        end_date=end_date,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        # utf-8-sig 会写入 BOM，Excel 打开中文不乱码
        writer = csv.writer(file)
        writer.writerow(["日期", "分类", "备注", "金额"])
        for record in records:
            writer.writerow([record.spend_date.isoformat(), record.category, record.note, record.amount])
    return output_path
