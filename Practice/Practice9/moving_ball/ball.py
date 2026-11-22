"""Boundary-checked 50 px red ball with 20 px key-step movement."""
import pygame

RADIUS = 25
STEP = 20


class Ball:
    def __init__(self, x, y, bounds):
        self.x, self.y = x, y
        self.bounds = bounds

    def move(self, dx, dy):
        left, top, width, height = self.bounds
        nx, ny = self.x + dx, self.y + dy
        if left + RADIUS <= nx <= left + width - RADIUS and top + RADIUS <= ny <= top + height - RADIUS:
            self.x, self.y = nx, ny
            return True
        return False

    def handle_key(self, key):
        moves = {pygame.K_UP: (0, -STEP), pygame.K_DOWN: (0, STEP),
                 pygame.K_LEFT: (-STEP, 0), pygame.K_RIGHT: (STEP, 0)}
        if key not in moves:
            return False
        return self.move(*moves[key])

    def draw(self, surface):
        pygame.draw.circle(surface, (230, 30, 40), (self.x, self.y), RADIUS)
