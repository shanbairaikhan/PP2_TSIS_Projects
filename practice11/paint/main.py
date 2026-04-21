import pygame
from tools import *

pygame.init()

screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Paint Practice 11")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

color = BLACK
tool = "brush"

drawing = False
start_pos = None

screen.fill(WHITE)

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # mouse down
        if event.type == pygame.MOUSEBUTTONDOWN:
            drawing = True
            start_pos = event.pos

        # mouse up (shape draw)
        if event.type == pygame.MOUSEBUTTONUP:
            drawing = False
            end_pos = event.pos

            if tool == "square":
                draw_square(screen, color, start_pos, end_pos)

            elif tool == "right_triangle":
                draw_right_triangle(screen, color, start_pos, end_pos)

            elif tool == "equilateral_triangle":
                draw_equilateral_triangle(screen, color, start_pos, end_pos)

            elif tool == "rhombus":
                draw_rhombus(screen, color, start_pos, end_pos)

        # keyboard controls
        if event.type == pygame.KEYDOWN:

            # tools
            if event.key == pygame.K_b:
                tool = "brush"

            if event.key == pygame.K_e:
                tool = "eraser"

            if event.key == pygame.K_s:
                tool = "square"

            if event.key == pygame.K_t:
                tool = "right_triangle"

            if event.key == pygame.K_y:
                tool = "equilateral_triangle"

            if event.key == pygame.K_r:
                tool = "rhombus"

            # colors
            if event.key == pygame.K_1:
                color = BLACK

            if event.key == pygame.K_2:
                color = RED

            if event.key == pygame.K_3:
                color = BLUE

    # brush / eraser (continuous drawing)
    if drawing and tool == "brush":
        pygame.draw.circle(screen, color, pygame.mouse.get_pos(), 5)

    if drawing and tool == "eraser":
        pygame.draw.circle(screen, WHITE, pygame.mouse.get_pos(), 10)

    pygame.display.update()

pygame.quit()