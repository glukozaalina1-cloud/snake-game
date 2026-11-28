import random
import pygame
import math
from collections import deque
from settings import *

def get_reachable_cells(walls, snake_body, start_pos):
    walls_set = set(walls)
    start = start_pos

    if start in walls_set:
        start = (GRID_WIDTH // 2, GRID_HEIGHT // 2)

    reachable = set()
    queue = deque([start])
    reachable.add(start)

    while queue:
        cx, cy = queue.popleft()

        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx = cx + dx
            ny = cy + dy

            if nx < 0:
                nx = GRID_WIDTH - 1
            elif nx >= GRID_WIDTH:
                nx = 0

            if ny < 0:
                ny = GRID_HEIGHT - 1
            elif ny >= GRID_HEIGHT:
                ny = 0

            if (nx, ny) not in walls_set and (nx, ny) not in reachable:
                reachable.add((nx, ny))
                queue.append((nx, ny))

    return list(reachable - set(snake_body))

class Food:
    def __init__(self, walls, snake_body, start_pos, occupied=None):
        if occupied is None:
            occupied = []

        self.position = self.generate_pos(
            walls, snake_body, start_pos, occupied
        )
        self.color = FOOD_COLOR

    def generate_pos(self, walls, snake_body, start_pos, occupied):
        available = get_reachable_cells(walls, snake_body, start_pos)
        available = [p for p in available if p not in occupied]

        if not available:
            return None

        return random.choice(available)

    def update(self, walls, snake_body, magnet_timer):
        if magnet_timer > 0 and self.position is not None:
            head = snake_body[0]

            dx_distance = self.position[0] - head[0]
            dy_distance = self.position[1] - head[1]

            if abs(dx_distance) > GRID_WIDTH // 2:
                dx_distance = -dx_distance / abs(dx_distance) * (
                    GRID_WIDTH - abs(dx_distance)
                )

            if abs(dy_distance) > GRID_HEIGHT // 2:
                dy_distance = -dy_distance / abs(dy_distance) * (
                    GRID_HEIGHT - abs(dy_distance)
                )

            dist = math.hypot(dx_distance, dy_distance)

            if dist < 15 and dist > 0:
                dx = -1 if dx_distance > 0 else 1 if dx_distance < 0 else 0
                dy = -1 if dy_distance > 0 else 1 if dy_distance < 0 else 0

                new_x = (self.position[0] + dx) % GRID_WIDTH
                new_y = (self.position[1] + dy) % GRID_HEIGHT

                new_pos = (new_x, new_y)

                if new_pos not in walls and new_pos not in snake_body:
                    self.position = new_pos

class SpecialItem:
    def __init__(self, walls, snake_body, start_pos, occupied=None):
        if occupied is None:
            occupied = []

        self.position = self.generate_pos(
            walls, snake_body, start_pos, occupied
        )

        self.type = random.choice([
            "shield", "speed", "magnet", "life", "slow",
            "poison", "invert", "freeze", "dark", "accel"
        ])

        self.color = (180, 50, 255)

    def generate_pos(self, walls, snake_body, start_pos, occupied):
        available = get_reachable_cells(walls, snake_body, start_pos)
        available = [p for p in available if p not in occupied]

        if not available:
            return None

        return random.choice(available)

    def draw(self, screen, x, y, size=20):
        pygame.draw.circle(
            screen,
            self.color,
            (x, y),
            size // 2 - 2
        )
