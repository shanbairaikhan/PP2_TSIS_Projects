import pygame

class Ball:
    def __init__(self, x, y, radius, w, h):
        self.x = x
        self.y = y
        self.radius = radius
        self.w = w
        self.h = h
        self.speed = 20

    def move(self, dx, dy):
        if self.radius <= self.x + dx <= self.w - self.radius:
            self.x += dx
        if self.radius <= self.y + dy <= self.h - self.radius:
            self.y += dy

    def draw(self, screen):
        pygame.draw.circle(screen, (255,0,0), (self.x, self.y), self.radius)