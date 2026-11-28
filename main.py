import math
import random
import sys

import pygame

T = 40
COLS, ROWS = 15, 13
W, H = COLS * T, ROWS * T

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Frogger")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
big = pygame.font.SysFont(None, 64)

ROAD_ROWS = range(7, 12)
RIVER_ROWS = range(1, 6)
SLOTS = [1, 4, 7, 10, 13]
CAR_COLORS = [(210, 55, 55), (240, 180, 40), (70, 140, 230), (230, 120, 200), (240, 240, 240)]
WATER = (25, 70, 150)


class Lane:
    def __init__(self, row, speed, kind, width, gap):
        self.row, self.speed, self.kind = row, speed, kind
        self.w = width * T
        spacing = (width + gap) * T
        n = math.ceil(W / spacing) + 1
        self.length = n * spacing
        self.xs = [i * spacing + random.randint(0, T) for i in range(n)]
        self.colors = [random.choice(CAR_COLORS) for _ in range(n)]

    def update(self):
        for i, x in enumerate(self.xs):
            x += self.speed
            if x > W:
                x -= self.length
            elif x + self.w < 0:
                x += self.length
            self.xs[i] = x

    def rect(self, x):
        return pygame.Rect(int(x), self.row * T + 4, int(self.w), T - 8)

    def rects(self):
        return [self.rect(x) for x in self.xs]

    def draw(self):
        d = 1 if self.speed > 0 else -1
        for x, col in zip(self.xs, self.colors):
            r = self.rect(x)
            if self.kind == "car":
                draw_car(r, col, d)
            elif self.kind == "truck":
                draw_truck(r, col, d)
            elif self.kind == "log":
                draw_log(r)
            else:
                draw_turtles(r, d)


def draw_wheels(r, xs):
    for x in xs:
        pygame.draw.circle(screen, (15, 15, 15), (x, r.top + 1), 5)
        pygame.draw.circle(screen, (15, 15, 15), (x, r.bottom - 1), 5)


def draw_car(r, col, d):
    draw_wheels(r, [r.x + 13, r.right - 13])
    pygame.draw.rect(screen, col, r, border_radius=9)
    win_x = r.right - 22 if d > 0 else r.left + 8
    pygame.draw.rect(screen, (170, 215, 245), (win_x, r.y + 5, 14, r.h - 10), border_radius=3)
    roof_x = r.x + 18 if d > 0 else r.right - 34
    pygame.draw.rect(screen, tuple(max(0, c - 40) for c in col), (roof_x, r.y + 5, 16, r.h - 10), border_radius=3)
    lx = r.right - 4 if d > 0 else r.left
    pygame.draw.rect(screen, (255, 245, 150), (lx, r.y + 4, 4, 6))
    pygame.draw.rect(screen, (255, 245, 150), (lx, r.bottom - 10, 4, 6))


def draw_truck(r, col, d):
    cab_w = 30
    trailer = pygame.Rect(r.x, r.y, r.w - cab_w, r.h) if d > 0 else pygame.Rect(r.x + cab_w, r.y, r.w - cab_w, r.h)
    cab = pygame.Rect(r.right - cab_w, r.y, cab_w, r.h) if d > 0 else pygame.Rect(r.x, r.y, cab_w, r.h)
    draw_wheels(r, [trailer.x + 12, trailer.right - 12, cab.centerx])
    pygame.draw.rect(screen, (225, 225, 230), trailer, border_radius=4)
    pygame.draw.rect(screen, (150, 150, 160), trailer, 2, border_radius=4)
    pygame.draw.rect(screen, col, cab, border_radius=7)
    wx = cab.right - 12 if d > 0 else cab.left + 4
    pygame.draw.rect(screen, (170, 215, 245), (wx, cab.y + 5, 8, cab.h - 10), border_radius=2)


def draw_log(r):
    pygame.draw.rect(screen, (120, 80, 35), r, border_radius=14)
    for x in range(r.x + 18, r.right - 10, 24):
        pygame.draw.line(screen, (85, 55, 22), (x, r.y + 6), (x + 6, r.bottom - 7), 2)
    for cx in (r.x + 10, r.right - 10):
        pygame.draw.circle(screen, (175, 130, 70), (cx, r.centery), 9)
        pygame.draw.circle(screen, (120, 80, 35), (cx, r.centery), 5, 2)


