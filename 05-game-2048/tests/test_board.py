"""2048 核心逻辑测试：不依赖 pygame，纯函数测试。"""

from game2048.board import Board


def test_merge_line_basic():
    line = [2, 2, 4, 0]
    merged, gained = Board.merge_line(line)
    assert merged == [4, 4, 0, 0]
    assert gained == 4


def test_merge_line_four_same():
    merged, gained = Board.merge_line([2, 2, 2, 2])
    assert merged == [4, 4, 0, 0]
    assert gained == 8


def test_merge_line_three_same():
    # 3 个相同的数字：前两个合并，第三个保留
    merged, gained = Board.merge_line([2, 2, 2, 0])
    assert merged == [4, 2, 0, 0]
    assert gained == 4


def test_move_left():
    board = Board()
    board.grid = [[2, 0, 2, 4], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    board.move("left", spawn=False)
    assert board.grid[0] == [4, 4, 0, 0]
    assert board.score == 4


def test_move_right():
    board = Board()
    board.grid = [[2, 0, 2, 4], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    board.move("right", spawn=False)
    assert board.grid[0] == [0, 0, 4, 4]


def test_no_move_returns_false():
    board = Board()
    board.grid = [[2, 4, 8, 16], [32, 64, 128, 256], [512, 1024, 2048, 4096], [8192, 16384, 32768, 65536]]
    # 已经堆满且没有可合并数字时，向左无法移动（但会改变 score 吗？不会，因为 moved=False）
    score_before = board.score
    assert board.move("left") is False
    assert board.score == score_before


def test_game_over_detection():
    board = Board()
    board.grid = [[2, 4, 8, 16], [32, 64, 128, 256], [512, 1024, 2048, 4096], [8192, 16384, 32768, 65536]]
    board.game_over = not board.can_move()
    assert board.game_over is True


def test_can_move_with_merge():
    board = Board()
    board.grid = [[2, 4, 8, 16], [32, 64, 128, 256], [512, 1024, 2048, 4096], [8192, 16384, 32768, 32768]]
    assert board.can_move() is True


def test_undo_restores_previous_state():
    board = Board()
    board.grid = [[2, 0, 2, 4], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    board.move("left", spawn=False)
    assert board.grid[0] == [4, 4, 0, 0]
    assert board.undo() is True
    assert board.grid[0] == [2, 0, 2, 4]


def test_undo_when_nothing_to_undo():
    board = Board()
    assert board.undo() is False
