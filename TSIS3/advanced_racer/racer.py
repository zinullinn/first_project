"""Race simulation: existing weighted coins plus hazards, traffic and power-ups."""
import random
import pygame

WIDTH, HEIGHT = 400, 600
ROAD_LEFT, ROAD_RIGHT = 40, 360
FINISH_DISTANCE = 2500
COLORS = {"red": (220, 55, 60), "blue": (50, 135, 235), "green": (55, 185, 105), "yellow": (240, 190, 45)}
DIFFICULTY = {"easy": (0.78, 1.25), "normal": (1.0, 1.0), "hard": (1.25, 0.78)}


def draw_car(surface, rect, color, enemy=False):
    pygame.draw.rect(surface, (18, 24, 32), rect.inflate(4, 3), border_radius=7)
    pygame.draw.rect(surface, color, rect, border_radius=7)
    pygame.draw.rect(surface, (175, 224, 240), (rect.x + 5, rect.y + 9, rect.width - 10, 12), border_radius=4)
    pygame.draw.rect(surface, (255, 235, 160) if enemy else (245, 65, 65), (rect.x + 4, rect.bottom - 8, 7, 4))
    pygame.draw.rect(surface, (255, 235, 160) if enemy else (245, 65, 65), (rect.right - 11, rect.bottom - 8, 7, 4))


