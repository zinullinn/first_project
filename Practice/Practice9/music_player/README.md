# Keyboard Music Player

A small playlist UI with keyboard controls and playback position. Supported formats are WAV, MP3, OGG, and MIDI; actual formats available depend on the system's SDL_mixer build.

## Run

Install from the repository root with `python -m pip install -r requirements.txt`, then run `python music_player/main.py`. Add audio files to this folder or its `music/` subfolder.

| Key | Action |
| --- | --- |
| P | Play current track |
| S | Stop |
| N | Next track |
| B | Previous track |
| Q or Esc | Quit |

No copyrighted sample tracks are bundled. The app shows an empty playlist hint when no tracks are present and reports mixer or playback errors in the window.
