import pygame
import random
from settings import WIDTH

class Coin:
    def __init__(self):
        self.rect = pygame.Rect(
            random.randint(50, WIDTH - 50),
            -50,
            20,
            20
        )

    def update(self, speed):
        self.rect.y += speed

        if self.rect.y > 700:
            self.rect.y = -50
            self.rect.x = random.randint(50, WIDTH - 50)

    def draw(self, screen):
        pygame.draw.circle(screen, (255, 215, 0), self.rect.center, 10)