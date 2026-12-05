"""Pygame screens and gameplay for the Snake project."""
import json
import math
import random
import struct
import time

import pygame

from config import (CELL_SIZE, COLS, FOOD_LIFETIME_MS, HEIGHT, HUD_HEIGHT,
                    LEVEL_FOODS, POWERUP_DURATION_MS, POWERUP_LIFETIME_MS,
                    ROWS, SETTINGS_FILE, WIDTH)

pygame.init()
try:
    pygame.mixer.init()
except pygame.error:
    pass

BACKGROUND = (24, 28, 34)
PANEL = (38, 44, 52)
WHITE = (245, 245, 245)
MUTED = (175, 185, 195)
RED = (220, 55, 55)
GOLD = (245, 205, 45)
CELL_AREA = pygame.Rect(0, HUD_HEIGHT, WIDTH, HEIGHT - HUD_HEIGHT)


def load_settings():
    defaults = {"snake_color": [45, 190, 90], "grid": True, "sound": True}
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as source:
            loaded = json.load(source)
        color = loaded.get("snake_color", defaults["snake_color"])
        if (not isinstance(color, list) or len(color) != 3 or
                any(not isinstance(value, int) or not 0 <= value <= 255 for value in color)):
            color = defaults["snake_color"]
        return {"snake_color": color,
                "grid": bool(loaded.get("grid", True)),
                "sound": bool(loaded.get("sound", True))}
    except (OSError, ValueError, TypeError):
        return defaults


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as destination:
        json.dump(settings, destination, indent=2)
        destination.write("\n")


def make_tone(frequency=660, duration=0.08):
    """Create a short PCM tone using only Python's standard library."""
    rate = 22050
    samples = bytearray()
    for index in range(int(rate * duration)):
        envelope = min(1.0, index / 250, (rate * duration - index) / 400)
        value = int(9000 * max(0.0, envelope) * math.sin(2 * math.pi * frequency * index / rate))
        samples.extend(struct.pack("<h", value))
    try:
        return pygame.mixer.Sound(buffer=bytes(samples))
    except pygame.error:
        return None


