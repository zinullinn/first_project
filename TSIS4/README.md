# TSIS 4 — Snake Game

Pygame Snake with weighted and disappearing food, poison, temporary power-ups,
level obstacles, JSON preferences, and a PostgreSQL leaderboard.

## Run

Install the two project dependencies:

```powershell
py -m pip install pygame psycopg2-binary
py main.py
```

Create a PostgreSQL database named `snake_game`, then set the connection values
before launching. The defaults are `localhost:5432`, database `snake_game`,
user `postgres`, and an empty password.

```powershell
$env:SNAKE_DB_HOST = "localhost"
$env:SNAKE_DB_PORT = "5432"
$env:SNAKE_DB_NAME = "snake_game"
$env:SNAKE_DB_USER = "postgres"
$env:SNAKE_DB_PASSWORD = "your-password"
py main.py
```

The game creates the `players` and `game_sessions` tables at startup. The same
schema is also provided in `schema.sql` for manual setup. If the server or the
Python driver is unavailable, the game remains playable and reports that score
storage and leaderboard reads are offline.

## Controls

- Arrow keys or WASD: move
- Space: pause or resume
- Escape: end the current game / return to the menu
- Settings: G toggles the grid, S toggles sound, and C cycles snake colors

Settings are saved in `settings.json` from the Settings screen. The short sound
effect is synthesized at runtime, so no separate audio asset is required.
