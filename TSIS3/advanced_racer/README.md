# Advanced Racer — Neon Highway

An arcade extension of the Practice 10–11 Pygame racer. Run it with `python main.py` (requires Pygame 2.6 or later).

## Controls

- Left / Right arrows: steer
- Enter: confirm driver name and start
- Escape: back to menu

## Features

Weighted coins and coin-driven traffic speed-ups are retained. The game adds lane hazards, moving barriers, random traffic, Nitro/Shield/Repair pickups, scaling difficulty, a 2,500 m finish, menus, and a local top-ten leaderboard. Settings and scores are saved next to the game in `settings.json` and `leaderboard.json`.

Existing art and crash/background audio are used from the project folder. Coins have a generated chime; hazards and pickups are drawn in Pygame, so no extra downloads are needed.
