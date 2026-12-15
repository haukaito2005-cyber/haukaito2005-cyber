import pygame
import sys
import random

# ==================================
# 1. KHOI TAO PYGAME
# ==================================
pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Skyline - スカイライン")

clock = pygame.time.Clock()
FPS = 60

# ==================================
# 2. MAU SAC
# ==================================
SKY_BLUE = (120, 200, 255)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 70)
ORANGE = (255, 140, 40)
OBSTACLE_GREEN = (60, 180, 80)
OBSTACLE_DARK = (35, 130, 55)
DARK_BLUE = (30, 90, 150)
GOLD = (255, 215, 70)

# ==================================
# 3. MAY BAY
# ==================================
plane_x = 150
plane_y = 280
plane_speed = 300

# ==================================
# TUY CHINH MAY BAY
# ==================================
# Nguoi choi co the chon mau va hinh dang may bay
PLANE_COLORS = {
    "YELLOW": (255, 220, 70),
    "RED": (245, 85, 85),
    "BLUE": (75, 155, 245),
    "GREEN": (80, 200, 120),
    "PURPLE": (175, 110, 235),
    "PINK": (255, 135, 190)
}

PLANE_SHAPES = ["CLASSIC", "JET", "WIDE"]
selected_plane_color = "YELLOW"
selected_plane_shape = "CLASSIC"

# ==================================
# 4. CHUONG NGAI VAT
# ==================================
OBSTACLE_WIDTH = 75
OBSTACLE_GAP = 190
OBSTACLE_SPEED = 300
OBSTACLE_INTERVAL = 1.8

obstacle_timer = 0
obstacles = []

# ==================================
# 5. HE THONG DIEM VA DO KHO
# ==================================
score = 0
MAX_SCORE = 999

SPEED_INCREASE = 12
GAP_DECREASE = 5

MAX_OBSTACLE_SPEED = 480
MIN_OBSTACLE_GAP = 130

# 日本語を表示できるフォントを優先して使用する（WindowsではMeiryoが標準的）
japanese_font_path = (
    pygame.font.match_font("meiryo")
    or pygame.font.match_font("yugothic")
    or pygame.font.match_font("msgothic")
    or pygame.font.match_font("noto sans cjk jp")
)

def make_font(size):
    if japanese_font_path:
        return pygame.font.Font(japanese_font_path, size)
    # 日本語フォントが見つからない場合の代替
    return pygame.font.SysFont(None, size)

score_font = make_font(55)
game_font = make_font(65)
small_font = make_font(35)
title_font = make_font(105)
button_font = make_font(24)

def get_difficulty_progress():
    # Tu 0 den 50 diem: chang do kho dau tien
    if score < 50:
        return score / 50

    # Tu 50 den 100 diem: chang do kho thu hai
    elif score < 100:
        return 1 + (score - 50) / 50

    # Tu 100 diem tro di: moi 100 diem la mot chang tiep theo
    return 2 + (score - 100) / 100

