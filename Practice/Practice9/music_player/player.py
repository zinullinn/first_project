"""Playlist and pygame.mixer controls for the keyboard music player."""
from pathlib import Path
import pygame

SUPPORTED = {".wav", ".mp3", ".ogg", ".mid", ".midi"}


class MusicPlayer:
    def __init__(self, music_dir=None):
        self.music_dir = Path(music_dir) if music_dir else Path(__file__).parent / "music"
        self.tracks = sorted(p for p in self.music_dir.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED)
        self.index = 0
        self.loaded = False
        self.error = None
        self.playing = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.loaded = True
        except pygame.error as exc:
            self.error = str(exc)

    @property
    def current_track(self):
        return self.tracks[self.index] if self.tracks else None

    def play(self):
        if not self.loaded or not self.current_track:
            return False
        try:
            pygame.mixer.music.load(str(self.current_track))
            pygame.mixer.music.play()
            self.playing = True
            return True
        except pygame.error as exc:
            self.error = str(exc)
            return False

    def stop(self):
        if self.loaded:
            pygame.mixer.music.stop()
        self.playing = False

    def next(self):
        if not self.tracks:
            return
        self.index = (self.index + 1) % len(self.tracks)
        self.play()

    def previous(self):
        if not self.tracks:
            return
        self.index = (self.index - 1) % len(self.tracks)
        self.play()

    def position_seconds(self):
        if not self.loaded or not self.playing:
            return 0
        return max(0, pygame.mixer.music.get_pos() // 1000)

    def close(self):
        self.stop()
