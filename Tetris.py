
import pygame
import random

pygame.init()

# ==================== WINDOW ====================
WIDTH, HEIGHT = 900, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON TETRIS // FUTURE")
clock = pygame.time.Clock()

# ==================== BOARD ====================
COLS, ROWS = 10, 20
CELL = 28
BOARD_X, BOARD_Y = 310, 75
BOARD_W, BOARD_H = COLS * CELL, ROWS * CELL

# ==================== COLORS ====================
BG = (4, 8, 24)
PANEL = (8, 18, 42)
CYAN = (0, 230, 255)
PURPLE = (190, 50, 255)
WHITE = (225, 245, 255)
MUTED = (55, 100, 155)

COLORS = [
    (0, 230, 255),    # I
    (50, 100, 255),   # J
    (255, 140, 30),   # L
    (200, 50, 255),   # T
    (30, 240, 120),   # S
    (255, 55, 90),    # Z
    (255, 220, 40)    # O
]

# ==================== TETRIS SHAPES ====================
SHAPES = [
    [[1, 1, 1, 1]],
    [[1, 0, 0], [1, 1, 1]],
    [[0, 0, 1], [1, 1, 1]],
    [[0, 1, 0], [1, 1, 1]],
    [[0, 1, 1], [1, 1, 0]],
    [[1, 1, 0], [0, 1, 1]],
    [[1, 1], [1, 1]]
]

FONT = pygame.font.SysFont("consolas", 20, bold=True)
SMALL = pygame.font.SysFont("consolas", 14)
TITLE = pygame.font.SysFont("consolas", 27, bold=True)
BIG = pygame.font.SysFont("consolas", 42, bold=True)

stars = [
    (random.randrange(WIDTH), random.randrange(HEIGHT),
     random.choice([1, 1, 2]))
    for _ in range(130)
]


# ==================== GAME FUNCTIONS ====================
def new_piece():
    i = random.randrange(len(SHAPES))
    return {
        "shape": [row[:] for row in SHAPES[i]],
        "color": COLORS[i],
        "x": COLS // 2 - len(SHAPES[i][0]) // 2,
        "y": 0
    }


def new_board():
    return [[None for _ in range(COLS)] for _ in range(ROWS)]


def rotate(shape):
    return [list(row) for row in zip(*shape[::-1])]


def valid(piece, board, dx=0, dy=0, shape=None):
    shape = piece["shape"] if shape is None else shape

    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if not cell:
                continue

            nx = piece["x"] + x + dx
            ny = piece["y"] + y + dy

            if nx < 0 or nx >= COLS or ny >= ROWS:
                return False

            if ny >= 0 and board[ny][nx] is not None:
                return False

    return True


def lock_piece(piece, board):
    for y, row in enumerate(piece["shape"]):
        for x, cell in enumerate(row):
            if cell:
                nx = piece["x"] + x
                ny = piece["y"] + y

                if 0 <= ny < ROWS:
                    board[ny][nx] = piece["color"]


def clear_lines(board):
    remaining = [
        row for row in board
        if any(cell is None for cell in row)
    ]

    cleared = ROWS - len(remaining)

    while len(remaining) < ROWS:
        remaining.insert(0, [None] * COLS)

    return remaining, cleared


def draw_text(text, font, color, x, y, center=False):
    image = font.render(text, True, color)
    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(image, rect)


def draw_background():
    screen.fill(BG)

    for x, y, size in stars:
        pygame.draw.circle(screen, MUTED, (x, y), size)

    # Futuristic skyline
    for x in range(0, WIDTH, 45):
        h = random.Random(x).randint(70, 200)
        pygame.draw.rect(
            screen, (7, 15, 38),
            (x, HEIGHT - h, 30, h)
        )

        pygame.draw.line(
            screen, (15, 60, 110),
            (x, HEIGHT - h), (x + 30, HEIGHT - h), 2
        )

    pygame.draw.line(
        screen, PURPLE,
        (0, HEIGHT - 80), (WIDTH, HEIGHT - 80), 2
    )


def draw_panel(x, y, w, h, title):
    rect = pygame.Rect(x, y, w, h)

    pygame.draw.rect(screen, PANEL, rect, border_radius=8)
    pygame.draw.rect(screen, CYAN, rect, 2, border_radius=8)

    draw_text(title, FONT, CYAN, x + 14, y + 10)

    pygame.draw.line(
        screen, (30, 90, 140),
        (x + 12, y + 40), (x + w - 12, y + 40), 1
    )