# ==================================
# 6. VE MAY BAY
# ==================================
def draw_plane(x, y):
    # Mau than may bay duoc lay tu lua chon cua nguoi choi
    body_color = PLANE_COLORS[selected_plane_color]
    accent_color = ORANGE
    wing_color = WHITE
    if selected_plane_shape == "CLASSIC":
        # Kieu may bay co ban
        pygame.draw.ellipse(screen, body_color, (x, y, 65, 30))
        pygame.draw.polygon(screen, accent_color, [
            (x + 55, y + 5), (x + 85, y + 15), (x + 55, y + 25)
        ])
        pygame.draw.polygon(screen, wing_color, [
            (x + 25, y + 10), (x + 45, y - 10), (x + 55, y + 10)
        ])
        pygame.draw.polygon(screen, accent_color, [
            (x + 5, y + 10), (x - 5, y - 5), (x + 20, y + 10)
        ])

    elif selected_plane_shape == "JET":
        # Kieu phan luc nho gon: kich thuoc nho hon be rong chuong ngai vat.
        # May bay chi rong khoang 65 pixel, trong khi chuong ngai vat rong 75 pixel.
        pygame.draw.polygon(screen, body_color, [
            (x + 2, y + 10), (x + 48, y + 10), (x + 65, y + 16),
            (x + 48, y + 22), (x + 2, y + 22)
        ])
        pygame.draw.polygon(screen, wing_color, [
            (x + 22, y + 11), (x + 39, y - 5),
            (x + 49, y + 11)
        ])
        pygame.draw.polygon(screen, wing_color, [
            (x + 22, y + 21), (x + 39, y + 35),
            (x + 49, y + 21)
        ])
        pygame.draw.polygon(screen, accent_color, [
            (x + 3, y + 11), (x - 3, y + 5), (x + 14, y + 13)
        ])

    elif selected_plane_shape == "WIDE":
        # Kieu canh rong: canh tren va canh duoi lon hon
        pygame.draw.ellipse(screen, body_color, (x, y + 5, 68, 22))
        pygame.draw.polygon(screen, accent_color, [
            (x + 55, y + 7), (x + 85, y + 16), (x + 55, y + 25)
        ])
        pygame.draw.polygon(screen, wing_color, [
            (x + 20, y + 12), (x + 40, y - 13),
            (x + 58, y + 12)
        ])
        pygame.draw.polygon(screen, wing_color, [
            (x + 20, y + 18), (x + 40, y + 43),
            (x + 58, y + 18)
        ])
        pygame.draw.polygon(screen, accent_color, [
            (x + 4, y + 12), (x - 7, y + 2), (x + 20, y + 13)
        ])

# ==================================
# 7. TAO VA VE CHUONG NGAI VAT
# ==================================
def create_obstacle():
    difficulty_progress = get_difficulty_progress()
    current_gap = max(
        MIN_OBSTACLE_GAP,
        OBSTACLE_GAP - int(difficulty_progress * GAP_DECREASE)
    )
    gap_y = random.randint(180, 420)
    top_rect = pygame.Rect(
        SCREEN_WIDTH,
        0,
        OBSTACLE_WIDTH,
        gap_y - current_gap // 2
    )
    bottom_rect = pygame.Rect(
        SCREEN_WIDTH,
        gap_y + current_gap // 2,
        OBSTACLE_WIDTH,
        SCREEN_HEIGHT - (gap_y + current_gap // 2)
    )
    obstacles.append({
        "top": top_rect,
        "bottom": bottom_rect,
        "passed": False
    })

def draw_obstacles():
    for obstacle in obstacles:
        pygame.draw.rect(screen, OBSTACLE_GREEN, obstacle["top"])
        pygame.draw.rect(screen, OBSTACLE_GREEN, obstacle["bottom"])
        pygame.draw.rect(
            screen,
            OBSTACLE_DARK,
            obstacle["top"],
            4
        )
        pygame.draw.rect(
            screen,
            OBSTACLE_DARK,
            obstacle["bottom"],
            4
        )

# ==================================
# 8. KIEM TRA VA CHAM
# ==================================
def check_collision():
    # Hitbox cua JET nho hon, khop voi hinh may bay sau khi thu gon.
    # Cac hinh dang khac giu nguyen hitbox cu.
    if selected_plane_shape == "JET":
        plane_rect = pygame.Rect(plane_x - 3, plane_y - 5, 68, 40)
    else:
        plane_rect = pygame.Rect(plane_x, plane_y, 85, 30)

    # Kiem tra may bay cham bien man hinh theo hitbox hien tai
    if plane_rect.top < 0 or plane_rect.bottom > SCREEN_HEIGHT:
        return True

    # Kiem tra va cham voi chuong ngai vat
    for obstacle in obstacles:
        if plane_rect.colliderect(obstacle["top"]):
            return True
        if plane_rect.colliderect(obstacle["bottom"]):
            return True
    return False

# ==================================
# 9. CAC HAM VE MAN HINH VA NUT BAM
# ==================================
def draw_center_text(text, font, color, y):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, y))
    screen.blit(text_surface, text_rect)

