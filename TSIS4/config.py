"""Shared settings and board constants for Snake."""
import os

CELL_SIZE = 20
COLS = 30
ROWS = 30
HUD_HEIGHT = 42
WIDTH = COLS * CELL_SIZE
HEIGHT = ROWS * CELL_SIZE + HUD_HEIGHT
LEVEL_FOODS = 4
FOOD_LIFETIME_MS = 7000
POWERUP_LIFETIME_MS = 8000
POWERUP_DURATION_MS = 5000

# Set these environment variables for your PostgreSQL server. Defaults match
# the standard local PostgreSQL installation and can be changed as needed.
DB_CONFIG = {
    "host": os.getenv("SNAKE_DB_HOST", "localhost"),
    "port": int(os.getenv("SNAKE_DB_PORT", "5432")),
    "dbname": os.getenv("SNAKE_DB_NAME", "snake_game"),
    "user": os.getenv("SNAKE_DB_USER", "postgres"),
    "password": os.getenv("SNAKE_DB_PASSWORD", ""),
}

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")
