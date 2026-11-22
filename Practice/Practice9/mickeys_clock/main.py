"""Run Mickey's Clock. Press Esc or close the window to quit."""
import pygame
from clock import MickeyClock


def main():
    pygame.init()
    screen = pygame.display.set_mode((640, 640))
    pygame.display.set_caption("Mickey's Clock — Minutes & Seconds")
    clock = pygame.time.Clock()
    face = MickeyClock(screen.get_size())
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
        screen.fill((245, 239, 224))
        face.draw(screen)
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()
