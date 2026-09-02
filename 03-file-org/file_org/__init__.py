"""文件管家包。

分层说明：
  rules.py    分类规则（哪些扩展名归到哪个文件夹）
  organizer.py 核心整理逻辑（纯逻辑，不依赖命令行）
  undo_log.py  撤销日志（记录每次移动，方便回滚）
  duplicates.py 重复文件查找
  cli.py       命令行入口
"""

__version__ = "0.1.0"
