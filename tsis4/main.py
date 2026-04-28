import pygame
from db import Database
from game import SnakeGame
from config import load_settings, save_settings

pygame.init()

# ---------------- WINDOW ----------------
WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

font = pygame.font.SysFont("Arial", 24)
title_font = pygame.font.SysFont("Arial", 42)
clock = pygame.time.Clock()

# ---------------- DB & SETTINGS ----------------
db = Database()
settings = load_settings()

# ---------------- STATES ----------------
MENU, LEADERBOARD, SETTINGS = "menu", "leaderboard", "settings"
state = MENU

username = ""
player_id = None
running = True

# ---------------- VISUAL UTILS ----------------
fade_alpha = 255  # для fade-in


def draw_gradient(surface, top, bottom):
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def draw_text_shadow(text, font, color, x, y):
    shadow = font.render(text, True, (0, 0, 0))
    main = font.render(text, True, color)
    screen.blit(shadow, (x + 2, y + 2))
    screen.blit(main, (x, y))


def apply_fade():
    global fade_alpha
    if fade_alpha > 0:
        fade = pygame.Surface((WIDTH, HEIGHT))
        fade.set_alpha(fade_alpha)
        fade.fill((0, 0, 0))
        screen.blit(fade, (0, 0))
        fade_alpha -= 5


# ---------------- BUTTON CLASS ----------------
class Button:
    def __init__(self, text, x, y, w, h):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)
        self.scale = 1.0

    def draw(self, screen):
        mouse = pygame.mouse.get_pos()
        hovered = self.rect.collidepoint(mouse)

        # плавный scale
        if hovered:
            self.scale = min(self.scale + 0.05, 1.1)
        else:
            self.scale = max(self.scale - 0.05, 1.0)

        scaled = self.rect.inflate(
            self.rect.width * (self.scale - 1),
            self.rect.height * (self.scale - 1)
        )

        # glow
        if hovered:
            glow = scaled.inflate(10, 10)
            pygame.draw.rect(screen, (0, 255, 150), glow, border_radius=12)

        pygame.draw.rect(screen, (30, 30, 40), scaled, border_radius=10)

        txt = font.render(self.text, True, (255, 255, 255))
        screen.blit(txt, txt.get_rect(center=scaled.center))

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos)


# ---------------- BUTTONS ----------------
play_btn = Button("PLAY", 200, 130, 200, 50)
leader_btn = Button("LEADERBOARD", 200, 190, 200, 50)
settings_btn = Button("SETTINGS", 200, 250, 200, 50)
quit_btn = Button("QUIT", 200, 310, 200, 50)


# ---------------- DRAW MENU ----------------
def draw_menu():
    draw_gradient(screen, (10, 10, 25), (30, 70, 90))

    draw_text_shadow("SNAKE GAME", title_font, (0, 255, 150), 150, 40)

    name = "Player: " + (username if username else "_")
    draw_text_shadow(name, font, (220, 220, 220), 200, 95)

    play_btn.draw(screen)
    leader_btn.draw(screen)
    settings_btn.draw(screen)
    quit_btn.draw(screen)

    apply_fade()
    pygame.display.update()


# ---------------- LEADERBOARD ----------------
def draw_leaderboard():
    draw_gradient(screen, (15, 10, 20), (40, 40, 70))

    draw_text_shadow("LEADERBOARD", title_font, (255, 255, 0), 130, 30)

    data = db.get_top_scores()
    y = 90

    for i, row in enumerate(data):
        name, score, lvl, _ = row
        text = f"{i+1}. {name} | {score} | lvl {lvl}"
        draw_text_shadow(text, font, (255, 255, 255), 120, y)
        y += 28

    draw_text_shadow("Press B to go back", font, (150, 150, 150), 160, 350)

    apply_fade()
    pygame.display.update()


# ---------------- SETTINGS ----------------
def draw_settings():
    draw_gradient(screen, (10, 20, 30), (20, 50, 70))

    draw_text_shadow("SETTINGS", title_font, (0, 200, 255), 170, 40)

    draw_text_shadow(f"Snake color: {settings['snake_color']}", font, (255,255,255), 120,120)
    draw_text_shadow(f"Grid: {settings['grid']}", font, (255,255,255), 120,160)

    draw_text_shadow("C - change color", font, (150,150,150), 120,230)
    draw_text_shadow("G - toggle grid", font, (150,150,150), 120,260)
    draw_text_shadow("B - back", font, (150,150,150), 120,290)

    apply_fade()
    pygame.display.update()


# ---------------- GAME OVER ----------------
def game_over_screen(score, level):
    best = db.get_personal_best(player_id)

    local_fade = 255

    while True:
        screen.fill((0, 0, 0))

        draw_text_shadow("GAME OVER", title_font, (255, 60, 60), 160, 80)
        draw_text_shadow(f"Score: {score}", font, (255,255,255), 230, 150)
        draw_text_shadow(f"Level: {level}", font, (255,255,255), 230, 180)
        draw_text_shadow(f"Best: {best}", font, (0,255,0), 230, 210)

        draw_text_shadow("R - Retry | M - Menu", font, (150,150,150), 170, 270)

        if local_fade > 0:
            fade = pygame.Surface((WIDTH, HEIGHT))
            fade.set_alpha(local_fade)
            fade.fill((0, 0, 0))
            screen.blit(fade, (0, 0))
            local_fade -= 6

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return "retry"
                if event.key == pygame.K_m:
                    return "menu"


# ---------------- MAIN LOOP ----------------
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # -------- MENU --------
        if state == MENU:

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                else:
                    if len(event.unicode) == 1:
                        username += event.unicode

            if play_btn.is_clicked(event):
                if username:
                    player_id = db.get_or_create_player(username)

                    game = SnakeGame(screen, db, player_id, settings)
                    game.run()

                    result = game_over_screen(game.score, game.level)

                    if result == "menu":
                        username = ""

            if leader_btn.is_clicked(event):
                state = LEADERBOARD

            if settings_btn.is_clicked(event):
                state = SETTINGS

            if quit_btn.is_clicked(event):
                running = False

        # -------- LEADERBOARD --------
        elif state == LEADERBOARD:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_b:
                state = MENU

        # -------- SETTINGS --------
        elif state == SETTINGS:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_g:
                    settings["grid"] = not settings["grid"]

                elif event.key == pygame.K_c:
                    settings["snake_color"] = [
                        (settings["snake_color"][0] + 50) % 256,
                        (settings["snake_color"][1] + 80) % 256,
                        (settings["snake_color"][2] + 30) % 256,
                    ]

                elif event.key == pygame.K_b:
                    save_settings(settings)
                    state = MENU

    # -------- DRAW --------
    if state == MENU:
        draw_menu()
    elif state == LEADERBOARD:
        draw_leaderboard()
    elif state == SETTINGS:
        draw_settings()

db.close()
pygame.quit()