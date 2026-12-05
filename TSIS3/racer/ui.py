"""Small Pygame UI helpers; no external UI library required."""
import pygame

WHITE = (245, 247, 250)
MUTED = (180, 194, 210)
PANEL = (13, 25, 39)
CYAN = (53, 211, 228)


def text(surface, value, y, font, color=WHITE, center=True):
    image = font.render(str(value), True, color)
    rect = image.get_rect(midtop=(surface.get_width() // 2, y)) if center else image.get_rect(topleft=(18, y))
    surface.blit(image, rect)
    return rect


def button(surface, label, rect, font, mouse, selected=False):
    box = pygame.Rect(rect)
    hovered = box.collidepoint(mouse)
    fill = (35, 69, 86) if hovered or selected else (25, 42, 59)
    pygame.draw.rect(surface, fill, box, border_radius=10)
    pygame.draw.rect(surface, CYAN if hovered or selected else (73, 102, 122), box, 2, border_radius=10)
    image = font.render(label, True, WHITE)
    surface.blit(image, image.get_rect(center=box.center))
    return box


def panel(surface):
    shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    shade.fill((5, 12, 22, 210))
    surface.blit(shade, (0, 0))
