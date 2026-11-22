# Practice 09: Game Development with Pygame — Part 1

Three beginner-friendly Pygame programs covering drawing, time-based animation, keyboard events, audio playback, and display updates.

## Requirements

- Python 3.8 or later
- Pygame (`python -m pip install -r requirements.txt`)

## Projects

- [Mickey's Clock](mickeys_clock/README.md): live system time in minutes and seconds, with a minutes hand and a seconds hand.
- [Keyboard Music Player](music_player/README.md): playlist controls, track name, status, and playback position. Supply your own tracks under `music_player/music/`.
- [Moving Ball](moving_ball/README.md): 50 px red ball, 20 px per arrow-key press, bounded by the window.

## Start an app

Run one of these commands from this directory:

```sh
python mickeys_clock/main.py
python music_player/main.py
python moving_ball/main.py
```

Each app exits with Q or Esc where indicated, or by closing its window. The clock reads local system time. Audio format support depends on SDL_mixer and the host system. No sample audio is bundled.
