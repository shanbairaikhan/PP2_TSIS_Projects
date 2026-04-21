import random
import time
import pygame

class Food:
    def __init__(self, width, height, block):
        self.spawn(width, height, block)

    def spawn(self, width, height, block):
        self.x = random.randrange(0, width, block)
        self.y = random.randrange(0, height, block)

        self.weight = random.choice([1, 2, 3])  
        self.spawn_time = time.time()

    def expired(self):
        return time.time() - self.spawn_time > 6  

    def draw(self, screen, block):
        color = (0, 255, 0) if self.weight == 1 else (255, 165, 0) if self.weight == 2 else (255, 0, 0)
        pygame.draw.rect(screen, color, (self.x, self.y, block, block))