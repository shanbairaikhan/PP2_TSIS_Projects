import pygame
import random
import os

pygame.init()

# Screen
WIDTH, HEIGHT = 600, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer Practice 11")

clock = pygame.time.Clock()

# Colors
GRAY = (50, 50, 50)
WHITE = (255, 255, 255)
YELLOW = (255, 215, 0)

# Load car image
car_img = pygame.image.load(os.path.join("assets", "car.png"))
car_img = pygame.transform.scale(car_img, (60, 100))

# Player
car_x = WIDTH // 2 - 30
car_y = HEIGHT - 130
car_speed = 7

# Coins
coins = []

def spawn_coin():
    x = random.randint(50, WIDTH - 50)
    y = random.randint(-600, -50)
    weight = random.choice([1, 2, 3])
    coins.append([x, y, weight])

for _ in range(5):
    spawn_coin()

# Score + speed
score = 0
enemy_speed = 5

font = pygame.font.SysFont("Arial", 28)

running = True
while running:
    clock.tick(60)

    screen.fill(GRAY)

    # quit event
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # controls
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and car_x > 0:
        car_x -= car_speed
    if keys[pygame.K_RIGHT] and car_x < WIDTH - 60:
        car_x += car_speed

    car_rect = pygame.Rect(car_x, car_y, 60, 100)

    # draw road line
    pygame.draw.rect(screen, WHITE, (WIDTH//2 - 5, 0, 10, HEIGHT))

    # draw car
    screen.blit(car_img, (car_x, car_y))

    # coins logic
    for coin in coins[:]:
        coin[1] += enemy_speed

        # color by weight
        color = (255, 215, 0) if coin[2] == 1 else (255, 165, 0) if coin[2] == 2 else (255, 0, 0)

        pygame.draw.circle(screen, color, (coin[0], coin[1]), 12)

        coin_rect = pygame.Rect(coin[0]-12, coin[1]-12, 24, 24)

        # collision
        if car_rect.colliderect(coin_rect):
            score += coin[2]
            coins.remove(coin)
            spawn_coin()

            # Practice 11 rule: speed increases
            if score % 5 == 0:
                enemy_speed += 1

        # respawn
        if coin[1] > HEIGHT:
            coins.remove(coin)
            spawn_coin()

    # UI
    text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(text, (20, 20))

    pygame.display.update()

pygame.quit()