from settings import *

class Snake:
    def __init__(self, start_x, start_y):
        self.body = [
            (start_x, start_y),
            (start_x - 1, start_y),
            (start_x - 2, start_y)
        ]
        self.direction = (1, 0)
        self.grow_flag = False
        self.phase_wall_timer = 0
        self.swap_cooldown = 0.0
        self.max_swap_cooldown = 5.0

    def move(self):
        head = self.body[0]
        new_head = (
            head[0] + self.direction[0],
            head[1] + self.direction[1]
        )

        new_x, new_y = new_head

        if new_x < 0:
            new_x = GRID_WIDTH - 1
        elif new_x >= GRID_WIDTH:
            new_x = 0

        if new_y < 0:
            new_y = GRID_HEIGHT - 1
        elif new_y >= GRID_HEIGHT:
            new_y = 0

        new_head = (new_x, new_y)

        self.body.insert(0, new_head)

        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False

    def change_direction(self, new_dir):
        if (new_dir[0] * -1, new_dir[1] * -1) == self.direction:
            return

        self.direction = new_dir

    def try_swap_head_tail(self, walls, food, special_item):
        if self.swap_cooldown > 0 or len(self.body) < 3:
            return False

        temp_body = list(reversed(self.body))
        temp_head = temp_body[0]
        temp_neck = temp_body[1]

        temp_dir = (
            temp_head[0] - temp_neck[0],
            temp_head[1] - temp_neck[1]
        )

        next_x = temp_head[0] + temp_dir[0]
        next_y = temp_head[1] + temp_dir[1]

        if next_x < 0:
            next_x = GRID_WIDTH - 1
        elif next_x >= GRID_WIDTH:
            next_x = 0

        if next_y < 0:
            next_y = GRID_HEIGHT - 1
        elif next_y >= GRID_HEIGHT:
            next_y = 0

        next_pos = (next_x, next_y)

        if next_pos in walls or next_pos in self.body[:-1]:
            return False

        self.body.reverse()
        self.direction = temp_dir
        self.swap_cooldown = self.max_swap_cooldown

        return True

    def check_collision(self, walls):
        head = self.body[0]

        if head in walls:
            if self.phase_wall_timer > 0:
                return False
            return True

        if head in self.body[1:]:
            return True

        return False
