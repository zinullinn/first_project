# Mickey's Clock

A live minutes-and-seconds clock with a Mickey-inspired dial. The right (dark) hand tracks minutes and the left (red) hand tracks seconds. The digital readout and hands use the computer's local system time, including timezone and daylight-saving settings.

## Run

From the repository root, install dependencies with `python -m pip install -r requirements.txt`, then run `python mickeys_clock/main.py`. Close the window or press Esc to quit.

The included `images/` directory is reserved for optional artwork; the dial and hands are drawn with Pygame so the clock works without external image files.