class Race:
    def __init__(self, settings, background, coin_sound, crash_sound):
        self.settings = settings
        self.background = background
        self.coin_sound = coin_sound
        self.crash_sound = crash_sound
        self.player = pygame.Rect(WIDTH // 2 - 17, HEIGHT - 95, 34, 58)
        self.traffic, self.hazards, self.coins, self.powerups = [], [], [], []
        self.elapsed = 0.0
        self.distance = 0.0
        self.coins_total = 0
        self.coin_value = 0
        self.pass_score = 0
        self.power = None
        self.power_until = 0.0
        self.power_bonus = 0
        self.event = None
        self.event_until = 0.0
        self.spawn_clock = {"traffic": 0, "hazard": 0, "coin": 0, "power": 0, "event": 0}
        self.finished = False
        self.crashed = False
        self.shield_used = False

    @property
    def progress(self):
        return min(1.0, self.distance / FINISH_DISTANCE)

    @property
    def score(self):
        return int(self.distance) + self.coin_value * 10 + self.pass_score + self.power_bonus

    def _spawn_x(self, width=32):
        return random.randint(ROAD_LEFT + 8, ROAD_RIGHT - width - 8)

    def _safe_spawn(self, rect):
        return rect.top < self.player.top - 95 and not any(rect.colliderect(item["rect"].inflate(0, 38)) for item in self.traffic + self.hazards)

    def _spawn(self, kind):
        if kind == "traffic":
            rect = pygame.Rect(self._spawn_x(), -65, 34, 58)
            if self._safe_spawn(rect): self.traffic.append({"rect": rect, "color": random.choice(((235, 125, 45), (145, 90, 200), (60, 190, 185)))})
        elif kind == "hazard":
            hazard_type = random.choice(("oil", "barrier", "bump"))
            w = 56 if hazard_type == "barrier" else 42
            rect = pygame.Rect(self._spawn_x(w), -36, w, 24 if hazard_type == "oil" else 28)
            if self._safe_spawn(rect): self.hazards.append({"rect": rect, "type": hazard_type})
        elif kind == "coin":
            value = random.choice((1, 1, 2, 3))
            rect = pygame.Rect(self._spawn_x(22), -24, 22, 22)
            self.coins.append({"rect": rect, "value": value})
        elif kind == "power":
            rect = pygame.Rect(self._spawn_x(30), -35, 30, 30)
            if self._safe_spawn(rect): self.powerups.append({"rect": rect, "type": random.choice(("NITRO", "SHIELD", "REPAIR")), "age": 0})

    def _hit(self):
        if self.power == "SHIELD":
            self.power = None
            self.shield_used = True
            return
        self.crashed = True
        if self.settings["sound"]:
            self.crash_sound.play()

    def update(self, dt, keys):
        self.elapsed += dt
        if self.power == "NITRO" and self.elapsed >= self.power_until:
            self.power = None
        if self.event and self.elapsed >= self.event_until:
            self.event = None
        difficulty, density = DIFFICULTY[self.settings["difficulty"]]
        level = self.progress
        # Preserve Practice 11's traffic acceleration at each five-coin milestone,
        # while also scaling the course as the finish gets closer.
        base = (5 + level * 1.5 + self.coin_value // 5) * difficulty
        speed = base * (1.75 if self.power == "NITRO" else 1)
        self.distance += speed * 4.5 * dt
        self.player.x += (int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])) * int(280 * dt)
        self.player.clamp_ip(pygame.Rect(ROAD_LEFT + 5, 0, ROAD_RIGHT - ROAD_LEFT - self.player.width - 10, HEIGHT))
        intervals = {"traffic": max(.52, 1.65 - level * .8) / density, "hazard": max(.7, 2.2 - level) / density, "coin": 1.25, "power": 8.0, "event": 10.0}
        for kind, interval in intervals.items():
            self.spawn_clock[kind] += dt
            if self.spawn_clock[kind] >= interval:
                self.spawn_clock[kind] = 0
                if kind == "event" and self.event is None:
                    self.event = random.choice(("NITRO STRIP", "MOVING BARRIER", "SPEED BUMP"))
                    self.event_until = self.elapsed + 3.4
                    if self.event == "NITRO STRIP":
                        rect = pygame.Rect(self._spawn_x(68), -45, 68, 38)
                        self.hazards.append({"rect": rect, "type": "nitro"})
                    elif self.event == "MOVING BARRIER":
                        rect = pygame.Rect(self._spawn_x(62), -36, 62, 28)
                        self.hazards.append({"rect": rect, "type": "barrier"})
                    else:
                        rect = pygame.Rect(self._spawn_x(52), -34, 52, 24)
                        self.hazards.append({"rect": rect, "type": "bump"})
                else:
                    self._spawn(kind)
        for group in (self.traffic, self.hazards, self.coins, self.powerups):
            for item in group:
                rect = item["rect"]
                rect.y += int(speed * (0.55 if item in self.hazards and item["type"] == "bump" else 65) * dt)
                if item in self.hazards and item["type"] == "barrier": rect.x += int(45 * dt * (1 if int(self.elapsed * 2) % 2 else -1))
                # Keep objects inside the road horizontally, but never clamp y:
                # vertical clamping traps them at the bottom edge forever.
                rect.left = max(ROAD_LEFT + 2, min(rect.left, ROAD_RIGHT - rect.width - 2))
            group[:] = [item for item in group if item["rect"].top < HEIGHT + 10]
        for item in self.traffic[:]:
            if item["rect"].colliderect(self.player):
                self._hit()
                self.traffic.remove(item)
                if self.crashed: return
            elif item["rect"].top > self.player.bottom and not item.get("passed"):
                item["passed"] = True
                self.pass_score += 5
        for item in self.hazards[:]:
            if item["rect"].colliderect(self.player):
                if item["type"] == "nitro":
                    self.power = "NITRO"
                    self.power_until = self.elapsed + 4
                    self.power_bonus += 20
                    self.hazards.remove(item)
                    continue
                self._hit()
                self.hazards.remove(item)
                if self.crashed: return
        for item in self.coins[:]:
            if item["rect"].colliderect(self.player):
                self.coin_value += item["value"]
                self.coins_total += 1
                if self.settings["sound"]: self.coin_sound.play()
                self.coins.remove(item)
        for item in self.powerups[:]:
            if item["rect"].colliderect(self.player):
                self.power = item["type"]
                self.powerups.remove(item)
                if self.power == "NITRO": self.power_until = self.elapsed + 4
                elif self.power == "REPAIR":
                    self.power_bonus += 30
                    if self.hazards: self.hazards.pop(0)
                    self.power = None
                else: self.power_until = float("inf")
        if self.distance >= FINISH_DISTANCE: self.finished = True

    def draw(self, screen, font, small):
        screen.blit(self.background, (0, 0))
        for item in self.traffic: draw_car(screen, item["rect"], item["color"], True)
        for item in self.hazards:
            r, kind = item["rect"], item["type"]
            if kind == "oil":
                pygame.draw.ellipse(screen, (28, 31, 39), r)
                pygame.draw.ellipse(screen, (65, 73, 90), r.inflate(-12, -8), 2)
            elif kind == "barrier":
                pygame.draw.rect(screen, (240, 180, 52), r, border_radius=3)
                for x in range(r.left + 3, r.right, 13): pygame.draw.line(screen, (90, 52, 34), (x, r.bottom), (x + 12, r.top), 4)
            else:
                if kind == "nitro":
                    pygame.draw.rect(screen, (30, 170, 235), r, border_radius=6)
                    for x in range(r.left + 7, r.right, 15): pygame.draw.polygon(screen, (195, 245, 255), ((x, r.top + 6), (x + 8, r.centery), (x, r.bottom - 6)))
                else:
                    pygame.draw.rect(screen, (143, 150, 156), r, border_radius=7)
                    pygame.draw.line(screen, (220, 226, 228), r.topleft, r.bottomright, 2)
        for item in self.coins:
            r, value = item["rect"], item["value"]
            pygame.draw.circle(screen, (255, 205, 35), r.center, 8 + value)
            pygame.draw.circle(screen, (255, 245, 160), r.center, 5 + value, 2)
            screen.blit(small.render(str(value), True, (105, 70, 0)), small.render(str(value), True, (105, 70, 0)).get_rect(center=r.center))
        for item in self.powerups:
            r, kind = item["rect"], item["type"]
            color = {"NITRO": (40, 190, 245), "SHIELD": (175, 100, 245), "REPAIR": (65, 220, 140)}[kind]
            pygame.draw.circle(screen, color, r.center, 14)
            screen.blit(small.render(kind[0], True, (255, 255, 255)), small.render(kind[0], True, (255, 255, 255)).get_rect(center=r.center))
        draw_car(screen, self.player, COLORS[self.settings["car_color"]])
        pygame.draw.rect(screen, (9, 20, 32), (0, 0, WIDTH, 74))
        screen.blit(font.render(f"Score {self.score}   Coins {self.coin_value}", True, (245, 248, 250)), (12, 8))
        left = max(0, int(FINISH_DISTANCE - self.distance))
        screen.blit(small.render(f"Distance {int(self.distance)} m   Finish {left} m", True, (190, 214, 226)), (12, 39))
        pygame.draw.rect(screen, (49, 67, 78), (270, 43, 116, 10), border_radius=5)
        pygame.draw.rect(screen, (52, 209, 178), (270, 43, int(116 * self.progress), 10), border_radius=5)
        if self.power:
            remain = max(0, int(self.power_until - self.elapsed)) if self.power != "SHIELD" else "READY"
            screen.blit(small.render(f"{self.power}: {remain}s", True, (255, 232, 120)), (12, 78))
        if self.event:
            label = small.render(self.event, True, (255, 255, 255))
            pygame.draw.rect(screen, (20, 110, 132), (WIDTH // 2 - label.get_width() // 2 - 9, 103, label.get_width() + 18, 24), border_radius=7)
            screen.blit(label, label.get_rect(center=(WIDTH // 2, 115)))
