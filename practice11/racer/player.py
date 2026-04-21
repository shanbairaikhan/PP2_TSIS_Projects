import pygame

class Player:
    def __init__(self):
        self.rect = pygame.Rect(270, 550, 60, 100)

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.rect.x > 0:
            self.rect.x -= 5
        if keys[pygame.K_RIGHT] and self.rect.x < 540:
            self.rect.x += 5

    def draw(self, screen):
        pygame.draw.rect(screen, (0, 0, 0), self.rect)