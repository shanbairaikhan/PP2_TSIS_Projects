import pygame
from ball import Ball

pygame.init()

W, H = 800, 600
screen = pygame.display.set_mode((W, H))

ball = Ball(100, 100, 25, W, H)

clock = pygame.time.Clock()
run = True

while run:
    screen.fill((255,255,255))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        ball.move(-ball.speed, 0)
    if keys[pygame.K_RIGHT]:
        ball.move(ball.speed, 0)
    if keys[pygame.K_UP]:
        ball.move(0, -ball.speed)
    if keys[pygame.K_DOWN]:
        ball.move(0, ball.speed)

    ball.draw(screen)

    pygame.display.flip()
    clock.tick(30)

pygame.quit()