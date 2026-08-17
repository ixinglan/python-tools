"""pygame 界面层：负责窗口、绘制和键盘交互。"""

import pygame

from .board import SIZE, Board

# 画布尺寸：留出顶部分数区，下面 4x4 棋盘
TILE_SIZE = 110
GAP = 12
MARGIN = 20
TOP_AREA = 90
WIDTH = MARGIN * 2 + SIZE * TILE_SIZE + (SIZE - 1) * GAP
HEIGHT = TOP_AREA + MARGIN * 2 + SIZE * TILE_SIZE + (SIZE - 1) * GAP

# 数字对应的方块颜色（浅色数字配深色文字）
TILE_COLORS = {
    0: (205, 193, 180),
    2: (238, 228, 218),
    4: (237, 224, 200),
    8: (242, 177, 121),
    16: (245, 149, 99),
    32: (246, 124, 95),
    64: (246, 94, 59),
    128: (237, 207, 114),
    256: (237, 204, 97),
    512: (237, 200, 80),
    1024: (237, 197, 63),
    2048: (237, 194, 46),
}
TEXT_COLOR = (119, 110, 101)
LIGHT_TEXT = (249, 246, 242)
BACKGROUND = (250, 248, 239)
GRID_BACKGROUND = (187, 173, 160)


def draw_tile(surface: pygame.Surface, font: pygame.font.Font, row: int, col: int, value: int) -> None:
    """画一个方块：先画圆角矩形背景，再画数字。"""
    x = MARGIN + col * (TILE_SIZE + GAP)
    y = TOP_AREA + MARGIN + row * (TILE_SIZE + GAP)
    rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
    pygame.draw.rect(surface, TILE_COLORS.get(value, (60, 58, 50)), rect, border_radius=8)

    if value == 0:
        return
    # 数字越大字号越小，避免溢出方块
    text = font.render(str(value), True, TEXT_COLOR if value <= 4 else LIGHT_TEXT)
    surface.blit(text, text.get_rect(center=rect.center))


def run() -> None:
    """游戏主循环：初始化窗口，响应键盘，持续重绘。"""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("2048 - 按 R 重开，Q 退出")
    clock = pygame.time.Clock()
    small_font = pygame.font.SysFont("arial", 24)
    big_font = pygame.font.SysFont("arial", 40)

    board = Board()

    while True:
        # 事件处理：所有键盘输入都在这段代码里响应
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    board.move("up")
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    board.move("down")
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    board.move("left")
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    board.move("right")
                elif event.key == pygame.K_r:
                    board = Board()  # 重新开始
                elif event.key == pygame.K_q:
                    pygame.quit()
                    return

        # 绘制：先清屏，再画背景、棋盘和分数
        screen.fill(BACKGROUND)
        score_text = small_font.render(f"分数: {board.score}", True, TEXT_COLOR)
        screen.blit(score_text, (MARGIN, 30))

        pygame.draw.rect(
            screen,
            GRID_BACKGROUND,
            pygame.Rect(MARGIN, TOP_AREA + MARGIN, SIZE * TILE_SIZE + (SIZE - 1) * GAP, SIZE * TILE_SIZE + (SIZE - 1) * GAP),
            border_radius=10,
        )
        for row in range(SIZE):
            for col in range(SIZE):
                draw_tile(screen, big_font, row, col, board.grid[row][col])

        # 游戏结束提示
        if board.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            screen.blit(overlay, (0, 0))
            message = big_font.render("Game Over - Press R to Restart", True, (255, 255, 255))
            screen.blit(message, message.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        pygame.display.flip()
        clock.tick(60)  # 限制 60 FPS，避免 CPU 空转
