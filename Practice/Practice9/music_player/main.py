"""Keyboard-driven playlist player. P play, S stop, N next, B previous, Q quit."""
from pathlib import Path
import pygame
from player import MusicPlayer

WIDTH, HEIGHT = 720, 420


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Keyboard Music Player")
    title_font = pygame.font.Font(None, 48)
    body_font = pygame.font.Font(None, 30)
    small_font = pygame.font.Font(None, 24)
    player = MusicPlayer()
    tick = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_p:
                    player.play()
                elif event.key == pygame.K_s:
                    player.stop()
                elif event.key == pygame.K_n:
                    player.next()
                elif event.key == pygame.K_b:
                    player.previous()
        screen.fill((23, 28, 40))
        screen.blit(title_font.render("Music Player", True, (245, 245, 250)), (40, 35))
        track = player.current_track
        name = track.name if track else "No tracks found"
        screen.blit(body_font.render(f"Track: {name}", True, (110, 220, 190)), (40, 130))
        state = "Playing" if player.playing else "Stopped"
        screen.blit(body_font.render(f"Status: {state}", True, (230, 230, 235)), (40, 180))
        elapsed = player.position_seconds()
        screen.blit(body_font.render(f"Position: {elapsed // 60:02}:{elapsed % 60:02}", True, (230, 230, 235)), (40, 220))
        total = len(player.tracks)
        screen.blit(body_font.render(f"Playlist: {player.index + 1 if total else 0} / {total}", True, (230, 230, 235)), (40, 260))
        screen.blit(small_font.render("P Play    S Stop    N Next    B Previous    Q Quit", True, (180, 190, 205)), (40, 340))
        if not total:
            screen.blit(small_font.render("Add WAV, MP3, OGG, or MIDI tracks to music_player/music/", True, (255, 195, 120)), (40, 300))
        elif player.error:
            screen.blit(small_font.render("Audio error: " + player.error[:75], True, (255, 140, 140)), (40, 300))
        pygame.display.flip()
        tick.tick(30)
    player.close()
    pygame.quit()


if __name__ == "__main__":
    main()
