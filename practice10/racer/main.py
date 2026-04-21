import pygame
import random
import os

from player import Player
from coin import Coin
from settings import *

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer")

clock = pygame.time.Clock()

# car image
car_img = pygame.image.load(os.path.join("assets", "car.png"))
car_img = pygame.transform.scale(car_img, (60, 100))

player = Player()

coins = [Coin() for _ in range(5)]

score = 0
speed = COIN_SPEED

font = pygame.font.SysFont("Arial", 28)

running = True
while running:
    clock.tick(FPS)

    screen.fill((50, 50, 50))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # movement
    keys = pygame.key.get_pressed()
    player.move(keys)

    # road line
    pygame.draw.rect(screen, (255,255,255), (WIDTH//2 - 5, 0, 10, HEIGHT))

    # draw car image
    screen.blit(car_img, player.rect.topleft)

    # coins
    for coin in coins:
        coin.update(speed)
        coin.draw(screen)

        if player.rect.colliderect(coin.rect):
            score += 1
            coin.rect.y = -50
            coin.rect.x = random.randint(50, WIDTH - 50)

    # UI
    text = font.render(f"Coins: {score}", True, (255,255,255))
    screen.blit(text, (20, 20))

    pygame.display.update()

pygame.quit()