def draw_button(text, rect, mouse_pos):
    # Doi mau khi dua chuot vao nut
    button_color = GOLD if rect.collidepoint(mouse_pos) else DARK_BLUE
    pygame.draw.rect(screen, button_color, rect, border_radius=12)
    pygame.draw.rect(screen, WHITE, rect, 3, border_radius=12)

    text_surface = button_font.render(text, True, WHITE)
    text_rect = text_surface.get_rect(center=rect.center)
    screen.blit(text_surface, text_rect)

def get_menu_buttons():
    return {
        "play": pygame.Rect(300, 345, 200, 48),
        "customize": pygame.Rect(300, 402, 200, 48),
        "instructions": pygame.Rect(300, 459, 200, 48),
        "quit": pygame.Rect(300, 516, 200, 48)
    }

def get_end_buttons():
    return {
        "again": pygame.Rect(300, 370, 200, 52),
        "menu": pygame.Rect(300, 435, 200, 52),
        "quit": pygame.Rect(300, 500, 200, 52)
    }

def draw_main_menu(mouse_pos):
    draw_center_text("SKYLINE", title_font, DARK_BLUE, 125)
    draw_plane(355, 205)
    draw_center_text("飛び立とう！", game_font, WHITE, 310)

    buttons = get_menu_buttons()
    draw_button("ゲーム開始", buttons["play"], mouse_pos)
    draw_button("機体カスタマイズ", buttons["customize"], mouse_pos)
    draw_button("遊び方", buttons["instructions"], mouse_pos)
    draw_button("終了", buttons["quit"], mouse_pos)

def draw_customize(mouse_pos):
    draw_center_text("飛行機のカスタマイズ", game_font, DARK_BLUE, 75)
    draw_center_text("プレビュー", small_font, WHITE, 145)
    draw_plane(355, 165)

    draw_center_text("色を選択", small_font, WHITE, 255)
    color_names = list(PLANE_COLORS.keys())
    color_rects = {}
    swatch_width = 58
    gap = 18
    total_width = len(color_names) * swatch_width + (len(color_names) - 1) * gap
    start_x = (SCREEN_WIDTH - total_width) // 2

    for index, color_name in enumerate(color_names):
        rect = pygame.Rect(start_x + index * (swatch_width + gap), 280,
                           swatch_width, 42)
        color_rects[color_name] = rect
        pygame.draw.rect(screen, PLANE_COLORS[color_name], rect, border_radius=8)
        border_color = GOLD if selected_plane_color == color_name else WHITE
        border_width = 4 if selected_plane_color == color_name else 2
        pygame.draw.rect(screen, border_color, rect, border_width, border_radius=8)

    draw_center_text("機体の形を選択", small_font, WHITE, 365)
    shape_rects = {}
    shape_labels = {"CLASSIC": "標準型", "JET": "ジェット機", "WIDE": "大きな翼"}
    shape_width = 145
    shape_gap = 22
    shape_start_x = (SCREEN_WIDTH - (3 * shape_width + 2 * shape_gap)) // 2

    for index, shape_name in enumerate(PLANE_SHAPES):
        rect = pygame.Rect(shape_start_x + index * (shape_width + shape_gap),
                           390, shape_width, 55)
        shape_rects[shape_name] = rect
        button_color = GOLD if rect.collidepoint(mouse_pos) else DARK_BLUE
        pygame.draw.rect(screen, button_color, rect, border_radius=10)
        border_color = WHITE if selected_plane_shape != shape_name else (255, 245, 150)
        border_width = 3 if selected_plane_shape == shape_name else 2
        pygame.draw.rect(screen, border_color, rect, border_width, border_radius=10)
        # Kich thuoc chu nho hon de vua trong o chon hinh dang
        label = button_font.render(shape_labels[shape_name], True, WHITE)
        screen.blit(label, label.get_rect(center=rect.center))

    back_button = pygame.Rect(300, 485, 200, 52)
    draw_button("メニューに戻る", back_button, mouse_pos)
    return color_rects, shape_rects, back_button

