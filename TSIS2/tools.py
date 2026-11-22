"""Pixel-based canvas operations for the Paint application."""

from collections import deque

import pygame


def flood_fill(surface: pygame.Surface, start: tuple[int, int], replacement) -> int:
    """Replace the exact-color connected region at *start*; return pixels changed.

    The operation reads and writes the Pygame surface directly. A scanline queue
    keeps memory use bounded compared with storing every neighboring pixel.
    """
    width, height = surface.get_size()
    x, y = start
    if not (0 <= x < width and 0 <= y < height):
        return 0
    target = surface.get_at((x, y))
    replacement = pygame.Color(*replacement)
    if target == replacement:
        return 0

    queue = deque([(x, y)])
    changed = 0
    while queue:
        seed_x, seed_y = queue.pop()
        if surface.get_at((seed_x, seed_y)) != target:
            continue
        left = seed_x
        while left > 0 and surface.get_at((left - 1, seed_y)) == target:
            left -= 1
        right = seed_x
        while right + 1 < width and surface.get_at((right + 1, seed_y)) == target:
            right += 1

        for px in range(left, right + 1):
            surface.set_at((px, seed_y), replacement)
            changed += 1
        for adjacent_y in (seed_y - 1, seed_y + 1):
            if not 0 <= adjacent_y < height:
                continue
            px = left
            while px <= right:
                if surface.get_at((px, adjacent_y)) == target:
                    queue.append((px, adjacent_y))
                    while px <= right and surface.get_at((px, adjacent_y)) == target:
                        px += 1
                px += 1
    return changed

