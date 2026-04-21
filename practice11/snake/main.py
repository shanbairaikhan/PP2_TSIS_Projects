import pygame
from snake import Snake
from food import Food
from settings import *

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Practice 11")

clock = pygame.time.Clock()

snake = Snake()
food = Food(WIDTH, HEIGHT, BLOCK)

score = 0
level = 1
speed = FPS

font = pygame.font.SysFont(None, 30)

game_over = False

while True:
    clock.tick(speed)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                snake = Snake()
                food = Food(WIDTH, HEIGHT, BLOCK)
                score = 0
                level = 1
                speed = FPS
                game_over = False

    keys = pygame.key.get_pressed()

    if not game_over:
        if keys[pygame.K_UP]:
            snake.set_direction(0, -BLOCK)
        if keys[pygame.K_DOWN]:
            snake.set_direction(0, BLOCK)
        if keys[pygame.K_LEFT]:
            snake.set_direction(-BLOCK, 0)
        if keys[pygame.K_RIGHT]:
            snake.set_direction(BLOCK, 0)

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
        if head == (food.x, food.y):
            snake.grow()
            score += food.weight
            food.spawn(WIDTH, HEIGHT, BLOCK)

            # level system
            if score % 5 == 0:
                level += 1
                speed += 1

        # food timer
        if food.expired():
            food.spawn(WIDTH, HEIGHT, BLOCK)

    # DRAW
    screen.fill((0, 0, 0))

    # snake
    for segment in snake.body:
        pygame.draw.rect(screen, (0, 200, 0), (segment[0], segment[1], BLOCK, BLOCK))

    # food
    food.draw(screen, BLOCK)

    # UI
    text = font.render(f"Score: {score}  Level: {level}", True, (255, 255, 255))
    screen.blit(text, (10, 10))

    if game_over:
        over = font.render("GAME OVER - Press R", True, (255, 0, 0))
        screen.blit(over, (150, HEIGHT // 2))

    pygame.display.update()