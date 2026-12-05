"""Racer: arcade road course, progression, settings and local leaderboard."""
import math
import random
import sys
from pathlib import Path

import pygame

from persistence import add_score, load_scores, load_settings, save_settings
from racer import FINISH_DISTANCE, HEIGHT, WIDTH, Race
from ui import CYAN, MUTED, WHITE, button, panel, text

ROOT = Path(__file__).resolve().parent
FPS = 60


def tone(frequency, duration=0.09, volume=0.16):
    """Create a tiny coin chime in memory so no additional sound file is needed."""
    rate = 22050
    samples = [int(32767 * volume * math.sin(2 * math.pi * frequency * i / rate) * (1 - i / (rate * duration))) for i in range(int(rate * duration))]
    return pygame.mixer.Sound(buffer=bytes(bytearray(max(0, min(255, (sample >> 8) + 128)) for sample in samples)))


def main():
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Racer — Neon Highway")
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont("Verdana", 35, bold=True)
    font = pygame.font.SysFont("Verdana", 19, bold=True)
    small = pygame.font.SysFont("Verdana", 13)
    settings = load_settings()
    background = pygame.image.load(str(ROOT / "AnimatedStreet.png")).convert()
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
    if pygame.mixer.get_init():
        try:
            pygame.mixer.music.load(str(ROOT / "background.wav"))
            pygame.mixer.music.set_volume(0.3 if settings["sound"] else 0.0)
            pygame.mixer.music.play(-1)
        except pygame.error:
            pass
    crash_sound = pygame.mixer.Sound(str(ROOT / "crash.wav")) if pygame.mixer.get_init() else None
    coin_sound = tone(880) if pygame.mixer.get_init() else None
    if crash_sound is None:  # Race expects playable sound objects even on systems without audio.
        class SilentSound:
            def play(self): pass
        crash_sound = coin_sound = SilentSound()
    state = "menu"
    name = ""
    race = None
    result_saved = False
    scores = load_scores()
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        mouse = pygame.mouse.get_pos()
        clicked = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicked = True
            elif state == "name" and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    name = name.strip() or "Driver"
                    race = Race(settings, background, coin_sound, crash_sound)
                    result_saved = False
                    state = "race"
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.unicode.isprintable() and len(name) < 16:
                    name += event.unicode
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if state in ("settings", "leaderboard", "name", "gameover"):
                    state = "menu"
                elif state == "menu":
                    running = False

        screen.fill((9, 17, 29))
        if state == "race":
            race.update(dt, pygame.key.get_pressed())
            race.draw(screen, font, small)
            if race.crashed or race.finished:
                if not result_saved:
                    scores = add_score({"name": name[:16], "score": race.score, "distance": int(race.distance), "coins": race.coin_value})
                    result_saved = True
                state = "gameover"

        elif state == "menu":
            screen.blit(background, (0, 0))
            panel(screen)
            text(screen, "NEON", 83, title_font, CYAN)
            text(screen, "HIGHWAY RACER", 127, font)
            text(screen, "Dodge traffic. Find your line. Reach the finish.", 171, small, MUTED)
            labels = [("PLAY", "name"), ("LEADERBOARD", "leaderboard"), ("SETTINGS", "settings"), ("QUIT", "quit")]
            for i, (label, target) in enumerate(labels):
                rect = button(screen, label, (85, 225 + i * 63, 230, 48), font, mouse)
                if clicked and rect.collidepoint(mouse):
                    if target == "quit": running = False
                    else: state = target
            text(screen, "ARROWS  MOVE    •    ESC  BACK", 512, small, MUTED)

        elif state == "name":
            panel(screen)
            text(screen, "READY, DRIVER?", 133, title_font, CYAN)
            text(screen, "Enter a name for the leaderboard", 198, small, MUTED)
            pygame.draw.rect(screen, (24, 43, 59), (52, 248, 296, 52), border_radius=9)
            pygame.draw.rect(screen, CYAN, (52, 248, 296, 52), 2, border_radius=9)
            text(screen, (name or "Your name") + ("▏" if int(pygame.time.get_ticks() / 450) % 2 == 0 else ""), 263, font, WHITE if name else MUTED)
            go = button(screen, "START RACE", (85, 341, 230, 50), font, mouse)
            back = button(screen, "BACK", (85, 405, 230, 44), small, mouse)
            if clicked and go.collidepoint(mouse):
                name = name.strip() or "Driver"
                race, result_saved, state = Race(settings, background, coin_sound, crash_sound), False, "race"
            elif clicked and back.collidepoint(mouse): state = "menu"
            text(screen, "Press ENTER to start", 474, small, MUTED)

        elif state == "settings":
            text(screen, "SETTINGS", 82, title_font, CYAN)
            text(screen, "Changes save automatically", 131, small, MUTED)
            sound_label = "SOUND  ON" if settings["sound"] else "SOUND  OFF"
            sound_rect = button(screen, sound_label, (60, 190, 280, 48), font, mouse, settings["sound"])
            color_rect = button(screen, f"CAR COLOR  {settings['car_color'].upper()}", (60, 258, 280, 48), font, mouse)
            diff_rect = button(screen, f"DIFFICULTY  {settings['difficulty'].upper()}", (60, 326, 280, 48), font, mouse)
            back = button(screen, "BACK", (60, 414, 280, 46), font, mouse)
            text(screen, "Color: red  →  blue  →  green  →  yellow", 493, small, MUTED)
            if clicked:
                if sound_rect.collidepoint(mouse): settings["sound"] = not settings["sound"]
                elif color_rect.collidepoint(mouse):
                    palette = ("red", "blue", "green", "yellow")
                    settings["car_color"] = palette[(palette.index(settings["car_color"]) + 1) % len(palette)]
                elif diff_rect.collidepoint(mouse):
                    levels = ("easy", "normal", "hard")
                    settings["difficulty"] = levels[(levels.index(settings["difficulty"]) + 1) % len(levels)]
                elif back.collidepoint(mouse): state = "menu"
                if pygame.mixer.get_init():
                    pygame.mixer.music.set_volume(0.3 if settings["sound"] else 0.0)
                save_settings(settings)

        elif state == "leaderboard":
            text(screen, "TOP 10 DRIVERS", 52, title_font, CYAN)
            text(screen, "RANK       DRIVER                 SCORE        DISTANCE", 116, small, MUTED)
            scores = load_scores()
            if not scores: text(screen, "No races recorded yet", 188, font, MUTED)
            for rank, row in enumerate(scores[:10], 1):
                y = 149 + (rank - 1) * 32
                pygame.draw.rect(screen, (20, 36, 51), (24, y, 352, 28), border_radius=5)
                screen.blit(small.render(f"{rank:>2}       {str(row.get('name', 'Driver'))[:16]:<16}      {int(row.get('score', 0)):>6}       {int(row.get('distance', 0)):>4} m", True, WHITE), (35, y + 7))
            back = button(screen, "BACK", (70, 520, 260, 46), font, mouse)
            if clicked and back.collidepoint(mouse): state = "menu"

        elif state == "gameover":
            panel(screen)
            title = "FINISH!" if race.finished else "CRASH!"
            text(screen, title, 90, title_font, CYAN if race.finished else (255, 105, 105))
            text(screen, f"Driver  {name}", 164, small, MUTED)
            text(screen, f"Score  {race.score}", 207, font)
            text(screen, f"Distance  {int(race.distance)} m / {FINISH_DISTANCE} m", 247, font)
            text(screen, f"Coins collected  {race.coins_total}  (value {race.coin_value})", 287, small, WHITE)
            retry = button(screen, "RETRY", (80, 362, 240, 48), font, mouse)
            menu = button(screen, "MAIN MENU", (80, 426, 240, 48), font, mouse)
            if clicked and retry.collidepoint(mouse): state = "name"
            elif clicked and menu.collidepoint(mouse): state = "menu"

        pygame.display.flip()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
