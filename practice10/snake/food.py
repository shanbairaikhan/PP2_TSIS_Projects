import random

def generate_food(snake_body, width, height, block):
    while True:
        food = (
            random.randrange(0, width, block),
            random.randrange(0, height, block)
        )
        if food not in snake_body:
            return food