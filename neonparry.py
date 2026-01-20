import pygame
import sys
import math
import random

WIDTH, HEIGHT = 800, 600
FPS = 60
BALL_RADIUS = 18
BULLET_SPEED = 18

BLACK = (15, 15, 20)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 120, 255)
YELLOW = (255, 255, 50)
ORANGE = (255, 150, 0)
DARK_GREY = (40, 40, 45)

COLORS = [RED, GREEN, BLUE, YELLOW, ORANGE]

LEVELS_DATA = [
    {"path": [(950, 100), (450, 100), (100, 200), (100, 450), (400, 550), (700, 450), (400, 300)], "speed": 0.8},
    {"path": [(850, 50), (50, 50), (50, 550), (750, 550), (750, 150), (150, 150), (150, 450), (410, 310)], "speed": 1.1},
    {"path": [(400, -50), (400, 100), (700, 100), (700, 500), (100, 500), (100, 100), (350, 300)], "speed": 1.4}
]

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font_ui = pygame.font.SysFont("Arial", 22, bold=True)
font_msg = pygame.font.SysFont("Impact", 60)

particles = []

def create_explosion(x, y, color):
    for _ in range(20):
        particles.append({"pos": [x, y], "vel": [random.uniform(-6, 6), random.uniform(-6, 6)], "color": color, "life": 255})

def draw_ball(surface, color, pos, radius):
    x, y = int(pos[0]), int(pos[1])
    pygame.draw.circle(surface, color, (x, y), radius)
    pygame.draw.circle(surface, WHITE, (x, y), radius, 1)

class Player:
    def __init__(self):
        self.x, self.y = 400, 300
        self.angle = 0
        self.color = random.choice(COLORS)

    def update(self):
        mx, my = pygame.mouse.get_pos()
        self.angle = math.atan2(my - self.y, mx - self.x)

    def draw(self, surface):
        pygame.draw.circle(surface, (50, 50, 60), (self.x, self.y), 32)
        draw_ball(surface, self.color, (self.x, self.y), 18)
        vx, vy = self.x + math.cos(self.angle)*42, self.y + math.sin(self.angle)*42
        pygame.draw.circle(surface, WHITE, (int(vx), int(vy)), 6)

class Bullet:
    def __init__(self, x, y, angle, color):
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(angle)*BULLET_SPEED, math.sin(angle)*BULLET_SPEED
        self.color = color

    def update(self):
        self.x += self.vx; self.y += self.vy
        return not (0 < self.x < WIDTH and 0 < self.y < HEIGHT)

def get_pos_on_path(distance, p):
    curr = 0
    for i in range(len(p)-1):
        d = math.hypot(p[i+1][0]-p[i][0], p[i+1][1]-p[i][1])
        if curr + d > distance:
            r = (distance - curr) / d
            return (p[i][0] + (p[i+1][0]-p[i][0])*r, p[i][1] + (p[i+1][1]-p[i][1])*r)
        curr += d
    return p[-1]

def check_and_explode(idx, ball_list):
    if not ball_list or idx < 0 or idx >= len(ball_list): return 0
    color = ball_list[idx]["color"]
    match = {idx}
    for d in [-1, 1]:
        i = idx + d
        while 0 <= i < len(ball_list) and ball_list[i]["color"] == color:
            match.add(i); i += d
    
    num_exploded = len(match)
    if num_exploded >= 3:
        for i in sorted(list(match), reverse=True):
            create_explosion(ball_list[i]["pos"][0], ball_list[i]["pos"][1], ball_list[i]["color"])
            ball_list.pop(i)
        return num_exploded 
    return 0

level_idx = 0
score = 0
bullets = []
player = Player()

def load_level(idx):
    global chain, head_dist, back_offset, game_over, win, path, speed, total_len
    data = LEVELS_DATA[idx % len(LEVELS_DATA)]
    path, speed = data["path"], data["speed"]
    total_len = sum(math.hypot(path[i+1][0]-path[i][0], path[i+1][1]-path[i][1]) for i in range(len(path)-1))
    chain = [{"color": random.choice(COLORS), "pos": [0,0]} for _ in range(15 + idx*5)]
    head_dist, back_offset, game_over, win = 0, 0, False, False
    bullets.clear()

load_level(level_idx)

while True:
    screen.fill(BLACK)
    for event in pygame.event.get():
        if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            if game_over: level_idx = 0; load_level(level_idx); score = 0
            elif win: level_idx += 1; load_level(level_idx)
            else:
                bullets.append(Bullet(player.x, player.y, player.angle, player.color))
                player.color = random.choice(COLORS)

    if not game_over and not win:
        player.update()
        if back_offset > 0:
            head_dist -= 3.0; back_offset -= 3.0
            for i in range(len(chain)-1):
                exploded = check_and_explode(i, chain)
                if exploded > 0:
                    score += exploded * 10 
                    break 
        else:
            head_dist += speed
        
        if head_dist >= total_len: game_over = True
        if not chain: win = True

        for i, ball in enumerate(chain):
            d = head_dist - (i * (BALL_RADIUS * 2))
            ball["pos"] = get_pos_on_path(d, path)

        for b in bullets[:]:
            if b.update(): bullets.remove(b); continue
            for i, ball in enumerate(chain):
                if math.hypot(b.x - ball["pos"][0], b.y - ball["pos"][1]) < BALL_RADIUS + 10:
                    chain.insert(i, {"color": b.color, "pos": [b.x, b.y]})
                    bullets.remove(b)
                    exploded = check_and_explode(i, chain)
                    if exploded > 0:
                        score += exploded * 10 
                        back_offset = 120 
                    break

        for p in particles[:]:
            p["pos"][0] += p["vel"][0]; p["pos"][1] += p["vel"][1]
            p["life"] -= 10
            if p["life"] <= 0: particles.remove(p)

    pygame.draw.lines(screen, DARK_GREY, False, path, 6)
    pygame.draw.circle(screen, RED, path[-1], 38, 5) 
    
    for i, ball in enumerate(chain):
        if head_dist - (i * BALL_RADIUS * 2) > 0:
            draw_ball(screen, ball["color"], ball["pos"], BALL_RADIUS)
            
    for b in bullets:
        pygame.draw.circle(screen, b.color, (int(b.x), int(b.y)), 15)
        pygame.draw.circle(screen, WHITE, (int(b.x), int(b.y)), 15, 2)
        
    for p in particles:
        pygame.draw.circle(screen, p["color"], (int(p["pos"][0]), int(p["pos"][1])), 3)
        
    player.draw(screen)
    
    screen.blit(font_ui.render(f"SCORE: {score}", True, WHITE), (20, 20))
    screen.blit(font_ui.render(f"NIVEAU: {level_idx+1}", True, WHITE), (20, 50))
    # Compteur de boules restantes
    count_txt = font_ui.render(f"BOULES RESTANTES: {len(chain)}", True, YELLOW)
    screen.blit(count_txt, (WIDTH - count_txt.get_width() - 20, 20))

    if game_over:
        txt = font_msg.render("GAME OVER", True, RED)
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 50))
    if win:
        txt = font_msg.render(f"NIVEAU {level_idx+1} RÉUSSI !", True, GREEN)
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 50))
        screen.blit(font_ui.render("Cliquez pour le niveau suivant", True, WHITE), (WIDTH//2 - 140, HEIGHT//2 + 40))

    pygame.display.flip()
    clock.tick(FPS)