def draw_instructions(mouse_pos):
    draw_center_text("遊び方", title_font, DARK_BLUE, 150)
    draw_center_text("↑キー：上昇", small_font, WHITE, 260)
    draw_center_text("↓キー：下降", small_font, WHITE, 315)
    draw_center_text("障害物を避けて999点を目指そう！", small_font, WHITE, 370)

    back_button = pygame.Rect(300, 455, 200, 55)
    draw_button("戻る", back_button, mouse_pos)
    return back_button

def draw_game_over(mouse_pos):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(170)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    draw_center_text("ゲームオーバー", game_font, (255, 80, 80), 220)
    draw_center_text(f"スコア：{score}", small_font, WHITE, 285)

    buttons = get_end_buttons()
    draw_button("もう一度プレイ", buttons["again"], mouse_pos)
    draw_button("メニューに戻る", buttons["menu"], mouse_pos)
    quit_button = buttons["quit"]
    draw_button("QUIT", quit_button, mouse_pos)

def draw_victory(mouse_pos):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(150)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    for star_x, star_y in [(120, 150), (220, 420), (650, 145),
                           (700, 390), (560, 470), (100, 350)]:
        pygame.draw.circle(screen, GOLD, (star_x, star_y), 6)

    draw_center_text("ゲームクリア！", title_font, GOLD, 155)
    draw_center_text("おめでとう！", game_font, WHITE, 235)
    draw_center_text(f"最終スコア：{score} / {MAX_SCORE}", small_font, GOLD, 305)

    buttons = get_end_buttons()
    draw_button("もう一度プレイ", buttons["again"], mouse_pos)
    draw_button("メニューに戻る", buttons["menu"], mouse_pos)
    quit_button = buttons["quit"]
    draw_button("QUIT", quit_button, mouse_pos)

# ==================================
# 10. VONG LAP GAME
# ==================================
running = True

# Cac trang thai: menu, playing, game_over, victory
game_state = "menu"

def reset_game():
    global plane_y, obstacles, obstacle_timer, score
    plane_y = 280
    obstacles.clear()
    obstacle_timer = 0
    score = 0

