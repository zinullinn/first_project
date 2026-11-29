"""Simple lane racing game with traffic, increasing difficulty and coins."""
import random
import sys
from pathlib import Path

import pygame

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 400, 600
FPS = 60
ROAD_SPEED = 5
COINS_PER_SPEEDUP = 5
COIN_EVENT = pygame.USEREVENT + 1
ASSETS = Path(__file__).resolve().parent

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 20)
large_font = pygame.font.SysFont("Verdana", 48)
background = pygame.image.load(str(ASSETS / "AnimatedStreet.png")).convert()
crash_sound = pygame.mixer.Sound(str(ASSETS / "crash.wav"))


def random_road_x(sprite_width):
    """Choose a horizontal position that keeps a sprite inside the road."""
    return random.randint(40, WIDTH - 40 - sprite_width)


class Car(pygame.sprite.Sprite):
    """A traffic car which awards one point when it passes the player."""
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load(str(ASSETS / "Enemy.png")).convert_alpha()
        self.rect = self.image.get_rect()
        self.reset()

    def reset(self):
        self.rect.midtop = (random_road_x(self.rect.width) + self.rect.width // 2, -self.rect.height)

    def update(self):
        global score
        # Traffic gets faster each time the player reaches a coin milestone.
        self.rect.y += ROAD_SPEED + (coin_count // COINS_PER_SPEEDUP)
        if self.rect.top > HEIGHT:
            score += 1
            self.reset()


class Player(pygame.sprite.Sprite):
    """Player-controlled car, moved with the left and right arrow keys."""
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load(str(ASSETS / "Player.png")).convert_alpha()
        self.rect = self.image.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

    def update(self):
        keys = pygame.key.get_pressed()
        self.rect.x += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 5
        self.rect.clamp_ip(screen.get_rect())


class Coin(pygame.sprite.Sprite):
    """Collectible coin that appears at random intervals on the road."""
    def __init__(self):
        super().__init__()
        # Larger, brighter coins are worth more points.
        self.value = random.choice((1, 1, 2, 3))
        self.radius = 8 + self.value * 2
        diameter = self.radius * 2 + 2
        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        center = (diameter // 2, diameter // 2)
        pygame.draw.circle(self.image, (255, 205, 30), center, self.radius)
        pygame.draw.circle(self.image, (255, 245, 150), center, max(4, self.radius - 4), 2)
        # Put the coin's value on the coin itself.
        value_font = pygame.font.SysFont("Verdana", 11, bold=True)
        value_image = value_font.render(str(self.value), True, (110, 70, 0))
        self.image.blit(value_image, value_image.get_rect(center=center))
        self.rect = self.image.get_rect()
        self.rect.midtop = (random.randint(50, WIDTH - 50), -diameter)

    def update(self):
        self.rect.y += ROAD_SPEED
        if self.rect.top > HEIGHT:
            self.kill()


player = Player()
cars = pygame.sprite.Group(Car())
coins = pygame.sprite.Group()
all_sprites = pygame.sprite.Group(player, *cars)
score = 0
coin_count = 0
pygame.time.set_timer(COIN_EVENT, 1400)
pygame.time.set_timer(pygame.USEREVENT + 2, 1000)
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == COIN_EVENT:
            coin = Coin()
            coins.add(coin)
            all_sprites.add(coin)
        elif event.type == pygame.USEREVENT + 2:
            ROAD_SPEED = min(ROAD_SPEED + 0.25, 12)

    # Update the road, vehicles and coins, then draw the current frame.
    screen.blit(background, (0, 0))
    all_sprites.update()
    for sprite in all_sprites:
        screen.blit(sprite.image, sprite.rect)

    # Remove collected coins and keep a separate coin total for the HUD.
    collected = pygame.sprite.spritecollide(player, coins, True)
    # Add each coin's value, so heavier coins earn more and trigger speedups sooner.
    coin_count += sum(coin.value for coin in collected)
    screen.blit(font.render(f"Score: {score}", True, (0, 0, 0)), (10, 10))
    coin_label = font.render(f"Coins: {coin_count}", True, (0, 0, 0))
    screen.blit(coin_label, (WIDTH - coin_label.get_width() - 10, 10))

    if pygame.sprite.spritecollideany(player, cars):
        crash_sound.play()
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 190))
        screen.blit(overlay, (0, 0))
        label = large_font.render("Game Over", True, (180, 0, 0))
        screen.blit(label, label.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        pygame.display.flip()
        pygame.time.wait(1800)
        running = False

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
