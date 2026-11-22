"""A small Paint-style drawing application built with Pygame."""

from __future__ import annotations

from datetime import datetime
from collections import deque
from pathlib import Path

import pygame

from tools import flood_fill


WIDTH, HEIGHT = 1100, 760
TOOLBAR_HEIGHT = 112
CANVAS_RECT = pygame.Rect(18, TOOLBAR_HEIGHT + 16, WIDTH - 36, HEIGHT - TOOLBAR_HEIGHT - 34)
BG = (235, 239, 245)
INK = (32, 38, 48)
COLORS = [(28, 32, 40), (235, 65, 75), (255, 147, 51), (250, 211, 65),
          (67, 176, 112), (55, 155, 220), (117, 96, 220), (232, 92, 177), (255, 255, 255)]
TOOLS = ["Pencil", "Line", "Eraser", "Rect", "Circle", "Square", "Right tri", "Triangle", "Rhombus", "Fill", "Text", "Picker"]
SIZES = [2, 5, 10]


def draw_shape(surface: pygame.Surface, name: str, start: tuple[int, int], end: tuple[int, int], color, width: int) -> None:
    x1, y1 = start
    x2, y2 = end
    left, top = min(x1, x2), min(y1, y2)
    w, h = abs(x2 - x1), abs(y2 - y1)
    rect = pygame.Rect(left, top, w, h)
    if name == "Line":
        pygame.draw.line(surface, color, start, end, width)
    elif name == "Rect":
        pygame.draw.rect(surface, color, rect, width)
    elif name == "Circle":
        pygame.draw.ellipse(surface, color, rect, width)
    elif name == "Square":
        side = max(w, h)
        sq = pygame.Rect(left, top, side, side)
        pygame.draw.rect(surface, color, sq, width)
    elif name == "Right tri":
        pygame.draw.polygon(surface, color, [(x1, y1), (x1, y2), (x2, y2)], width)
    elif name == "Triangle":
        pygame.draw.polygon(surface, color, [(x1 + w // 2, top), (left, top + h), (left + w, top + h)], width)
    elif name == "Rhombus":
        pygame.draw.polygon(surface, color, [(left + w // 2, top), (left + w, top + h // 2),
                                               (left + w // 2, top + h), (left, top + h // 2)], width)


def main() -> None:
    pygame.init()
    pygame.font.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Canvas вЂ” Pygame Paint")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("segoeui", 15)
    canvas = pygame.Surface(CANVAS_RECT.size)
    canvas.fill((255, 255, 255))
    tool, color, brush = "Pencil", COLORS[0], SIZES[1]
    drawing = False
    anchor = previous = None
    text_position = None
    text_value = ""
    message = "Ready"
    saved_at = Path(__file__).parent / "saves"

    def canvas_point(pos):
        return pos[0] - CANVAS_RECT.x, pos[1] - CANVAS_RECT.y

    def label(text, pos, target=screen, tint=INK):
        target.blit(font.render(text, True, tint), pos)

    running = True
    while running:
        mouse = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if text_position is not None:
                    if event.key == pygame.K_ESCAPE:
                        text_position, text_value = None, ""
                    elif event.key == pygame.K_RETURN:
                        if text_value:
                            text_surface = pygame.font.SysFont("segoeui", 24).render(text_value, True, color)
                            canvas.blit(text_surface, text_position)
                        text_position, text_value = None, ""
                    elif event.key == pygame.K_BACKSPACE:
                        text_value = text_value[:-1]
                    elif event.unicode and event.unicode.isprintable():
                        text_value += event.unicode
                elif event.mod & pygame.KMOD_CTRL and event.key == pygame.K_s:
                    saved_at.mkdir(exist_ok=True)
                    filename = saved_at / f"canvas_{datetime.now():%Y%m%d_%H%M%S}.png"
                    pygame.image.save(canvas, filename)
                    message = f"Saved {filename.name}"
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    brush = SIZES[event.key - pygame.K_1]
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.pos[1] < TOOLBAR_HEIGHT:
                    x, y = event.pos
                    for i, name in enumerate(TOOLS):
                        r = pygame.Rect(14 + i * 88, 12, 82, 30)
                        if r.collidepoint(x, y):
                            tool = name
                    for i, swatch in enumerate(COLORS):
                        if pygame.Rect(16 + i * 32, 66, 24, 24).collidepoint(x, y):
                            color = swatch
                    for i, size in enumerate(SIZES):
                        if pygame.Rect(355 + i * 48, 64, 42, 28).collidepoint(x, y):
                            brush = size
                    if pygame.Rect(WIDTH - 116, 65, 98, 28).collidepoint(x, y):
                        canvas.fill((255, 255, 255))
                        message = "Canvas cleared"
                elif CANVAS_RECT.collidepoint(event.pos):
                    p = canvas_point(event.pos)
                    if tool == "Picker":
                        color = canvas.get_at(p)[:3]
                    elif tool == "Fill":
                        flood_fill(canvas, p, color)
                        message = "Area filled"
                    elif tool == "Text":
                        text_position, text_value = p, ""
                    elif tool in ("Pencil", "Eraser"):
                        drawing, previous = True, p
                        stroke_color = (255, 255, 255) if tool == "Eraser" else color
                        pygame.draw.circle(canvas, stroke_color, p, max(1, brush // 2))
                    else:
                        drawing, anchor = True, p
            elif event.type == pygame.MOUSEMOTION and drawing and CANVAS_RECT.collidepoint(event.pos):
                p = canvas_point(event.pos)
                if tool in ("Pencil", "Eraser"):
                    stroke_color = (255, 255, 255) if tool == "Eraser" else color
                    pygame.draw.line(canvas, stroke_color, previous, p, brush)
                    pygame.draw.circle(canvas, stroke_color, p, max(1, brush // 2))
                    previous = p
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
                p = (max(0, min(CANVAS_RECT.width - 1, event.pos[0] - CANVAS_RECT.x)),
                     max(0, min(CANVAS_RECT.height - 1, event.pos[1] - CANVAS_RECT.y)))
                if tool not in ("Pencil", "Eraser") and anchor:
                    draw_shape(canvas, tool, anchor, p, color, brush)
                drawing, anchor = False, None

        screen.fill(BG)
        pygame.draw.rect(screen, (255, 255, 255), (0, 0, WIDTH, TOOLBAR_HEIGHT))
        for i, name in enumerate(TOOLS):
            r = pygame.Rect(14 + i * 88, 12, 82, 30)
            pygame.draw.rect(screen, (213, 226, 246) if name == tool else (243, 245, 249), r, border_radius=6)
            label(name, (r.x + 7, r.y + 7))
        label("Color", (16, 47))
        for i, swatch in enumerate(COLORS):
            r = pygame.Rect(16 + i * 32, 66, 24, 24)
            pygame.draw.rect(screen, swatch, r, border_radius=4)
            if swatch == color:
                pygame.draw.rect(screen, (20, 115, 220), r, 2, border_radius=4)
        label("Brush", (322, 69))
        for i, size in enumerate(SIZES):
            r = pygame.Rect(355 + i * 48, 64, 42, 28)
            pygame.draw.rect(screen, (213, 226, 246) if size == brush else (243, 245, 249), r, border_radius=5)
            label(str(size), (r.x + 15, r.y + 6))
        label("1 / 2 / 3", (506, 70))
        save_hint = "Ctrl+S  Save"
        label(save_hint, (WIDTH - 215, 70), tint=(63, 91, 132))
        clear_rect = pygame.Rect(WIDTH - 116, 65, 98, 28)
        pygame.draw.rect(screen, (251, 231, 231), clear_rect, border_radius=5)
        label("Clear canvas", (clear_rect.x + 8, clear_rect.y + 6))
        screen.blit(canvas, CANVAS_RECT.topleft)
        pygame.draw.rect(screen, (205, 211, 220), CANVAS_RECT, 1)
        if drawing and anchor and tool not in ("Pencil", "Eraser") and CANVAS_RECT.collidepoint(mouse):
            preview = canvas.copy()
            draw_shape(preview, tool, anchor, canvas_point(mouse), color, brush)
            screen.blit(preview, CANVAS_RECT.topleft)
        if text_position is not None:
            preview_text = pygame.font.SysFont("segoeui", 24).render(text_value + "|", True, color)
            screen.blit(preview_text, (CANVAS_RECT.x + text_position[0], CANVAS_RECT.y + text_position[1]))
        label(f"{tool}  вЂў  {brush}px  вЂў  {message}", (18, HEIGHT - 22), tint=(79, 90, 107))
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()

