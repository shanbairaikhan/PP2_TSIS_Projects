import pygame



def draw_square(screen, color, start, end):
    size = min(abs(end[0]-start[0]), abs(end[1]-start[1]))
    x, y = start
    pygame.draw.rect(screen, color, (x, y, size, size), 2)


def draw_right_triangle(screen, color, start, end):
    pygame.draw.polygon(screen, color, [
        start,
        (start[0], end[1]),
        end
    ], 2)


def draw_equilateral_triangle(screen, color, start, end):
    x1, y1 = start
    x2, y2 = end
    mid_x = (x1 + x2) // 2

    pygame.draw.polygon(screen, color, [
        (mid_x, y1),
        (x1, y2),
        (x2, y2)
    ], 2)


def draw_rhombus(screen, color, start, end):
    x1, y1 = start
    x2, y2 = end

    mid_x = (x1 + x2) // 2
    mid_y = (y1 + y2) // 2

    pygame.draw.polygon(screen, color, [
        (mid_x, y1),
        (x2, mid_y),
        (mid_x, y2),
        (x1, mid_y)
    ], 2)