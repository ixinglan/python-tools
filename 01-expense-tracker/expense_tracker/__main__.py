"""让 `python -m expense_tracker` 也能启动命令行。"""

from .cli import main

if __name__ == "__main__":
    main()