class SnakeGame:
    def __init__(self, database):
        self.database = database
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Snake — TSIS 4")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Verdana", 18)
        self.small = pygame.font.SysFont("Verdana", 14)
        self.title = pygame.font.SysFont("Verdana", 34, bold=True)
        self.settings = load_settings()
        self.sound = make_tone()
        self.screen_name = "menu"
        self.username = ""
        self.username_active = True
        self.message = ""
        self.best_score = None
        self.buttons = []
        self.running = True

    def play_sound(self):
        if self.settings["sound"] and self.sound:
            self.sound.play()

    def label(self, text, x, y, color=WHITE, font=None, center=False):
        rendered = (font or self.font).render(text, True, color)
        rect = rendered.get_rect()
        if center:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(rendered, rect)
        return rect

    def button(self, text, x, y, width=230, height=42, action=None):
        rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        hovered = rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(self.screen, (66, 106, 80) if hovered else PANEL, rect, border_radius=8)
        pygame.draw.rect(self.screen, (94, 140, 105), rect, 1, border_radius=8)
        self.label(text, x, y, WHITE, self.font, center=True)
        self.buttons.append((rect, action))

    def heading(self, text, y=76):
        self.label(text, WIDTH // 2, y, WHITE, self.title, center=True)

    def menu_screen(self):
        self.heading("SNAKE", 72)
        self.label("Enter username (1–50 characters):", WIDTH // 2, 126, MUTED, self.small, True)
        box = pygame.Rect(WIDTH // 2 - 165, 145, 330, 42)
        pygame.draw.rect(self.screen, (52, 60, 70), box, border_radius=6)
        pygame.draw.rect(self.screen, (93, 170, 112) if self.username_active else MUTED, box, 2, border_radius=6)
        self.label(self.username or "Type your name…", box.x + 12, box.y + 10,
                   WHITE if self.username else MUTED, self.font)
        self.button("Play", WIDTH // 2, 225, action="play")
        self.button("Leaderboard", WIDTH // 2, 278, action="leaderboard")
        self.button("Settings", WIDTH // 2, 331, action="settings")
        self.button("Quit", WIDTH // 2, 384, action="quit")
        if self.message:
            self.label(self.message, WIDTH // 2, 430, (255, 170, 100), self.small, True)

    def gameover_screen(self):
        self.heading("GAME OVER", 105)
        self.label(f"Player: {self.username}", WIDTH // 2, 173, MUTED, center=True)
        self.label(f"Final score: {self.score}     Level: {self.level}", WIDTH // 2, 213, WHITE, center=True)
        best = "Unavailable" if self.best_score is None else str(max(self.best_score, self.score))
        self.label(f"Personal best: {best}", WIDTH // 2, 250, GOLD, center=True)
        self.button("Retry", WIDTH // 2, 322, action="retry")
        self.button("Main Menu", WIDTH // 2, 375, action="menu")
        if self.message:
            self.label(self.message, WIDTH // 2, 430, (255, 170, 100), self.small, True)

    def leaderboard_screen(self):
        self.heading("LEADERBOARD", 65)
        rows = self.database.top_scores(10)
        if rows is None:
            self.label("Database is unavailable. Configure PostgreSQL to view scores.",
                       WIDTH // 2, 125, (255, 170, 100), self.small, True)
        elif not rows:
            self.label("No scores recorded yet.", WIDTH // 2, 125, MUTED, center=True)
        else:
            self.label("#     Username                     Score    Level    Date", 65, 122, GOLD, self.small)
            for rank, (name, score, level, played_at) in enumerate(rows, 1):
                date = played_at.strftime("%Y-%m-%d") if played_at else "—"
                line = f"{rank:>2}    {str(name)[:20]:<20}       {score:>5}      {level:>3}    {date}"
                self.label(line, 65, 154 + rank * 27, WHITE, self.small)
        if self.database.error:
            self.label("DB: " + self.database.error[:70], WIDTH // 2, HEIGHT - 90,
                       MUTED, self.small, True)
        self.button("Back", WIDTH // 2, HEIGHT - 48, action="menu")

    def settings_screen(self):
        self.heading("SETTINGS", 90)
        self.label(f"Grid overlay: {'ON' if self.settings['grid'] else 'OFF'}  (G)",
                   WIDTH // 2, 175, WHITE, center=True)
        self.label(f"Sound: {'ON' if self.settings['sound'] else 'OFF'}  (S)",
                   WIDTH // 2, 225, WHITE, center=True)
        color = tuple(self.settings["snake_color"])
        pygame.draw.rect(self.screen, color, (WIDTH // 2 - 20, 265, 40, 40), border_radius=7)
        self.label("Snake color  (C to cycle)", WIDTH // 2, 327, WHITE, center=True)
        self.label("Presets: green, blue, purple, orange", WIDTH // 2, 355, MUTED, self.small, True)
        self.button("Save & Back", WIDTH // 2, 420, action="save_settings")

    def draw(self):
        self.screen.fill(BACKGROUND)
        self.buttons = []
        if self.screen_name == "menu":
            self.menu_screen()
        elif self.screen_name == "leaderboard":
            self.leaderboard_screen()
        elif self.screen_name == "settings":
            self.settings_screen()
        elif self.screen_name == "gameover":
            self.gameover_screen()
        elif self.screen_name == "game":
            self.draw_game()
        pygame.display.flip()

    def start_game(self):
        name = self.username.strip()
        if not name:
            self.message = "Enter a username before playing."
            self.screen_name = "menu"
            return
        self.username = name[:50]
        self.best_score = self.database.personal_best(self.username)
        self.message = "" if self.best_score is not None else "Database offline: results may not save."
        self.reset_round()
        self.screen_name = "game"

    def reset_round(self):
        self.snake = [(COLS // 2, ROWS // 2), (COLS // 2 - 1, ROWS // 2),
                      (COLS // 2 - 2, ROWS // 2)]
        self.direction = (1, 0)
        self.pending_direction = self.direction
        self.score = 0
        self.level = 1
        self.food = None
        self.poison = None
        self.powerup = None
        self.power_effect = None
        self.power_effect_until = 0
        self.shield = False
        self.obstacles = set()
        self.paused = False
        self.game_saved = False
        self.next_move_at = pygame.time.get_ticks()
        self.food = self.new_food(self.snake, self.obstacles)
        self.poison = self.new_poison(self.snake, self.obstacles)

    def free_cell(self, snake, obstacles, extras=()):
        occupied = set(snake) | set(obstacles) | set(extras)
        free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in occupied]
        return random.choice(free) if free else None

    def new_food(self, snake, obstacles, extras=()):
        cell = self.free_cell(snake, obstacles, extras)
        if cell is None:
            return None
        return {"cell": cell, "value": random.choice((1, 1, 2, 3)),
                "expires_at": pygame.time.get_ticks() + FOOD_LIFETIME_MS}

    def new_poison(self, snake, obstacles, extras=()):
        cell = self.free_cell(snake, obstacles, extras)
        return {"cell": cell} if cell else None

    def new_powerup(self, snake, obstacles, extras=()):
        cell = self.free_cell(snake, obstacles, extras)
        if cell is None:
            return None
        kind = random.choice(("speed", "slow", "shield"))
        return {"cell": cell, "kind": kind,
                "expires_at": pygame.time.get_ticks() + POWERUP_LIFETIME_MS}

    def place_obstacles(self):
        self.obstacles.clear()
        if self.level < 3:
            return
        # Keep a generous clear radius around the snake's current spawn position.
        head_x, head_y = self.snake[0]
        protected = {(x, y) for x in range(max(0, head_x - 3), min(COLS, head_x + 4))
                     for y in range(max(0, head_y - 3), min(ROWS, head_y + 4))}
        count = min(8 + (self.level - 3) * 3, 42)
        candidates = [(x, y) for x in range(1, COLS - 1) for y in range(1, ROWS - 1)
                      if (x, y) not in protected and (x, y) not in self.snake]
        protected.update(item["cell"] for item in (self.food, self.poison, self.powerup) if item)
        candidates = [cell for cell in candidates if cell not in protected]
        random.shuffle(candidates)
        self.obstacles.update(candidates[:count])

    def finish_game(self):
        self.screen_name = "gameover"
        if not self.game_saved:
            self.game_saved = True
            if not self.database.save_result(self.username, self.score, self.level):
                self.message = "Result not saved: " + self.database.error[:70]
            else:
                self.message = ""
            if self.best_score is not None:
                self.best_score = max(self.best_score, self.score)

    def move(self):
        now = pygame.time.get_ticks()
        if self.power_effect and now >= self.power_effect_until:
            self.power_effect = None
        self.direction = self.pending_direction
        head = (self.snake[0][0] + self.direction[0], self.snake[0][1] + self.direction[1])
        food_cell = self.food["cell"] if self.food else None
        poison_cell = self.poison["cell"] if self.poison else None
        power_cell = self.powerup["cell"] if self.powerup else None
        eating = head == food_cell
        poison_eaten = head == poison_cell
        body = self.snake if eating else self.snake[:-1]
        collision = (head[0] < 0 or head[0] >= COLS or head[1] < 0 or head[1] >= ROWS or
                     head in body or head in self.obstacles)
        if collision:
            if self.shield:
                self.shield = False
                safe_directions = [(0, -1), (1, 0), (0, 1), (-1, 0)]
                random.shuffle(safe_directions)
                for dx, dy in safe_directions:
                    safe_cell = (self.snake[0][0] + dx, self.snake[0][1] + dy)
                    if (0 <= safe_cell[0] < COLS and 0 <= safe_cell[1] < ROWS and
                            safe_cell not in self.snake[:-1] and safe_cell not in self.obstacles):
                        self.direction = (dx, dy)
                        self.pending_direction = (dx, dy)
                        break
                self.play_sound()
                return
            self.finish_game()
            return

        self.snake.insert(0, head)
        if not eating:
            self.snake.pop()
        if eating:
            self.score += self.food["value"]
            previous_level = self.level
            self.level = self.score // LEVEL_FOODS + 1
            if self.level > previous_level:
                self.place_obstacles()
            self.play_sound()
            self.food = self.new_food(self.snake, self.obstacles, (poison_cell, power_cell))
        if poison_eaten:
            self.snake = self.snake[:-2]
            self.play_sound()
            self.poison = None
            if len(self.snake) <= 1:
                self.finish_game()
                return
        if self.poison is None:
            self.poison = self.new_poison(self.snake, self.obstacles,
                                          (self.food["cell"] if self.food else None, power_cell))
        if self.powerup and head == power_cell:
            kind = self.powerup["kind"]
            if kind == "shield":
                self.shield = True
            else:
                self.power_effect = kind
                self.power_effect_until = now + POWERUP_DURATION_MS
            self.powerup = None
            self.play_sound()
        if self.powerup is None and random.random() < 0.003:
            self.powerup = self.new_powerup(
                self.snake, self.obstacles,
                (self.food["cell"] if self.food else None,
                 self.poison["cell"] if self.poison else None))

    def draw_cell(self, cell, color):
        rect = pygame.Rect(cell[0] * CELL_SIZE + 1,
                           HUD_HEIGHT + cell[1] * CELL_SIZE + 1,
                           CELL_SIZE - 2, CELL_SIZE - 2)
        pygame.draw.rect(self.screen, color, rect, border_radius=4)

    def draw_game(self):
        pygame.draw.rect(self.screen, (30, 35, 42), CELL_AREA)
        if self.settings["grid"]:
            for x in range(COLS + 1):
                pygame.draw.line(self.screen, (44, 49, 57),
                                 (x * CELL_SIZE, HUD_HEIGHT), (x * CELL_SIZE, HEIGHT))
            for y in range(ROWS + 1):
                yy = HUD_HEIGHT + y * CELL_SIZE
                pygame.draw.line(self.screen, (44, 49, 57), (0, yy), (WIDTH, yy))
        for cell in self.obstacles:
            self.draw_cell(cell, (105, 112, 125))
        if self.food:
            colors = {1: RED, 2: (255, 145, 45), 3: GOLD}
            self.draw_cell(self.food["cell"], colors[self.food["value"]])
        if self.poison:
            self.draw_cell(self.poison["cell"], (125, 25, 45))
        if self.powerup:
            colors = {"speed": (55, 170, 255), "slow": (125, 100, 235), "shield": (80, 220, 210)}
            self.draw_cell(self.powerup["cell"], colors[self.powerup["kind"]])
        base = tuple(self.settings["snake_color"])
        head_color = tuple(min(255, channel + 45) for channel in base)
        for index, cell in enumerate(self.snake):
            self.draw_cell(cell, head_color if index == 0 else base)
        best = "—" if self.best_score is None else str(self.best_score)
        effect = "Shield" if self.shield else (self.power_effect.title() if self.power_effect else "None")
        food_timer = "" if not self.food else f"Food {self.food['value']}: {max(0, (self.food['expires_at'] - pygame.time.get_ticks() + 999) // 1000)}s"
        hud = f"{self.username}   Score {self.score}   Level {self.level}   Best {best}   Power: {effect}   {food_timer}"
        self.label(hud[:84], 8, 10, WHITE, self.small)
        if self.paused:
            self.label("Paused — press Space to continue", WIDTH // 2, HEIGHT // 2,
                       WHITE, self.font, True)

    def handle_action(self, action):
        if action == "quit":
            self.running = False
        elif action == "play":
            self.start_game()
        elif action == "leaderboard":
            self.screen_name = "leaderboard"
        elif action == "settings":
            self.screen_name = "settings"
        elif action == "menu":
            self.screen_name = "menu"
            self.message = ""
        elif action == "retry":
            self.start_game()
        elif action == "save_settings":
            save_settings(self.settings)
            self.message = ""
            self.screen_name = "menu"

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action in self.buttons:
                if rect.collidepoint(event.pos):
                    self.handle_action(action)
                    return
            if self.screen_name == "menu":
                self.username_active = True
        elif event.type == pygame.KEYDOWN:
            if self.screen_name == "menu":
                if event.key == pygame.K_RETURN:
                    self.start_game()
                elif event.key == pygame.K_BACKSPACE and self.username_active:
                    self.username = self.username[:-1]
                elif self.username_active and event.unicode.isprintable() and len(self.username) < 50:
                    self.username += event.unicode
            elif self.screen_name == "settings":
                if event.key == pygame.K_g:
                    self.settings["grid"] = not self.settings["grid"]
                elif event.key == pygame.K_s:
                    self.settings["sound"] = not self.settings["sound"]
                elif event.key == pygame.K_c:
                    colors = ([45, 190, 90], [55, 140, 235], [175, 90, 220], [245, 145, 45])
                    current = self.settings["snake_color"]
                    self.settings["snake_color"] = list(colors[(colors.index(current) + 1) % len(colors)]
                                                         if current in colors else colors[0])
                elif event.key == pygame.K_ESCAPE:
                    self.screen_name = "menu"
            elif self.screen_name == "leaderboard" and event.key == pygame.K_ESCAPE:
                self.screen_name = "menu"
            elif self.screen_name == "gameover":
                if event.key == pygame.K_r:
                    self.start_game()
                elif event.key == pygame.K_ESCAPE:
                    self.handle_action("menu")
            elif self.screen_name == "game":
                if event.key == pygame.K_ESCAPE:
                    self.finish_game()
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                else:
                    choices = {pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
                               pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0),
                               pygame.K_w: (0, -1), pygame.K_s: (0, 1),
                               pygame.K_a: (-1, 0), pygame.K_d: (1, 0)}
                    candidate = choices.get(event.key)
                    if candidate and candidate != (-self.direction[0], -self.direction[1]):
                        self.pending_direction = candidate

    def run(self):
        while self.running:
            for event in pygame.event.get():
                self.handle_event(event)
            if self.screen_name == "game" and not self.paused:
                now = pygame.time.get_ticks()
                if self.food and now >= self.food["expires_at"]:
                    self.food = self.new_food(self.snake, self.obstacles,
                                              (self.poison["cell"] if self.poison else None,
                                               self.powerup["cell"] if self.powerup else None))
                if self.powerup and now >= self.powerup["expires_at"]:
                    self.powerup = None
                speed = min(6 + (self.level - 1) * 2, 24)
                if self.power_effect == "speed":
                    speed = min(30, speed * 1.5)
                elif self.power_effect == "slow":
                    speed = max(3, speed * 0.55)
                self.move_interval = max(35, int(1000 / speed))
                if not hasattr(self, "next_move_at") or now >= self.next_move_at:
                    self.move()
                    self.next_move_at = now + self.move_interval
            self.draw()
            self.clock.tick(60)
        pygame.quit()

