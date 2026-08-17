"""入口模块：`uv run game-2048` 启动游戏。"""

from .game import run


def main() -> None:
    run()


if __name__ == "__main__":
    main()