while running:
    # ==================================
    # 1. XU LY SU KIEN
    # ==================================
    mouse_pos = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            # ESC de thoat game tu moi man hinh
            if event.key == pygame.K_ESCAPE:
                if game_state in ("instructions", "customize"):
                    game_state = "menu"
                else:
                    running = False

        # Xu ly cac nut bam bang chuot trai
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos

            if game_state == "menu":
                buttons = get_menu_buttons()
                if buttons["play"].collidepoint(mouse_pos):
                    reset_game()
                    game_state = "playing"
                elif buttons["customize"].collidepoint(mouse_pos):
                    game_state = "customize"
                elif buttons["instructions"].collidepoint(mouse_pos):
                    game_state = "instructions"
                elif buttons["quit"].collidepoint(mouse_pos):
                    running = False

            elif game_state == "customize":
                # Xu ly chon mau va hinh dang may bay
                color_names = list(PLANE_COLORS.keys())
                swatch_width = 58
                gap = 18
                total_width = len(color_names) * swatch_width + (len(color_names) - 1) * gap
                start_x = (SCREEN_WIDTH - total_width) // 2

                for index, color_name in enumerate(color_names):
                    color_rect = pygame.Rect(
                        start_x + index * (swatch_width + gap), 280,
                        swatch_width, 42
                    )
                    if color_rect.collidepoint(mouse_pos):
                        selected_plane_color = color_name

                shape_width = 145
                shape_gap = 22
                shape_start_x = (SCREEN_WIDTH - (3 * shape_width + 2 * shape_gap)) // 2
                for index, shape_name in enumerate(PLANE_SHAPES):
                    shape_rect = pygame.Rect(
                        shape_start_x + index * (shape_width + shape_gap),
                        390, shape_width, 55
                    )
                    if shape_rect.collidepoint(mouse_pos):
                        selected_plane_shape = shape_name

                back_button = pygame.Rect(300, 485, 200, 52)
                if back_button.collidepoint(mouse_pos):
                    game_state = "menu"

            elif game_state == "instructions":
                back_button = pygame.Rect(300, 455, 200, 55)
                if back_button.collidepoint(mouse_pos):
                    game_state = "menu"

            elif game_state in ("game_over", "victory"):
                if pygame.Rect(300, 370, 200, 52).collidepoint(mouse_pos):
                    reset_game()
                    game_state = "playing"
                elif pygame.Rect(300, 435, 200, 52).collidepoint(mouse_pos):
                    reset_game()
                    game_state = "menu"
                elif pygame.Rect(300, 500, 200, 52).collidepoint(mouse_pos):
                    running = False

    dt = clock.tick(FPS) / 1000

    # ==================================
    # 2. CAP NHAT GAME
    # ==================================
    if game_state == "playing":

        # Dieu khien may bay
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            plane_y -= plane_speed * dt

        if keys[pygame.K_DOWN]:
            plane_y += plane_speed * dt

        # Tao chuong ngai vat
        obstacle_timer += dt

        while obstacle_timer >= OBSTACLE_INTERVAL:
            create_obstacle()
            obstacle_timer -= OBSTACLE_INTERVAL

        # Tinh tien trinh va toc do tang dan theo diem
        difficulty_progress = get_difficulty_progress()

        current_obstacle_speed = min(
            OBSTACLE_SPEED + int(difficulty_progress * SPEED_INCREASE),
            MAX_OBSTACLE_SPEED
        )

        # Di chuyen chuong ngai vat va tinh diem
        for obstacle in obstacles:
            obstacle["top"].x -= int(current_obstacle_speed * dt)
            obstacle["bottom"].x -= int(current_obstacle_speed * dt)

            if obstacle["top"].right < plane_x and not obstacle["passed"]:

                # Khong cho diem vuot qua 999
                score = min(score + 1, MAX_SCORE)
                obstacle["passed"] = True

                # Dat 999 diem thi chuyen sang man hinh chien thang
                if score >= MAX_SCORE:
                    game_state = "victory"
                    break

        # Xoa chuong ngai vat da ra khoi man hinh
        obstacles = [
            obstacle for obstacle in obstacles
            if obstacle["top"].right > 0
        ]

        # Chi kiem tra va cham neu van dang choi
        if game_state == "playing" and check_collision():
            game_state = "game_over"

    # ==================================
    # 3. VE GIAO DIEN
    # ==================================
    screen.fill(SKY_BLUE)

    if game_state == "menu":
        draw_main_menu(mouse_pos)

    elif game_state == "customize":
        draw_customize(mouse_pos)

    elif game_state == "instructions":
        draw_instructions(mouse_pos)

    else:
        # Ve chuong ngai vat va may bay trong luc choi / man hinh ket thuc
        draw_obstacles()
        draw_plane(plane_x, plane_y)

        score_text = score_font.render(f"スコア：{score}", True, WHITE)
        screen.blit(score_text, (20, 20))

        if game_state == "game_over":
            draw_game_over(mouse_pos)
        elif game_state == "victory":
            draw_victory(mouse_pos)

    pygame.display.flip()

# ==================================
# 11. KET THUC GAME
# ==================================

pygame.quit()
sys.exit()