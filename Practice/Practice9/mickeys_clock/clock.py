"""Clock drawing and timekeeping helpers for Mickey's Clock."""
from datetime import datetime
import math
import pygame


class MickeyClock:
    """Draw a digital minutes/seconds readout and animated Mickey-style hands."""

    def __init__(self, size=(640, 640)):
        self.size = size
        self.center = (size[0] // 2, size[1] // 2)
        self.radius = min(size) // 2 - 42
        self.face = pygame.Surface(size, pygame.SRCALPHA)
        self._draw_face()
        self.font = pygame.font.Font(None, 72)
        self.small_font = pygame.font.Font(None, 28)

    def _draw_face(self):
        cx, cy = self.center
        # Warm dial and the familiar two-ear silhouette.
        pygame.draw.circle(self.face, (255, 246, 214), self.center, self.radius)
        pygame.draw.circle(self.face, (42, 35, 30), self.center, self.radius, 9)
        ear_r = self.radius // 3
        pygame.draw.circle(self.face, (28, 25, 25), (cx - self.radius // 2, cy - self.radius // 2), ear_r)
        pygame.draw.circle(self.face, (28, 25, 25), (cx + self.radius // 2, cy - self.radius // 2), ear_r)
        pygame.draw.circle(self.face, (255, 246, 214), self.center, self.radius - 16)
        for minute in range(60):
            angle = math.radians(minute * 6 - 90)
            outer = self.radius - 25
            inner = outer - (18 if minute % 5 == 0 else 8)
            color = (48, 40, 34) if minute % 5 == 0 else (175, 133, 74)
            pygame.draw.line(self.face, color,
                (cx + math.cos(angle) * inner, cy + math.sin(angle) * inner),
                (cx + math.cos(angle) * outer, cy + math.sin(angle) * outer),
                4 if minute % 5 == 0 else 2)

    @staticmethod
    def _hand(surface, center, angle_degrees, length, width, color):
        # Angle 0 points upward; pygame's positive y-axis points downward.
        angle = math.radians(angle_degrees - 90)
        end = (center[0] + math.cos(angle) * length, center[1] + math.sin(angle) * length)
        pygame.draw.line(surface, color, center, end, width)
        pygame.draw.circle(surface, color, (round(end[0]), round(end[1])), max(width * 2, 7))
        # Small white glove cuff, giving the hand a playful Mickey-like look.
        pygame.draw.circle(surface, (255, 255, 255), (round(end[0]), round(end[1])), max(width, 5), 2)

    def draw(self, surface, now=None):
        now = now or datetime.now().astimezone()
        surface.blit(self.face, (0, 0))
        cx, cy = self.center
        seconds = now.second + now.microsecond / 1_000_000
        minutes = now.minute + seconds / 60
        # The right hand tracks minutes; the left hand tracks seconds.
        self._hand(surface, self.center, minutes * 6, self.radius * .60, 9, (35, 32, 30))
        self._hand(surface, self.center, seconds * 6, self.radius * .82, 5, (203, 35, 42))
        pygame.draw.circle(surface, (35, 32, 30), self.center, 14)
        pygame.draw.circle(surface, (255, 255, 255), self.center, 5)
        label = self.font.render(now.strftime("%M:%S"), True, (35, 32, 30))
        box = label.get_rect(center=(cx, cy + self.radius * .48))
        pygame.draw.rect(surface, (255, 255, 255), box.inflate(24, 14), border_radius=8)
        pygame.draw.rect(surface, (35, 32, 30), box.inflate(24, 14), 2, border_radius=8)
        surface.blit(label, box)
        hint = self.small_font.render("MINUTES  •  SECONDS", True, (80, 65, 48))
        surface.blit(hint, hint.get_rect(center=(cx, cy + self.radius * .70)))