def draw_turtles(r, d):
    n = int(r.w // T)
    for k in range(n):
        cx, cy = r.x + k * T + T // 2, r.centery
        hx = cx + 15 * d
        pygame.draw.circle(screen, (90, 170, 90), (hx, cy), 5)
        pygame.draw.circle(screen, (30, 110, 60), (cx, cy), 15)
        pygame.draw.circle(screen, (60, 160, 85), (cx, cy), 9)
        pygame.draw.circle(screen, (30, 110, 60), (cx, cy), 9, 2)


def draw_frog(cx, cy):
    leg = (50, 170, 60)
    for dx, dy in [(-12, -11), (12, -11), (-12, 11), (12, 11)]:
        pygame.draw.ellipse(screen, leg, (cx + dx - 6, cy + dy - 4, 12, 8))
    pygame.draw.ellipse(screen, (90, 220, 90), (cx - 12, cy - 14, 24, 28))
    pygame.draw.ellipse(screen, (170, 240, 140), (cx - 7, cy - 4, 14, 14))
    for dx in (-7, 7):
        pygame.draw.circle(screen, (255, 255, 255), (cx + dx, cy - 11), 5)
        pygame.draw.circle(screen, (0, 0, 0), (cx + dx, cy - 12), 2)


def make_lanes(level):
    lanes = []
    k = 1 + 0.15 * (level - 1)
    for i, r in enumerate(ROAD_ROWS):
        d = 1 if i % 2 == 0 else -1
        truck = random.random() < 0.35
        lanes.append(Lane(r, d * random.uniform(1.2, 2.6) * k,
                          "truck" if truck else "car",
                          2.5 if truck else 1.5, random.uniform(4, 7)))
    for i, r in enumerate(RIVER_ROWS):
        d = 1 if i % 2 == 0 else -1
        if i % 2 == 0:
            lanes.append(Lane(r, d * random.uniform(0.8, 1.6) * k, "log",
                              random.choice([3, 4]), random.uniform(2.5, 3.5)))
        else:
            lanes.append(Lane(r, d * random.uniform(0.8, 1.6) * k, "turtle",
                              random.choice([2, 3]), random.uniform(2.5, 3.5)))
    return lanes


class Game:
    def __init__(self):
        self.level, self.score, self.lives = 1, 0, 3
        self.filled = set()
        self.lanes = make_lanes(self.level)
        self.over = False
        self.reset_frog()

    def reset_frog(self):
        self.fx, self.fr = (COLS // 2) * T, ROWS - 1

    def die(self):
        self.lives -= 1
        if self.lives <= 0:
            self.over = True
        self.reset_frog()

    def move(self, dx, dy):
        self.fx += dx * T
        self.fr = max(0, min(ROWS - 1, self.fr + dy))
        if dy < 0 and self.fr < ROWS - 1:
            self.score += 10

    def update(self):
        for lane in self.lanes:
            lane.update()
        frog = pygame.Rect(int(self.fx) + 8, self.fr * T + 8, T - 16, T - 16)
        if self.fr in ROAD_ROWS:
            for lane in self.lanes:
                if lane.row == self.fr and any(frog.colliderect(r) for r in lane.rects()):
                    return self.die()
        elif self.fr in RIVER_ROWS:
            for lane in self.lanes:
                if lane.row == self.fr:
                    if any(frog.colliderect(r) for r in lane.rects()):
                        self.fx += lane.speed
                        break
                    return self.die()
        elif self.fr == 0:
            col = round(self.fx / T)
            if col in SLOTS and col not in self.filled:
                self.filled.add(col)
                self.score += 100
                if len(self.filled) == len(SLOTS):
                    self.level += 1
                    self.score += 500
                    self.filled.clear()
                    self.lanes = make_lanes(self.level)
                self.reset_frog()
            else:
                return self.die()
        if self.fx < 0 or self.fx > W - T:
            self.die()

    def draw(self):
        screen.fill((20, 20, 30))
        pygame.draw.rect(screen, WATER, (0, T, W, 5 * T))
        for r in RIVER_ROWS:
            for x in range(10, W, 90):
                pygame.draw.line(screen, (60, 110, 190), (x + r * 13 % 40, r * T + 6), (x + 14 + r * 13 % 40, r * T + 6), 2)
        pygame.draw.rect(screen, (55, 55, 60), (0, 7 * T, W, 5 * T))
        for r in range(8, 12):
            for x in range(0, W, 50):
                pygame.draw.rect(screen, (200, 200, 120), (x + 8, r * T - 1, 26, 3))
        pygame.draw.rect(screen, (60, 150, 70), (0, 6 * T, W, T))
        pygame.draw.rect(screen, (60, 150, 70), (0, 12 * T, W, T))
        pygame.draw.rect(screen, (30, 100, 45), (0, 0, W, T))
        for c in SLOTS:
            pygame.draw.rect(screen, WATER, (c * T - 4, 4, T + 8, T - 4), border_radius=10)
            cx, cy = c * T + T // 2, T // 2 + 2
            pygame.draw.circle(screen, (80, 190, 80), (cx, cy), 16)
            pygame.draw.polygon(screen, WATER, [(cx, cy), (cx + 18, cy - 8), (cx + 18, cy + 2)])
            if c in self.filled:
                draw_frog(cx, cy)
        for lane in self.lanes:
            lane.draw()
        draw_frog(int(self.fx) + T // 2, self.fr * T + T // 2)
        hud = font.render(f"Score {self.score}   Lives {self.lives}   Level {self.level}", True, (255, 255, 255))
        screen.blit(hud, (8, H - 26))
        if self.over:
            txt = big.render("GAME OVER", True, (255, 80, 80))
            sub = font.render("Press R to restart", True, (255, 255, 255))
            screen.blit(txt, txt.get_rect(center=(W // 2, H // 2 - 20)))
            screen.blit(sub, sub.get_rect(center=(W // 2, H // 2 + 30)))


game = Game()
while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if e.type == pygame.KEYDOWN:
            if game.over:
                if e.key == pygame.K_r:
                    game = Game()
                continue
            if e.key in (pygame.K_UP, pygame.K_w):
                game.move(0, -1)
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                game.move(0, 1)
            elif e.key in (pygame.K_LEFT, pygame.K_a):
                game.move(-1, 0)
            elif e.key in (pygame.K_RIGHT, pygame.K_d):
                game.move(1, 0)
    if not game.over:
        game.update()
    game.draw()
    pygame.display.flip()
    clock.tick(60)
