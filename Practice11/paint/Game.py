"""Small mouse-driven paint program with freehand, shapes, eraser and colors."""
import sys

import pygame

pygame.init()

WIDTH, HEIGHT = 900, 650
TOOLBAR_HEIGHT = 82
CANVAS_COLOR = (255, 255, 255)
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 14)
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill(CANVAS_COLOR)

# Each button specifies the label and the action selected when clicked.
buttons = [
    ("Pen", "pen"), ("Rect", "rect"), ("Circle", "circle"),
    ("Square", "square"), ("Right tri", "right_triangle"),
    ("Equil tri", "equilateral_triangle"), ("Rhombus", "rhombus"),
    ("Eraser", "eraser"), ("Clear", "clear"),
]
palette = [(0, 0, 0), (220, 40, 40), (40, 90, 220), (30, 160, 70),
           (245, 190, 20), (170, 60, 190), (255, 255, 255)]
tool = "pen"
color = palette[0]
brush_size = 6
drawing = False
start_pos = None
preview_pos = None


def button_rect(index):
    """Get the screen rectangle for one tool button."""
    return pygame.Rect(10 + index * 94, 10, 86, 30)


def canvas_pos(pos):
    """Convert a screen coordinate into the canvas surface coordinate."""
    return pos[0], pos[1] - TOOLBAR_HEIGHT


def draw_line(surface, draw_color, start, end, width):
    """Draw a smooth thick line, with round endpoints."""
    pygame.draw.line(surface, draw_color, start, end, width)
    pygame.draw.circle(surface, draw_color, start, width // 2)
    pygame.draw.circle(surface, draw_color, end, width // 2)


def rect_between(start, end):
    """Build a rectangle from two corner positions."""
    return pygame.Rect(min(start[0], end[0]), min(start[1], end[1]),
                       abs(end[0] - start[0]), abs(end[1] - start[1]))


def shape_points(shape, start, end):
    """Calculate polygon corners for the selected drag-to-draw shape."""
    bounds = rect_between(start, end)
    if shape == "right_triangle":
        return [start, (end[0], start[1]), end]
    if shape == "rhombus":
        return [(bounds.centerx, bounds.top), (bounds.right, bounds.centery),
                (bounds.centerx, bounds.bottom), (bounds.left, bounds.centery)]
    if shape == "equilateral_triangle":
        # The horizontal drag distance sets the side length.
        side = max(1, abs(end[0] - start[0]))
        base_y = end[1] if end[1] >= start[1] else start[1]
        direction = -1 if end[1] >= start[1] else 1
        apex_y = base_y + direction * side * 0.866
        return [(start[0], base_y), (end[0], base_y),
                ((start[0] + end[0]) // 2, int(apex_y))]
    # Keep both square sides equal, based on the larger drag dimension.
    side = max(bounds.width, bounds.height)
    return [(bounds.left, bounds.top), (bounds.left + side, bounds.top),
            (bounds.left + side, bounds.top + side), (bounds.left, bounds.top + side)]


def draw_outline_shape(surface, shape, start, end, draw_color, width):
    """Draw the outline for a square, triangle, or rhombus."""
    pygame.draw.polygon(surface, draw_color, shape_points(shape, start, end), width)


running = True
while running:
    mouse = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if mouse[1] < TOOLBAR_HEIGHT:
                # Choose a tool, clear the canvas, or select a palette color.
                selected_button = next((i for i in range(len(buttons))
                                        if button_rect(i).collidepoint(mouse)), None)
                if selected_button is not None:
                    tool = buttons[selected_button][1]
                    if tool == "clear":
                        canvas.fill(CANVAS_COLOR)
                else:
                    for index, palette_color in enumerate(palette):
                        swatch = pygame.Rect(490 + index * 38, 50, 27, 22)
                        if swatch.collidepoint(mouse):
                            color = palette_color
                            break
            else:
                drawing = True
                start_pos = canvas_pos(mouse)
                preview_pos = start_pos
                if tool in ("pen", "eraser"):
                    active_color = CANVAS_COLOR if tool == "eraser" else color
                    pygame.draw.circle(canvas, active_color, start_pos,
                                       max(1, brush_size // 2))
        elif event.type == pygame.MOUSEMOTION and drawing:
            current = canvas_pos(mouse)
            if tool in ("pen", "eraser"):
                active_color = CANVAS_COLOR if tool == "eraser" else color
                draw_line(canvas, active_color, start_pos, current, brush_size)
                start_pos = current
            else:
                preview_pos = current
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
            end_pos = canvas_pos(mouse)
            if tool == "rect":
                shape = rect_between(start_pos, end_pos)
                pygame.draw.rect(canvas, color, shape, 3)
            elif tool == "circle":
                radius = int(((end_pos[0] - start_pos[0]) ** 2 +
                              (end_pos[1] - start_pos[1]) ** 2) ** 0.5)
                pygame.draw.circle(canvas, color, start_pos, radius, 3)
            elif tool in ("square", "right_triangle", "equilateral_triangle", "rhombus"):
                draw_outline_shape(canvas, tool, start_pos, end_pos, color, 3)
            drawing = False

    # Paint the toolbar and palette before blitting the persistent canvas.
    screen.fill((225, 229, 235))
    for index, (label, action) in enumerate(buttons):
        rect = button_rect(index)
        selected = action == tool
        pygame.draw.rect(screen, (90, 130, 210) if selected else (250, 250, 250),
                         rect, border_radius=5)
        text_color = (255, 255, 255) if selected else (30, 30, 30)
        screen.blit(font.render(label, True, text_color), (rect.x + 8, rect.y + 7))
    screen.blit(font.render("Color", True, (35, 35, 35)), (10, 50))
    for index, palette_color in enumerate(palette):
        swatch = pygame.Rect(490 + index * 38, 50, 27, 22)
        pygame.draw.rect(screen, palette_color, swatch)
        pygame.draw.rect(screen, (30, 30, 30), swatch, 1)
        if palette_color == color:
            pygame.draw.rect(screen, (30, 120, 220), swatch.inflate(4, 4), 2)

    screen.blit(canvas, (0, TOOLBAR_HEIGHT))
    # Show a temporary outline while any click-and-drag shape is being drawn.
    if drawing and tool in ("rect", "circle", "square", "right_triangle",
                            "equilateral_triangle", "rhombus") and preview_pos:
        preview_color = color
        if tool == "rect":
            pygame.draw.rect(screen, preview_color,
                             rect_between(start_pos, preview_pos).move(0, TOOLBAR_HEIGHT), 2)
        elif tool == "circle":
            radius = int(((preview_pos[0] - start_pos[0]) ** 2 +
                          (preview_pos[1] - start_pos[1]) ** 2) ** 0.5)
            pygame.draw.circle(screen, preview_color,
                               (start_pos[0], start_pos[1] + TOOLBAR_HEIGHT), radius, 2)
        else:
            # Preview the same polygon that will be drawn on the canvas.
            points = [(x, y + TOOLBAR_HEIGHT) for x, y in
                      shape_points(tool, start_pos, preview_pos)]
            pygame.draw.polygon(screen, preview_color, points, 2)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