def draw_block(x, y, color, size=CELL):
    rect = pygame.Rect(x, y, size, size)

    # Neon glow
    glow = tuple(c // 3 for c in color)
    pygame.draw.rect(
        screen, glow, rect.inflate(4, 4), border_radius=5
    )

    pygame.draw.rect(screen, color, rect, border_radius=4)

    lighter = tuple(min(255, c + 55) for c in color)
    darker = tuple(max(0, c - 65) for c in color)

    pygame.draw.line(
        screen, lighter,
        (x + 4, y + 3), (x + size - 4, y + 3), 2
    )

    pygame.draw.line(
        screen, darker,
        (x + size - 3, y + 4),
        (x + size - 3, y + size - 3), 2
    )

    pygame.draw.rect(screen, BG, rect, 1, border_radius=4)


def draw_preview(piece, x, y, size=22):
    if piece is None:
        draw_text("EMPTY", SMALL, MUTED, x, y + 10)
        return

    shape = piece["shape"]
    color = piece["color"]

    shape_width = len(shape[0]) * size
    start_x = x - shape_width // 2

    for row_index, row in enumerate(shape):
        for col_index, cell in enumerate(row):
            if cell:
                draw_block(
                    start_x + col_index * size,
                    y + row_index * size,
                    color, size
                )


def draw_hold():
    draw_panel(35, 320, 220, 150, "HOLD BLOCK")

    draw_preview(hold_piece, 145, 390, 22)

    if hold_used:
        status = "HOLD USED"
        color = PURPLE
    else:
        status = "PRESS C TO HOLD"
        color = CYAN

    draw_text(status, SMALL, color, 55, 440)


def draw_board(board, piece):
    frame = pygame.Rect(
        BOARD_X - 8, BOARD_Y - 8,
        BOARD_W + 16, BOARD_H + 16
    )

    pygame.draw.rect(screen, (8, 25, 55), frame, border_radius=8)
    pygame.draw.rect(screen, CYAN, frame, 3, border_radius=8)

    pygame.draw.rect(
        screen, (3, 8, 24),
        (BOARD_X, BOARD_Y, BOARD_W, BOARD_H)
    )

    # Grid
    for x in range(COLS + 1):
        px = BOARD_X + x * CELL
        pygame.draw.line(
            screen, (16, 40, 75),
            (px, BOARD_Y), (px, BOARD_Y + BOARD_H)
        )

    for y in range(ROWS + 1):
        py = BOARD_Y + y * CELL
        pygame.draw.line(
            screen, (16, 40, 75),
            (BOARD_X, py), (BOARD_X + BOARD_W, py)
        )

    # Locked blocks
    for y, row in enumerate(board):
        for x, color in enumerate(row):
            if color:
                draw_block(
                    BOARD_X + x * CELL,
                    BOARD_Y + y * CELL,
                    color
                )

    # Ghost piece
    ghost_y = piece["y"]

    while valid(piece, board, dy=ghost_y - piece["y"] + 1):
        ghost_y += 1

    for y, row in enumerate(piece["shape"]):
        for x, cell in enumerate(row):
            if cell:
                rect = pygame.Rect(
                    BOARD_X + (piece["x"] + x) * CELL + 3,
                    BOARD_Y + (ghost_y + y) * CELL + 3,
                    CELL - 6, CELL - 6
                )

                pygame.draw.rect(
                    screen, piece["color"], rect, 2, 4
                )

    # Active piece
    for y, row in enumerate(piece["shape"]):
        for x, cell in enumerate(row):
            if cell:
                draw_block(
                    BOARD_X + (piece["x"] + x) * CELL,
                    BOARD_Y + (piece["y"] + y) * CELL,
                    piece["color"]
                )


# ==================== HOLD FUNCTION ====================
def hold_current_piece():
    global piece, next_piece, hold_piece, hold_used, game_over

    if hold_used or game_over or paused:
        return

    current = {
        "shape": [row[:] for row in piece["shape"]],
        "color": piece["color"]
    }

    if hold_piece is None:
        hold_piece = current
        piece = next_piece
        next_piece = new_piece()
    else:
        saved = hold_piece
        hold_piece = current

        piece = {
            "shape": [row[:] for row in saved["shape"]],
            "color": saved["color"],
            "x": COLS // 2 - len(saved["shape"][0]) // 2,
            "y": 0
        }

    hold_used = True

    # Check whether the replacement piece can spawn
    if not valid(piece, board):
        game_over = True


# ==================== RESET GAME ====================
def reset_game():
    global board, piece, next_piece
    global score, lines, level, paused, game_over
    global hold_piece, hold_used, fall_timer, fall_speed

    board = new_board()
    piece = new_piece()
    next_piece = new_piece()

    score = 0
    lines = 0
    level = 1

    paused = False
    game_over = False

    hold_piece = None
    hold_used = False

    fall_timer = 0
    fall_speed = 500


# ==================== INITIALIZE ====================
board = new_board()
piece = new_piece()
next_piece = new_piece()

hold_piece = None
hold_used = False

score = 0
lines = 0
level = 1

paused = False
game_over = False

fall_timer = 0
fall_speed = 500

running = True


# ==================== MAIN LOOP ====================
while running:
    dt = clock.tick(60)
    fall_timer += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
                continue

            if game_over:
                if event.key == pygame.K_RETURN:
                    reset_game()
                continue

            if event.key == pygame.K_p:
                paused = not paused
                continue

            if paused:
                continue

            # Hold block
            if event.key == pygame.K_c:
                hold_current_piece()
                fall_timer = 0
                continue

            # Movement
            if event.key in (pygame.K_LEFT, pygame.K_a):
                if valid(piece, board, dx=-1):
                    piece["x"] -= 1

            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                if valid(piece, board, dx=1):
                    piece["x"] += 1

            elif event.key in (pygame.K_DOWN, pygame.K_s):
                if valid(piece, board, dy=1):
                    piece["y"] += 1
                    score += 1
                    fall_timer = 0

            elif event.key in (pygame.K_UP, pygame.K_w):
                rotated = rotate(piece["shape"])

                if valid(piece, board, shape=rotated):
                    piece["shape"] = rotated

            elif event.key == pygame.K_SPACE:
                while valid(piece, board, dy=1):
                    piece["y"] += 1
                    score += 2

                fall_timer = fall_speed

    # Gravity
    if not paused and not game_over:
        if fall_timer >= fall_speed:
            fall_timer = 0

            if valid(piece, board, dy=1):
                piece["y"] += 1
            else:
                lock_piece(piece, board)
                board, cleared = clear_lines(board)

                if cleared:
                    points = [0, 100, 300, 500, 800]
                    score += points[cleared] * level

                    lines += cleared
                    level = lines // 10 + 1
                    fall_speed = max(80, 500 - (level - 1) * 40)

                # Spawn next block and enable holding again
                piece = next_piece
                next_piece = new_piece()
                hold_used = False

                if not valid(piece, board):
                    game_over = True

    # ==================== DRAW ====================
    draw_background()

    draw_text(
        "NEON TETRIS", BIG, WHITE,
        WIDTH // 2, 25, True
    )

    draw_text(
        "// FUTURE SYSTEMS ONLINE //",
        SMALL, CYAN, WIDTH // 2, 55, True
    )

    # Score panel
    draw_panel(35, 105, 220, 190, "PLAYER DATA")

    draw_text(f"SCORE: {score}", FONT, WHITE, 52, 160)
    draw_text(f"LEVEL: {level}", FONT, WHITE, 52, 210)
    draw_text(f"LINES: {lines}", FONT, WHITE, 52, 255)

    # Hold panel
    draw_hold()

    # Next piece panel
    draw_panel(645, 105, 220, 155, "NEXT BLOCK")
    draw_preview(next_piece, 755, 175, 22)

    # Controls panel
    draw_panel(645, 285, 220, 270, "CONTROLS")

    controls = [
        "LEFT / RIGHT: MOVE",
        "DOWN: SOFT DROP",
        "UP: ROTATE",
        "SPACE: HARD DROP",
        "C: HOLD / SWAP",
        "P: PAUSE",
        "ENTER: RESTART"
    ]

    for i, text in enumerate(controls):
        draw_text(
            text, SMALL, WHITE,
            660, 340 + i * 28
        )

    draw_text(
        "BUILD HIGHER. REACH FURTHER.",
        SMALL, CYAN, WIDTH // 2, 665, True
    )

    draw_board(board, piece)

    # Pause and game-over screens
    if paused or game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 15, 200))
        screen.blit(overlay, (0, 0))

        if paused:
            draw_text(
                "SYSTEM PAUSED", BIG, CYAN,
                WIDTH // 2, HEIGHT // 2, True
            )

            draw_text(
                "Press P to resume", FONT, WHITE,
                WIDTH // 2, HEIGHT // 2 + 50, True
            )
        else:
            draw_text(
                "GAME OVER", BIG, PURPLE,
                WIDTH // 2, HEIGHT // 2 - 35, True
            )

            draw_text(
                f"FINAL SCORE: {score}", FONT, WHITE,
                WIDTH // 2, HEIGHT // 2 + 15, True
            )

            draw_text(
                "Press ENTER to restart",
                SMALL, CYAN,
                WIDTH // 2, HEIGHT // 2 + 55, True
            )

    pygame.display.flip()

pygame.quit()
