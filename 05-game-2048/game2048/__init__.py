"""2048 游戏包。

分层说明：
  board.py  游戏核心逻辑（纯 Python，不依赖 pygame，可以单元测试）
  game.py   pygame 界面（绘制、键盘事件）
  main.py   入口

把逻辑和界面分开是游戏开发里非常重要的习惯：
以后想换成网页版，board.py 一行都不用改。
"""

__version__ = "0.1.0"
