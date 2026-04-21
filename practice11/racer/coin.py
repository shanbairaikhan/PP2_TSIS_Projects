import pygame
import random
from setting import WIDTH

class Coin:
    def __init__(self):
        self.spawn()

    def spawn(self):
        self.weight = random.choice([1, 2, 3])

        self.rect = pygame.Rect(
            random.randint(50, WIDTH - 50),
            -50,
            20,
            20
        )

    def update(self, speed):
        self.rect.y += speed

        if self.rect.y > 700:
            self.spawn()

    def draw(self, screen):
        if self.weight == 1:
            color = (255, 215, 0)
        elif self.weight == 2:
            color = (255, 165, 0)
        else:
            color = (255, 0, 0)

        pygame.draw.circle(screen, color, self.rect.center, 10)