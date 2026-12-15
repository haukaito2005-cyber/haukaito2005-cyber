import pygame
import random
import sys
import math

pygame.init()

# ======================
# Cài đặt cửa sổ game
# ======================
WIDTH = 600
HEIGHT = 480  # Giảm chiều cao khu vực chơi để vừa màn hình
HUD_HEIGHT = 90  # Dải giao diện phía trên, dành cho điểm và thông báo
WINDOW_HEIGHT = HEIGHT + HUD_HEIGHT  # Tổng chiều cao cửa sổ: 570 px
BOARD_BOTTOM = HUD_HEIGHT + HEIGHT
CELL_SIZE = 20

BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 150, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
GRAY = (40, 40, 40)
SKY_BLUE = (0, 191, 255)
ORANGE = (255, 165, 0)
YELLOW = (255, 255, 0)
GOLD = (255, 215, 0)
MAGENTA = (255, 0, 255)
PURPLE = (128, 0, 255)

screen = pygame.display.set_mode((WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Snake Game")
clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 25)
big_font = pygame.font.SysFont("arial", 54, bold=True)
notice_font = pygame.font.SysFont("arial", 22, bold=True)

# ======================
# Các trạng thái game
# ======================
MAIN_MENU = 0
DIFFICULTY_MENU = 1
PLAYING = 2
GAME_OVER = 4
game_state = MAIN_MENU

# ======================
# Độ khó
# ======================
difficulty = 1
snake_speed = 10
score_per_food = 1

# ======================
# Hệ thống màu rắn
# ======================
skin_level = 1
level_message = ""
message_timer = 0

SKIN_THRESHOLDS = [0, 10, 20, 30, 40]
SKIN_MESSAGES = {
    2: "Snake evolved to Fire Form!",
    3: "Snake evolved to Gold Form!",
    4: "Snake evolved to Shadow Form!",
    5: "Snake evolved to Rainbow Form!",
}


def set_difficulty(level):
    global difficulty, snake_speed, score_per_food
    difficulty = level

    if level == 1:
        snake_speed = 10
        score_per_food = 1
    elif level == 2:
        snake_speed = 15
        score_per_food = 2
    elif level == 3:
        snake_speed = 20
        score_per_food = 3


def update_skin():
    """Cập nhật màu rắn dựa trên điểm hiện tại."""
    global skin_level

    if score >= 40:
        skin_level = 5
    elif score >= 30:
        skin_level = 4
    elif score >= 20:
        skin_level = 3
    elif score >= 10:
        skin_level = 2
    else:
        skin_level = 1


def create_food(snake):
    """Tạo thức ăn ở vị trí không trùng với thân rắn."""
    while True:
        food = (
            random.randint(0, WIDTH // CELL_SIZE - 1) * CELL_SIZE,
            HUD_HEIGHT + random.randint(0, HEIGHT // CELL_SIZE - 1) * CELL_SIZE,
        )
        if food not in snake:
            return food


def reset_game():
    global skin_level, level_message, message_timer
    skin_level = 1
    level_message = ""
    message_timer = 0

    snake = [(WIDTH // 2, HUD_HEIGHT + HEIGHT // 2)]
    direction = (CELL_SIZE, 0)
    food = create_food(snake)
    score = 0
    return snake, direction, food, score


def draw_main_menu():
    screen.fill(BLACK)
    title = big_font.render("Snake Game", True, GREEN)
    start = font.render("Press ENTER To Start", True, WHITE)
    quit_text = font.render("Press Q To Quit", True, WHITE)

    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))
    screen.blit(start, (WIDTH // 2 - start.get_width() // 2, 320))
    screen.blit(quit_text, (WIDTH // 2 - quit_text.get_width() // 2, 370))


def draw_difficulty_menu():
    screen.fill(BLACK)
    title = big_font.render("Select Difficulty", True, WHITE)
    easy = font.render("1 - Easy", True, GREEN)
    medium = font.render("2 - Medium", True, WHITE)
    hard = font.render("3 - Hard", True, RED)

    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 170))
    screen.blit(easy, (WIDTH // 2 - easy.get_width() // 2, 280))
    screen.blit(medium, (WIDTH // 2 - medium.get_width() // 2, 340))
    screen.blit(hard, (WIDTH // 2 - hard.get_width() // 2, 400))


def draw_grid():
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (x, HUD_HEIGHT), (x, BOARD_BOTTOM))
    for y in range(HUD_HEIGHT, BOARD_BOTTOM + 1, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y))
    pygame.draw.line(screen, GRAY, (0, HUD_HEIGHT), (WIDTH, HUD_HEIGHT))


def draw_game():
    # Thức ăn nhấp nháy nhẹ
    pulse = math.sin(pygame.time.get_ticks() * 0.01)
    brightness = 150 + int(50 * pulse)
    size_offset = int(2 * pulse)
    food_size = CELL_SIZE + size_offset
    food_rect = pygame.Rect(
        food[0] - size_offset // 2,
        food[1] - size_offset // 2,
        food_size,
        food_size,
    )
    pygame.draw.rect(
        screen,
        (brightness, 0, 0),
        food_rect,
        border_radius=5,
    )

    # Màu rắn theo cấp độ
    if skin_level == 1:
        head_color, body_color = SKY_BLUE, DARK_GREEN
    elif skin_level == 2:
        head_color, body_color = RED, ORANGE
    elif skin_level == 3:
        head_color, body_color = YELLOW, GOLD
    elif skin_level == 4:
        head_color, body_color = MAGENTA, PURPLE
    else:
        head_color = WHITE
        body_color = WHITE

    rainbow_colors = [
        (255, 0, 0),
        (255, 127, 0),
        (255, 255, 0),
        (0, 255, 0),
        (0, 0, 255),
        (75, 0, 130),
        (148, 0, 211),
    ]

    for i, segment in enumerate(snake):
        x, y = segment

        if skin_level == 5:
            offset = pygame.time.get_ticks() // 100
            color = rainbow_colors[(i + offset) % len(rainbow_colors)]
        else:
            color = head_color if i == 0 else body_color

        pygame.draw.rect(
            screen,
            color,
            (x, y, CELL_SIZE, CELL_SIZE),
            border_radius=5,
        )

        # Mắt rắn
        if i == 0:
            pygame.draw.circle(screen, WHITE, (x + 6, y + 6), 2)
            pygame.draw.circle(screen, WHITE, (x + 14, y + 6), 2)
            pygame.draw.circle(screen, BLACK, (x + 6, y + 6), 1)
            pygame.draw.circle(screen, BLACK, (x + 14, y + 6), 1)

    # Thông tin trên màn hình
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (12, 10))

    mode_names = {1: "Easy", 2: "Medium", 3: "Hard"}
    mode_text = font.render(f"Mode: {mode_names[difficulty]}", True, WHITE)
    screen.blit(mode_text, (12, 42))

    skin_text = font.render(f"Skin Lv: {skin_level}", True, WHITE)
    screen.blit(skin_text, (WIDTH - skin_text.get_width() - 12, 10))

    # Thông báo nằm trong dải giao diện phía trên, không đè lên khu vực có rắn.
    if message_timer > 0 and level_message:
        message_surface = notice_font.render(level_message, True, YELLOW)
        max_text_width = WIDTH - 28

        # Tự giảm cỡ chữ nếu thông báo dài.
        notice_size = 22
        while message_surface.get_width() > max_text_width and notice_size > 14:
            notice_size -= 2
            message_surface = pygame.font.SysFont(
                "arial", notice_size, bold=True
            ).render(level_message, True, YELLOW)

        padding_x = 12
        padding_y = 5
        banner_width = min(WIDTH - 16, message_surface.get_width() + padding_x * 2)
        banner_height = message_surface.get_height() + padding_y * 2
        banner_rect = pygame.Rect(0, 0, banner_width, banner_height)
        banner_rect.center = (WIDTH // 2, 61)

        pygame.draw.rect(screen, (22, 22, 22), banner_rect, border_radius=9)
        pygame.draw.rect(screen, GOLD, banner_rect, width=2, border_radius=9)
        message_rect = message_surface.get_rect(center=banner_rect.center)
        screen.blit(message_surface, message_rect)


def draw_game_over():
    game_over_text = big_font.render("Game Over!", True, RED)
    restart_text = font.render("Press R To Restart", True, WHITE)
    menu_text = font.render("Press M For Main Menu", True, WHITE)
    final_score = font.render(f"Final Score: {score}", True, YELLOW)

    screen.blit(
        game_over_text,
        (WIDTH // 2 - game_over_text.get_width() // 2, 165),
    )
    screen.blit(
        final_score,
        (WIDTH // 2 - final_score.get_width() // 2, 235),
    )
    screen.blit(
        restart_text,
        (WIDTH // 2 - restart_text.get_width() // 2, 295),
    )
    screen.blit(
        menu_text,
        (WIDTH // 2 - menu_text.get_width() // 2, 345),
    )


snake, direction, food, score = reset_game()

# Bộ hẹn giờ riêng để game chạy ổn định theo độ khó
move_timer = 0
MOVE_EVENT = pygame.USEREVENT + 1
pygame.time.set_timer(MOVE_EVENT, 1000 // snake_speed)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if game_state == MAIN_MENU:
                if event.key == pygame.K_RETURN:
                    game_state = DIFFICULTY_MENU
                elif event.key == pygame.K_q:
                    running = False

            elif game_state == DIFFICULTY_MENU:
                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    if event.key == pygame.K_1:
                        set_difficulty(1)
                    elif event.key == pygame.K_2:
                        set_difficulty(2)
                    else:
                        set_difficulty(3)

                    pygame.time.set_timer(MOVE_EVENT, 1000 // snake_speed)
                    snake, direction, food, score = reset_game()
                    game_state = PLAYING

            elif game_state == PLAYING:
                # Không cho quay ngược trực tiếp vào thân rắn
                if event.key == pygame.K_UP and direction != (0, CELL_SIZE):
                    direction = (0, -CELL_SIZE)
                elif event.key == pygame.K_DOWN and direction != (0, -CELL_SIZE):
                    direction = (0, CELL_SIZE)
                elif event.key == pygame.K_LEFT and direction != (CELL_SIZE, 0):
                    direction = (-CELL_SIZE, 0)
                elif event.key == pygame.K_RIGHT and direction != (-CELL_SIZE, 0):
                    direction = (CELL_SIZE, 0)

            elif game_state == GAME_OVER:
                if event.key == pygame.K_r:
                    snake, direction, food, score = reset_game()
                    game_state = PLAYING
                elif event.key == pygame.K_m:
                    game_state = MAIN_MENU

        elif event.type == MOVE_EVENT and game_state == PLAYING:
            head_x, head_y = snake[0]
            dx, dy = direction
            new_head = (head_x + dx, head_y + dy)

            # Va vào tường
            if (
                new_head[0] < 0
                or new_head[0] >= WIDTH
                or new_head[1] < HUD_HEIGHT
                or new_head[1] >= BOARD_BOTTOM
            ):
                game_state = GAME_OVER
                continue

            # Va vào thân rắn; cho phép đi vào ô đuôi nếu đuôi sẽ rời ô đó
            body_to_check = snake if new_head == food else snake[:-1]
            if new_head in body_to_check:
                game_state = GAME_OVER
                continue

            snake.insert(0, new_head)

            if new_head == food:
                old_skin_level = skin_level
                score += score_per_food
                update_skin()

                # Chỉ thông báo khi vừa lên cấp màu mới
                if skin_level > old_skin_level:
                    level_message = SKIN_MESSAGES[skin_level]
                    message_timer = 180  # khoảng 3 giây ở 60 FPS

                food = create_food(snake)
            else:
                snake.pop()

    # Giảm thời gian hiển thị thông báo
    if message_timer > 0:
        message_timer -= 1
        if message_timer == 0:
            level_message = ""

    # Vẽ giao diện
    if game_state == MAIN_MENU:
        draw_main_menu()
    elif game_state == DIFFICULTY_MENU:
        draw_difficulty_menu()
    elif game_state == PLAYING:
        screen.fill(BLACK)
        draw_grid()
        draw_game()
    elif game_state == GAME_OVER:
        screen.fill(BLACK)
        draw_grid()
        draw_game()
        # Vẽ lớp phủ Game Over để chữ dễ nhìn
        overlay = pygame.Surface((WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        screen.blit(overlay, (0, 0))
        draw_game_over()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit() 