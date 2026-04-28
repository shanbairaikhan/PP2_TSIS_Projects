import pygame
import random

WIDTH, HEIGHT = 600, 400
GRID_SIZE = 20


class SnakeGame:
    def __init__(self, screen, db, player_id, settings):
        self.screen = screen
        self.db = db
        self.player_id = player_id
        self.settings = settings

        self.snake = [(100, 100), (80, 100), (60, 100)]
        self.direction = (GRID_SIZE, 0)

        self.score = 0
        self.level = 1
        self.running = True

        # PERSONAL BEST
        self.personal_best = self.db.get_personal_best(self.player_id)

        self.base_speed = 7
        self.speed = self.base_speed

        self.clock = pygame.time.Clock()

        self.obstacles = []

        self.food = self.spawn_safe()
        self.poison = self.spawn_safe()

        # ---------- POWER-UP ----------
        self.powerup = None
        self.powerup_type = None
        self.powerup_spawn_time = 0
        self.powerup_active_until = 0
        self.shield = False

        self.spawn_powerup()

    
    def random_cell(self):
        return (
            random.randint(0, (WIDTH // GRID_SIZE) - 1) * GRID_SIZE,
            random.randint(0, (HEIGHT // GRID_SIZE) - 1) * GRID_SIZE
        )

    def spawn_safe(self):
        while True:
            pos = self.random_cell()
            if pos not in self.snake and pos not in self.obstacles:
                return pos

    
    def spawn_powerup(self):
        self.powerup = self.spawn_safe()
        self.powerup_type = random.choice(["speed", "slow", "shield"])
        self.powerup_spawn_time = pygame.time.get_ticks()

    def apply_powerup(self):
        now = pygame.time.get_ticks()

        if self.powerup_type == "speed":
            self.speed = 12
            self.powerup_active_until = now + 5000

        elif self.powerup_type == "slow":
            self.speed = 4
            self.powerup_active_until = now + 5000

        elif self.powerup_type == "shield":
            self.shield = True

    def update_powerup_timer(self):
        now = pygame.time.get_ticks()

        if self.powerup and now - self.powerup_spawn_time > 8000:
            self.spawn_powerup()

        if self.powerup_active_until and now > self.powerup_active_until:
            self.speed = self.base_speed
            self.powerup_active_until = 0

    #OBSTACLES
    def generate_obstacles(self):
        self.obstacles = []
        if self.level < 3:
            return

        for _ in range(self.level * 3):
            while True:
                pos = self.random_cell()
                if pos not in self.snake:
                    self.obstacles.append(pos)
                    break

    #INPUT
    def handle_keys(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.direction = (0, -GRID_SIZE)
                elif event.key == pygame.K_DOWN:
                    self.direction = (0, GRID_SIZE)
                elif event.key == pygame.K_LEFT:
                    self.direction = (-GRID_SIZE, 0)
                elif event.key == pygame.K_RIGHT:
                    self.direction = (GRID_SIZE, 0)

    # MOVE 
    def move(self):
        head = self.snake[0]
        dx, dy = self.direction
        new_head = (head[0] + dx, head[1] + dy)

        self.snake.insert(0, new_head)

        # FOOD
        if new_head == self.food:
            self.score += 1

            # обновляем personal best
            if self.score > self.personal_best:
                self.personal_best = self.score

            self.food = self.spawn_safe()
            self.poison = self.spawn_safe()

            if self.score % 3 == 0:
                self.level += 1
                self.generate_obstacles()
        else:
            self.snake.pop()

        # POISON
        if new_head == self.poison:
            self.poison = self.spawn_safe()
            if len(self.snake) > 2:
                self.snake = self.snake[:-2]
            else:
                self.running = False

        # POWER-UP
        if self.powerup and new_head == self.powerup:
            self.apply_powerup()
            self.powerup = None
            self.spawn_powerup()

    # COLLISION 
    def check_collision(self):
        head = self.snake[0]

        hit = (
            head[0] < 0 or head[0] >= WIDTH or
            head[1] < 0 or head[1] >= HEIGHT or
            head in self.snake[1:] or
            head in self.obstacles
        )

        if hit:
            if self.shield:
                self.shield = False
            else:
                self.running = False

    #  DRAW 
    def draw(self):
        self.screen.fill((0, 0, 0))

        # snake
        color = tuple(self.settings["snake_color"])
        for part in self.snake:
            pygame.draw.rect(self.screen, color, (*part, GRID_SIZE, GRID_SIZE))

        # food
        pygame.draw.rect(self.screen, (0, 200, 0), (*self.food, GRID_SIZE, GRID_SIZE))

        # poison
        pygame.draw.rect(self.screen, (255, 0, 0), (*self.poison, GRID_SIZE, GRID_SIZE))

        # power-up
        if self.powerup:
            if self.powerup_type == "speed":
                c = (0, 0, 255)
            elif self.powerup_type == "slow":
                c = (255, 255, 0)
            else:
                c = (0, 255, 255)

            pygame.draw.rect(self.screen, c, (*self.powerup, GRID_SIZE, GRID_SIZE))

        # obstacles
        for o in self.obstacles:
            pygame.draw.rect(self.screen, (120, 120, 120), (*o, GRID_SIZE, GRID_SIZE))

        # UI
        font = pygame.font.SysFont("Arial", 20)

        ui = f"Score: {self.score}  Level: {self.level}  Best: {self.personal_best}"
        if self.shield:
            ui += "  [SHIELD]"

        text = font.render(ui, True, (255, 255, 255))
        self.screen.blit(text, (10, 10))

        pygame.display.update()

    # ---------------- SAVE ----------------
    def save_result(self):
        self.db.save_game(self.player_id, self.score, self.level)

    # ---------------- RUN ----------------
    def run(self):
        self.generate_obstacles()

        while self.running:
            self.clock.tick(self.speed)

            self.handle_keys()
            self.move()
            self.check_collision()
            self.update_powerup_timer()
            self.draw()

        self.save_result()