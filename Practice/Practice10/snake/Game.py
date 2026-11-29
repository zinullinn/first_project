"""Grid-based Snake with safe food placement, score and speed-based levels."""
import random
import sys

import pygame

pygame.init()

CELL = 20
COLS, ROWS = 30, 30
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
FPS = 60
LEVEL_FOODS = 4
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 18)

GREEN = (45, 190, 90)
DARK_GREEN = (20, 115, 55)
RED = (220, 55, 55)
BACKGROUND = (24, 28, 34)
WHITE = (245, 245, 245)


def new_food(snake):
    """Return an unoccupied grid cell, or None if the board is full."""
    free_cells = [(x, y) for x in range(COLS) for y in range(ROWS)
                  if (x, y) not in snake]
    return random.choice(free_cells) if free_cells else None


def draw_cell(color, cell):
    pygame.draw.rect(screen, color,
                     (cell[0] * CELL, cell[1] * CELL, CELL - 1, CELL - 1),
                     border_radius=4)


def center_message(message, y, color=WHITE):
    label = font.render(message, True, color)
    screen.blit(label, label.get_rect(center=(WIDTH // 2, y)))


def main():
    # Start with a short body centered on the board and moving right.
    snake = [(COLS // 2, ROWS // 2), (COLS // 2 - 1, ROWS // 2),
             (COLS // 2 - 2, ROWS // 2)]
    direction = (1, 0)
    pending_direction = direction
    food = new_food(snake)
    score = 0
    level = 1
    game_over = False
    paused = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if game_over and event.key == pygame.K_r:
                    return main()
                if event.key == pygame.K_SPACE and not game_over:
                    paused = not paused
                # Reject a direct 180-degree turn, which would hit the body.
                choices = {pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
                           pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0)}
                if event.key in choices:
                    candidate = choices[event.key]
                    if candidate != (-direction[0], -direction[1]):
                        pending_direction = candidate

        if not game_over and not paused:
            direction = pending_direction
            head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
            eating = head == food
            # Moving into the tail's old cell is safe if the tail moves away.
            body_to_check = snake if eating else snake[:-1]
            if (head[0] < 0 or head[0] >= COLS or head[1] < 0 or
                    head[1] >= ROWS or head in body_to_check):
                game_over = True
            else:
                snake.insert(0, head)
                if eating:
                    score += 1
                    new_level = score // LEVEL_FOODS + 1
                    if new_level > level:
                        level = new_level
                    food = new_food(snake)
                else:
                    snake.pop()

        screen.fill(BACKGROUND)
        if food is not None:
            draw_cell(RED, food)
        for index, cell in enumerate(snake):
            draw_cell(GREEN if index == 0 else DARK_GREEN, cell)

        # Display score and level on a reserved top strip.
        hud = font.render(f"Score: {score}    Level: {level}", True, WHITE)
        screen.blit(hud, (8, 6))
        if game_over:
            center_message("Game over! Press R to restart", HEIGHT // 2)
        elif paused:
            center_message("Paused - press Space to continue", HEIGHT // 2)
        elif food is None:
            center_message("You filled the board!", HEIGHT // 2)
        pygame.display.flip()
        # Each level adds speed, up to a sensible maximum.
        clock.tick(min(6 + (level - 1) * 2, 24))


main()
pygame.quit()
sys.exit()
