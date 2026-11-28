import random
import pygame
import math
from collections import deque
from settings import *

def get_reachable_cells(walls, snake_body, start_pos):
    walls_set = set(walls)
    start = start_pos
    if start in walls_set: start = (GRID_WIDTH // 2, GRID_HEIGHT // 2)
    reachable = set()
    queue = deque([start])
    reachable.add(start)
    while queue:
        cx, cy = queue.popleft()
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = cx + dx, cy + dy
            if nx < 0: nx = GRID_WIDTH - 1
            elif nx >= GRID_WIDTH: nx = 0
            if ny < 0: ny = GRID_HEIGHT - 1
            elif ny >= GRID_HEIGHT: ny = 0
            if (nx, ny) not in walls_set and (nx, ny) not in reachable:
                reachable.add((nx, ny))
                queue.append((nx, ny))
    return list(reachable - set(snake_body))

class Food:
    def __init__(self, walls, snake_body, start_pos, occupied=[]):
        self.position = self.generate_pos(walls, snake_body, start_pos, occupied)
        self.color = FOOD_COLOR

    def generate_pos(self, walls, snake_body, start_pos, occupied):
        available = get_reachable_cells(walls, snake_body, start_pos)
        available = [p for p in available if p not in occupied]
        if not available: return (random.randint(0, GRID_WIDTH-1), random.randint(0, GRID_HEIGHT-1))
        return random.choice(available)

    def update(self, walls, snake_body, magnet_timer):
        # Логика притяжения магнитом
        if magnet_timer > 0:
            head = snake_body[0]
            dist = math.hypot(head[0] - self.position[0], head[1] - self.position[1])
            if dist < 15 and dist > 0: # Радиус действия магнита
                # Двигаем еду на 1 клетку к голове
                dx = 1 if head[0] > self.position[0] else -1 if head[0] < self.position[0] else 0
                dy = 1 if head[1] > self.position[1] else -1 if head[1] < self.position[1] else 0
                
                new_pos = (self.position[0] + dx, self.position[1] + dy)
                if new_pos not in walls and new_pos not in snake_body:
                    self.position = new_pos

class SpecialItem:
    def __init__(self, walls, snake_body, start_pos, occupied=[]):
        self.position = self.generate_pos(walls, snake_body, start_pos, occupied)
        self.type = random.choice([
            "shield", "speed", "magnet", "life", "slow",
            "poison", "invert", "freeze", "dark", "accel"
        ])
        colors = {
            "shield": BUFF_COLOR, "speed": ACCENT_COLOR, "magnet": BUFF_COLOR,
            "life": FOOD_COLOR, "slow": BUFF_COLOR, "poison": DEBUFF_COLOR,
            "invert": DEBUFF_COLOR, "freeze": DEBUFF_COLOR, "dark": DEBUFF_COLOR,
            "accel": ACCENT_COLOR
        }
        self.color = colors.get(self.type, (255, 255, 255))

    def generate_pos(self, walls, snake_body, start_pos, occupied):
        available = get_reachable_cells(walls, snake_body, start_pos)
        available = [p for p in available if p not in occupied]
        if not available: return (random.randint(0, GRID_WIDTH-1), random.randint(0, GRID_HEIGHT-1))
        return random.choice(available)

    def draw(self, screen, x, y, size=20):
        # Отрисовка уникальных иконок
        if self.type == "shield":
            pygame.draw.polygon(screen, self.color, [(x, y-size//2), (x+size//2, y), (x, y+size//2), (x-size//2, y)])
        elif self.type == "speed":
            pygame.draw.polygon(screen, self.color, [(x, y-size//2), (x+size//2, y), (x-size//4, y), (x+size//4, y+size//2), (x-size//2, y), (x+size//4, y)])
        elif self.type == "magnet":
            pygame.draw.arc(screen, self.color, (x-size//2, y-size//2, size, size), 0, math.pi, 3)
            pygame.draw.rect(screen, self.color, (x-size//2, y, 4, size//2))
            pygame.draw.rect(screen, self.color, (x+size//2-4, y, 4, size//2))
        elif self.type == "slow":
            pygame.draw.circle(screen, self.color, (x, y), size//2, 2)
            pygame.draw.line(screen, self.color, (x, y), (x, y-size//3), 2)
            pygame.draw.line(screen, self.color, (x, y), (x+size//3, y), 2)
        elif self.type == "life":
            pygame.draw.circle(screen, self.color, (x-size//4, y-size//4), size//4)
            pygame.draw.circle(screen, self.color, (x+size//4, y-size//4), size//4)
            pygame.draw.polygon(screen, self.color, [(x-size//2, y-size//4), (x+size//2, y-size//4), (x, y+size//2)])
        elif self.type == "poison":
            pygame.draw.circle(screen, self.color, (x, y+size//4), size//3)
            pygame.draw.line(screen, self.color, (x, y-size//3), (x, y+size//4), 2)
            pygame.draw.circle(screen, (0,0,0), (x, y+size//4), 2) # Череп
        elif self.type == "invert":
            pygame.draw.line(screen, self.color, (x-size//2, y), (x+size//2, y), 2)
            pygame.draw.polygon(screen, self.color, [(x+size//2, y), (x+size//4, y-4), (x+size//4, y+4)])
            pygame.draw.polygon(screen, self.color, [(x-size//2, y), (x-size//4, y-4), (x-size//4, y+4)])
        elif self.type == "freeze":
            pygame.draw.line(screen, self.color, (x-size//2, y), (x+size//2, y), 2)
            pygame.draw.line(screen, self.color, (x, y-size//2), (x, y+size//2), 2)
            pygame.draw.line(screen, self.color, (x-size//3, y-size//3), (x+size//3, y+size//3), 2)
            pygame.draw.line(screen, self.color, (x-size//3, y+size//3), (x+size//3, y-size//3), 2)
        elif self.type == "dark":
            pygame.draw.ellipse(screen, self.color, (x-size//2, y-size//4, size, size//2))
            pygame.draw.circle(screen, (0,0,0), (x, y), size//6)
            pygame.draw.line(screen, self.color, (x-size//2, y+size//4), (x+size//2, y-size//4), 2)
        elif self.type == "accel":
            pygame.draw.polygon(screen, self.color, [(x-size//2, y), (x, y-size//2), (x, y+size//2)])
            pygame.draw.polygon(screen, self.color, [(x, y), (x+size//2, y-size//2), (x+size//2, y+size//2)])