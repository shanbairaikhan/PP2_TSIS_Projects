import pygame
from snake import Snake
from food import generate_food
from settings import *

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake")

clock = pygame.time.Clock()

snake = Snake()
food = generate_food(snake.body, WIDTH, HEIGHT, BLOCK)

score = 0
level = 1
speed = 5
game_over = False

font = pygame.font.SysFont(None, 30)

while True:
    clock.tick(speed)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        if not game_over:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    snake.set_direction(0, -BLOCK)
                if event.key == pygame.K_DOWN:
                    snake.set_direction(0, BLOCK)
                if event.key == pygame.K_LEFT:
                    snake.set_direction(-BLOCK, 0)
                if event.key == pygame.K_RIGHT:
                    snake.set_direction(BLOCK, 0)

        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                snake = Snake()
                food = generate_food(snake.body, WIDTH, HEIGHT, BLOCK)
                score = 0
                level = 1
                speed = 5
                game_over = False

    if not game_over:
        snake.move()
        head = snake.body[0]

        x, y = head

        # wall collision
        if x < 0 or x >= WIDTH or y < 0 or y >= HEIGHT:
            game_over = True

        # self collision
        if snake.check_self_collision():
            game_over = True

        # eat food
        if head == food:
            snake.grow()
            score += 1

            if score % 3 == 0:
                level += 1
                speed += 2

            food = generate_food(snake.body, WIDTH, HEIGHT, BLOCK)

    # DRAW
    screen.fill((255, 255, 255))

    for segment in snake.body:
        pygame.draw.rect(screen, (0, 200, 0), (*segment, BLOCK, BLOCK))

    pygame.draw.rect(screen, (200, 0, 0), (*food, BLOCK, BLOCK))

    text = font.render(f"Score: {score}  Level: {level}", True, (0, 0, 0))
    screen.blit(text, (10, 10))

    if game_over:
        over = font.render("GAME OVER - Press R", True, (255, 0, 0))
        screen.blit(over, (150, HEIGHT // 2))

    pygame.display.update()