import pygame
import sys
import random
import math
import json
import os
import logging

from settings import *
from snake import Snake
from buffs import Food, SpecialItem
from levels import LEVELS


# Запись ошибок и важных событий в game.log
logging.basicConfig(
    filename="game.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8"
)
logger = logging.getLogger(__name__)

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SNAKE")
clock = pygame.time.Clock()

# Шрифты
font_small = pygame.font.SysFont("Consolas", 16, bold=True)
font_main = pygame.font.SysFont("Consolas", 24, bold=True)
font_big = pygame.font.SysFont("Consolas", 48, bold=True)
font_huge = pygame.font.SysFont("Consolas", 72, bold=True)

SAVE_FILE = "save.json"


# Описания эффектов
EFFECT_INFO = {
    "shield": ("ЩИТ", "Защита от смерти. 7 сек.", BUFF_COLOR),
    "speed": ("МОЛНИЯ", "Скорость +40%. 5 сек.", ACCENT_COLOR),
    "magnet": ("МАГНИТ", "Притягивает яблоки. 8 сек.", BUFF_COLOR),
    "life": ("ЖИЗНЬ", "Доп. жизнь. 1 раз.", FOOD_COLOR),
    "slow": ("ЗАМЕДЛЕНИЕ", "Скорость -35%. 6 сек.", BUFF_COLOR),
    "poison": ("ЯД", "Уменьшает длину. 6 сек.", DEBUFF_COLOR),
    "invert": ("ИНВЕРСИЯ", "Управление наоборот. 5 сек.", DEBUFF_COLOR),
    "freeze": ("ЗАМОРОЗКА", "Блокировка поворота. 2 сек.", DEBUFF_COLOR),
    "dark": ("ТЕМНОТА", "Видно только рядом. 7 сек.", DEBUFF_COLOR),
    "accel": ("УСКОРЕНИЕ", "Скорость +50%. 5 сек.", DEBUFF_COLOR),
}


def load_save():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict):
                raise ValueError("Файл сохранения должен содержать объект JSON")

            if "record" not in data:
                data["record"] = 0

            logger.info("Сохранение успешно загружено")
            return data

        except (OSError, json.JSONDecodeError, ValueError):
            logger.exception(
                "Не удалось загрузить save.json. Используются настройки по умолчанию."
            )

    return {"record": 0}


def save_game(data):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)

        logger.info("Игра сохранена")
    except (OSError, TypeError, ValueError):
        logger.exception("Не удалось сохранить игру")


# --- ЭФФЕКТЫ ---

def draw_glow_rect(surface, rect, color, glow_radius=10):
    if glow_radius > 0:
        glow_surf = pygame.Surface(
            (rect.width + glow_radius * 2,
             rect.height + glow_radius * 2),
            pygame.SRCALPHA
        )

        for i in range(glow_radius, 0, -2):
            alpha = max(0, 100 - (i * 10))

            pygame.draw.rect(
                glow_surf,
                (*color, alpha),
                (
                    glow_radius - i,
                    glow_radius - i,
                    rect.width + i * 2,
                    rect.height + i * 2
                ),
                border_radius=6
            )

        surface.blit(
            glow_surf,
            (rect.x - glow_radius, rect.y - glow_radius)
        )


def draw_glow_circle(surface, center, radius, color, glow_radius=10):
    glow_surf = pygame.Surface(
        (radius * 2 + glow_radius * 2,
         radius * 2 + glow_radius * 2),
        pygame.SRCALPHA
    )

    for i in range(glow_radius, 0, -2):
        alpha = max(0, 100 - (i * 10))

        pygame.draw.circle(
            glow_surf,
            (*color, alpha),
            (radius + glow_radius, radius + glow_radius),
            radius + i
        )

    surface.blit(
        glow_surf,
        (
            center[0] - radius - glow_radius,
            center[1] - radius - glow_radius
        )
    )


def draw_button(screen, text, rect, color=BUFF_COLOR, hover=False):
    if hover:
        draw_glow_rect(screen, rect, color, 12)

    pygame.draw.rect(screen, UI_BG, rect)
    pygame.draw.rect(screen, color, rect, 2, border_radius=6)

    txt = font_main.render(text, True, color)

    screen.blit(
        txt,
        (
            rect.centerx - txt.get_width() // 2,
            rect.centery - txt.get_height() // 2
        )
    )


# --- МЕНЮ ---

def draw_menu():
    save_data = load_save()
    time_var = 0

    particles = [
        {
            "x": random.randint(0, WIDTH),
            "y": random.randint(0, HEIGHT),
            "speed": random.uniform(0.5, 1.5),
            "size": random.randint(1, 3),
            "color": random.choice([BUFF_COLOR, ACCENT_COLOR])
        }
        for _ in range(30)
    ]

    while True:
        time_var += 0.05
        mouse_pos = pygame.mouse.get_pos()

        screen.fill(BG_COLOR)

        offset = int((time_var * 20) % 40)

        for x in range(-40, WIDTH, 40):
            pygame.draw.line(
                screen,
                (15, 20, 40),
                (x + offset, 0),
                (x + offset, HEIGHT)
            )

        for y in range(-40, HEIGHT, 40):
            pygame.draw.line(
                screen,
                (15, 20, 40),
                (0, y + offset),
                (WIDTH, y + offset)
            )

        for p in particles:
            p["y"] -= p["speed"]

            if p["y"] < 0:
                p["y"] = HEIGHT

            pygame.draw.rect(
                screen,
                p["color"],
                (p["x"], p["y"], p["size"], p["size"])
            )

        title = font_huge.render("SNAKE", True, SNAKE_COLOR)
        title_rect = title.get_rect(center=(WIDTH // 2, 60))

        draw_glow_rect(screen, title_rect, SNAKE_COLOR, 20)
        screen.blit(title, title_rect)

        start_btn = pygame.Rect(
            WIDTH // 2 - 200, 130, 400, 60
        )

        hover_start = start_btn.collidepoint(mouse_pos)

        draw_glow_rect(
            screen,
            start_btn,
            SNAKE_COLOR,
            15 if hover_start else 5
        )

        pygame.draw.rect(screen, UI_BG, start_btn)
        pygame.draw.rect(
            screen,
            SNAKE_COLOR,
            start_btn,
            3,
            border_radius=8
        )

        st_text = font_big.render(
            "НАЧАТЬ ИГРУ",
            True,
            SNAKE_COLOR
        )

        screen.blit(
            st_text,
            (
                start_btn.centerx - st_text.get_width() // 2,
                start_btn.centery - st_text.get_height() // 2
            )
        )

        rec_text = font_main.render(
            f"ЛУЧШИЙ РЕКОРД: {save_data.get('record', 0)}",
            True,
            ACCENT_COLOR
        )

        screen.blit(
            rec_text,
            (WIDTH // 2 - rec_text.get_width() // 2, 210)
        )

        lvl_title = font_main.render(
            "ВЫБОР УРОВНЯ",
            True,
            BUFF_COLOR
        )

        screen.blit(
            lvl_title,
            (WIDTH // 2 - lvl_title.get_width() // 2, 260)
        )

        card_w, card_h = 80, 80
        spacing_x, spacing_y = 20, 20

        total_w = 5 * card_w + 4 * spacing_x
        start_x = (WIDTH - total_w) // 2
        start_y = 310

        for i in range(10):
            level = i + 1
            row = i // 5
            col = i % 5

            x = start_x + col * (card_w + spacing_x)
            y = start_y + row * (card_h + spacing_y)

            rect = pygame.Rect(x, y, card_w, card_h)
            hover = rect.collidepoint(mouse_pos)

            border_color = SNAKE_COLOR if hover else BUFF_COLOR

            draw_glow_rect(
                screen,
                rect,
                border_color,
                10 if hover else 3
            )

            pygame.draw.rect(screen, UI_BG, rect)
            pygame.draw.rect(
                screen,
                border_color,
                rect,
                2,
                border_radius=6
            )

            num_text = font_big.render(
                str(level),
                True,
                TEXT_COLOR
            )

            screen.blit(
                num_text,
                (
                    rect.centerx - num_text.get_width() // 2,
                    rect.centery - num_text.get_height() // 2
                )
            )

        exit_btn = pygame.Rect(
            WIDTH // 2 - 100,
            start_y + 2 * card_h + spacing_y + 40,
            200,
            50
        )

        hover_exit = exit_btn.collidepoint(mouse_pos)

        draw_glow_rect(
            screen,
            exit_btn,
            FOOD_COLOR,
            10 if hover_exit else 0
        )

        pygame.draw.rect(screen, UI_BG, exit_btn)
        pygame.draw.rect(
            screen,
            FOOD_COLOR,
            exit_btn,
            2,
            border_radius=6
        )

        ex_text = font_main.render("ВЫЙТИ", True, FOOD_COLOR)

        screen.blit(
            ex_text,
            (
                exit_btn.centerx - ex_text.get_width() // 2,
                exit_btn.centery - ex_text.get_height() // 2
            )
        )

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                if start_btn.collidepoint(mouse_pos):
                    return 1

                if exit_btn.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

                for i in range(10):
                    level = i + 1
                    row = i // 5
                    col = i % 5

                    x = start_x + col * (card_w + spacing_x)
                    y = start_y + row * (card_h + spacing_y)

                    rect = pygame.Rect(x, y, card_w, card_h)

                    if rect.collidepoint(mouse_pos):
                        return level

        clock.tick(60)


# --- ИГРА ---

def play_level(level_num, save_data):
    level_data = LEVELS[level_num]

    walls = list(level_data["walls"])
    target = level_data["target"]

    spawn_x = GRID_WIDTH // 2
    spawn_y = GRID_HEIGHT // 2

    walls = [
        w for w in walls
        if abs(w[0] - spawn_x) > 3 or abs(w[1] - spawn_y) > 3
    ]

    snake = Snake(spawn_x, spawn_y)

    food = Food(
        walls,
        snake.body,
        (spawn_x, spawn_y)
    )

    special_item = None

    score = 0

    # Все таймеры хранятся в секундах.
    spawn_timer = 0.0
    move_accumulator = 0.0
    poison_tick_timer = 0.0

    start_countdown = 3.0
    state = "countdown"

    debuffs_received = 0
    esc_pressed = False

    notification_text = ""
    notification_color = TEXT_COLOR
    notification_timer = 0.0

    buffs = {
        "shield": 0.0,
        "speed": 0.0,
        "magnet": 0.0,
        "life": 0.0,
        "slow": 0.0,
        "poison": 0.0,
        "invert": 0.0,
        "freeze": 0.0,
        "dark": 0.0,
        "accel": 0.0
    }

    bg_grid = pygame.Surface((WIDTH, HEIGHT))
    bg_grid.fill(BG_COLOR)

    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(
            bg_grid,
            GRID_COLOR,
            (x, 0),
            (x, HEIGHT)
        )

    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(
            bg_grid,
            GRID_COLOR,
            (0, y),
            (WIDTH, y)
        )

    while True:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        mouse_pos = pygame.mouse.get_pos()

        # Уведомления
        if notification_timer > 0:
            notification_timer = max(
                0.0,
                notification_timer - dt
            )

            if notification_timer <= 0:
                notification_text = ""

        # --- СОБЫТИЯ ---

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE and not esc_pressed:
                    esc_pressed = True

                    if state in ("countdown", "play"):
                        state = "pause"

                    elif state == "pause":
                        state = (
                            "countdown"
                            if start_countdown > 0
                            else "play"
                        )

                if state == "play":

                    if buffs["freeze"] <= 0:

                        if buffs["invert"] > 0:

                            if event.key == pygame.K_UP:
                                snake.change_direction((0, 1))

                            if event.key == pygame.K_DOWN:
                                snake.change_direction((0, -1))

                            if event.key == pygame.K_LEFT:
                                snake.change_direction((1, 0))

                            if event.key == pygame.K_RIGHT:
                                snake.change_direction((-1, 0))

                        else:

                            if event.key == pygame.K_UP:
                                snake.change_direction((0, -1))

                            if event.key == pygame.K_DOWN:
                                snake.change_direction((0, 1))

                            if event.key == pygame.K_LEFT:
                                snake.change_direction((-1, 0))

                            if event.key == pygame.K_RIGHT:
                                snake.change_direction((1, 0))

                    if event.key == pygame.K_x:

                        if snake.try_swap_head_tail(
                            walls,
                            food,
                            special_item
                        ):
                            notification_text = "РАЗВОРОТ ВЫПОЛНЕН"
                            notification_color = ACCENT_COLOR
                            notification_timer = 1.0

                        else:
                            if snake.swap_cooldown > 0:
                                notification_text = (
                                    "РАЗВОРОТ НЕДОСТУПЕН: "
                                    f"{math.ceil(snake.swap_cooldown)}с"
                                )

                                notification_color = FOOD_COLOR
                                notification_timer = 1.0

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_ESCAPE:
                    esc_pressed = False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                if state == "pause":

                    if pygame.Rect(
                        WIDTH // 2 - 100, 250, 200, 50
                    ).collidepoint(mouse_pos):
                        state = (
                            "countdown"
                            if start_countdown > 0
                            else "play"
                        )

                    elif pygame.Rect(
                        WIDTH // 2 - 100, 320, 200, 50
                    ).collidepoint(mouse_pos):
                        return "restart"

                    elif pygame.Rect(
                        WIDTH // 2 - 100, 390, 200, 50
                    ).collidepoint(mouse_pos):
                        return "menu"

                    elif pygame.Rect(
                        WIDTH // 2 - 100, 460, 200, 50
                    ).collidepoint(mouse_pos):
                        pygame.quit()
                        sys.exit()

                elif state == "win":

                    if level_num < 10 and pygame.Rect(
                        WIDTH // 2 - 100, 400, 200, 50
                    ).collidepoint(mouse_pos):
                        return "next"

                    if pygame.Rect(
                        WIDTH // 2 - 100, 470, 200, 50
                    ).collidepoint(mouse_pos):
                        return "restart"

                    if pygame.Rect(
                        WIDTH // 2 - 100, 540, 200, 50
                    ).collidepoint(mouse_pos):
                        return "menu"

                elif state == "lose":

                    if pygame.Rect(
                        WIDTH // 2 - 100, 400, 200, 50
                    ).collidepoint(mouse_pos):
                        return "restart"

                    if pygame.Rect(
                        WIDTH // 2 - 100, 470, 200, 50
                    ).collidepoint(mouse_pos):
                        return "menu"

        # --- ОБНОВЛЕНИЕ ИГРЫ ---

        if state == "countdown":

            start_countdown -= dt

            if start_countdown <= 0:
                state = "play"
                start_countdown = 0

        elif state == "play":

            # Обновляем таймеры эффектов.
            for key in list(buffs):
                if buffs[key] > 0:
                    buffs[key] = max(
                        0.0,
                        buffs[key] - dt
                    )

            # Эффект яда.
            if buffs["poison"] > 0:

                poison_tick_timer -= dt

                if poison_tick_timer <= 0:

                    if len(snake.body) > 3:
                        snake.body.pop()

                    poison_tick_timer = 2.0

            else:
                poison_tick_timer = 0.0

            # Перезарядка разворота — 5 реальных секунд.
            if snake.swap_cooldown > 0:
                snake.swap_cooldown = max(
                    0.0,
                    snake.swap_cooldown - dt
                )

            # Появление бонуса.
            spawn_timer += dt

            if spawn_timer >= 5.0 and special_item is None:

                new_item = SpecialItem(
                    walls,
                    snake.body,
                    snake.body[0],
                    occupied=[food.position]
                )

                if new_item.position is not None:
                    special_item = new_item

                spawn_timer = 0.0

            # Скорость змейки.
            speed_multiplier = 1.0

            if buffs["speed"] > 0:
                speed_multiplier *= 1.4

            if buffs["accel"] > 0:
                speed_multiplier *= 1.5

            if buffs["slow"] > 0:
                speed_multiplier *= 0.65

            effective_fps = max(
                3.0,
                min(BASE_FPS * 2.0, BASE_FPS * speed_multiplier)
            )

            move_interval = 1.0 / effective_fps
            move_accumulator += dt

            while move_accumulator >= move_interval and state == "play":

                move_accumulator -= move_interval

                snake.move()

                # Магнит двигает яблоко к голове.
                food.update(
                    walls,
                    snake.body,
                    buffs["magnet"]
                )

                # Проверяем обычное яблоко.
                if snake.body[0] == food.position:

                    snake.grow_flag = True
                    score += 1

                    occupied = (
                        [special_item.position]
                        if special_item is not None
                        else []
                    )

                    food = Food(
                        walls,
                        snake.body,
                        snake.body[0],
                        occupied=occupied
                    )

                # Проверяем бонус.
                if (
                    special_item is not None
                    and snake.body[0] == special_item.position
                ):

                    t = special_item.type

                    name, desc, color = EFFECT_INFO.get(
                        t,
                        ("???", "", TEXT_COLOR)
                    )

                    notification_text = f"{name} — {desc}"
                    notification_color = color
                    notification_timer = 2.8

                    durations = {
                        "shield": 7.0,
                        "speed": 5.0,
                        "magnet": 8.0,
                        "life": 3600.0,
                        "slow": 6.0,
                        "poison": 6.0,
                        "invert": 5.0,
                        "freeze": 2.0,
                        "dark": 7.0,
                        "accel": 5.0
                    }

                    buffs[t] = durations.get(t, 0.0)

                    if t == "poison":
                        poison_tick_timer = 2.0

                    if t in (
                        "invert",
                        "freeze",
                        "dark",
                        "poison",
                        "accel"
                    ):
                        debuffs_received += 1

                    special_item = None

                # Победа проверяется до столкновения.
                if score >= target:

                    state = "win"

                    if score > save_data.get("record", 0):
                        save_data["record"] = score
                        save_game(save_data)

                    break

                # Проверяем столкновения.
                if snake.check_collision(walls):

                    if buffs["shield"] > 0:

                        buffs["shield"] = 0.0
                        snake = Snake(spawn_x, spawn_y)
                        move_accumulator = 0.0

                    elif buffs["life"] > 0:

                        buffs["life"] = 0.0
                        snake = Snake(spawn_x, spawn_y)
                        move_accumulator = 0.0

                    else:
                        state = "lose"

                    break

        # --- ОТРИСОВКА ---

        screen.blit(bg_grid, (0, 0))

        # Стены.
        for wall in walls:

            rect = pygame.Rect(
                wall[0] * CELL_SIZE + 4,
                wall[1] * CELL_SIZE + 80 + 4,
                CELL_SIZE - 8,
                CELL_SIZE - 8
            )

            draw_glow_rect(
                screen,
                rect,
                WALL_CORE,
                5
            )

            pygame.draw.rect(
                screen,
                WALL_CORE,
                rect,
                2,
                border_radius=2
            )

        # Змейка.
        for i, segment in enumerate(snake.body):

            color = (
                SNAKE_COLOR
                if i == 0
                else (0, 180, 80)
            )

            if buffs["shield"] > 0:
                color = BUFF_COLOR

            rect = pygame.Rect(
                segment[0] * CELL_SIZE,
                segment[1] * CELL_SIZE + 80,
                CELL_SIZE,
                CELL_SIZE
            )

            if i == 0:
                draw_glow_rect(
                    screen,
                    rect,
                    color,
                    10
                )

            pygame.draw.rect(
                screen,
                color,
                rect.inflate(-4, -4),
                border_radius=5
            )

        # Обычное яблоко.
        if food.position is not None:

            fcx = (
                food.position[0] * CELL_SIZE
                + CELL_SIZE // 2
            )

            fcy = (
                food.position[1] * CELL_SIZE
                + CELL_SIZE // 2
                + 80
            )

            draw_glow_circle(
                screen,
                (fcx, fcy),
                6,
                FOOD_COLOR,
                8
            )

            pygame.draw.circle(
                screen,
                FOOD_COLOR,
                (fcx, fcy),
                6
            )

        # Специальный бонус.
        if (
            special_item is not None
            and special_item.position is not None
        ):

            scx = (
                special_item.position[0] * CELL_SIZE
                + CELL_SIZE // 2
            )

            scy = (
                special_item.position[1] * CELL_SIZE
                + CELL_SIZE // 2
                + 80
            )

            draw_glow_circle(
                screen,
                (scx, scy),
                8,
                special_item.color,
                10
            )

            special_item.draw(
                screen,
                scx,
                scy,
                18
            )

        # Эффект темноты.
        if buffs["dark"] > 0:

            dark_surf = pygame.Surface(
                (WIDTH, HEIGHT),
                pygame.SRCALPHA
            )

            dark_surf.fill((0, 0, 0, 240))

            head_x = (
                snake.body[0][0] * CELL_SIZE
                + CELL_SIZE // 2
            )

            head_y = (
                snake.body[0][1] * CELL_SIZE
                + CELL_SIZE // 2
                + 80
            )

            pygame.draw.circle(
                dark_surf,
                (0, 0, 0, 0),
                (head_x, head_y),
                100
            )

            screen.blit(dark_surf, (0, 0))

        # --- ВЕРХНЯЯ ПАНЕЛЬ ---

        pygame.draw.rect(
            screen,
            UI_BG,
            (0, 0, WIDTH, 80)
        )

        pygame.draw.line(
            screen,
            UI_BORDER,
            (0, 80),
            (WIDTH, 80),
            2
        )

        ui_text = font_main.render(
            f"УРОВЕНЬ: {level_num}  |  СЧЕТ: {score}/{target}",
            True,
            TEXT_COLOR
        )

        screen.blit(ui_text, (20, 25))

        # Индикатор разворота.
        if snake.swap_cooldown > 0:

            cd_text = font_small.render(
                f"РАЗВОРОТ (X): {math.ceil(snake.swap_cooldown)}с",
                True,
                FOOD_COLOR
            )

        else:

            cd_text = font_small.render(
                "РАЗВОРОТ (X): ГОТОВ",
                True,
                SNAKE_COLOR
            )

        screen.blit(
            cd_text,
            (WIDTH - 350, 32)
        )

        pause_btn = pygame.Rect(
            WIDTH - 120,
            15,
            100,
            50
        )

        draw_button(
            screen,
            "ПАУЗА",
            pause_btn,
            ACCENT_COLOR,
            pause_btn.collidepoint(mouse_pos)
        )

        if (
            pause_btn.collidepoint(mouse_pos)
            and pygame.mouse.get_pressed()[0]
            and state in ("countdown", "play")
        ):
            state = "pause"

        # --- ПАНЕЛЬ АКТИВНЫХ ЭФФЕКТОВ ---

        eff_y = 90

        for k in [
            "shield",
            "speed",
            "magnet",
            "life",
            "slow",
            "poison",
            "invert",
            "freeze",
            "dark",
            "accel"
        ]:

            if buffs.get(k, 0) > 0:

                name, desc, color = EFFECT_INFO.get(
                    k,
                    ("", "", TEXT_COLOR)
                )

                duration_label = (
                    "1 раз"
                    if k == "life"
                    else f"{math.ceil(buffs[k])}с"
                )

                eff_text = font_small.render(
                    f"{name}: {duration_label}",
                    True,
                    color
                )

                screen.blit(
                    eff_text,
                    (10, eff_y)
                )

                eff_y += 20

        # --- УВЕДОМЛЕНИЕ ---

        if notification_timer > 0 and notification_text:

            notif_rect = pygame.Rect(
                WIDTH // 2 - 250,
                90,
                500,
                40
            )

            draw_glow_rect(
                screen,
                notif_rect,
                notification_color,
                10
            )

            pygame.draw.rect(
                screen,
                BG_COLOR,
                notif_rect
            )

            pygame.draw.rect(
                screen,
                notification_color,
                notif_rect,
                2,
                border_radius=6
            )

            n_text = font_small.render(
                notification_text,
                True,
                notification_color
            )

            screen.blit(
                n_text,
                (
                    notif_rect.centerx - n_text.get_width() // 2,
                    notif_rect.centery - n_text.get_height() // 2
                )
            )

        # --- ОВЕРЛЕИ ---

        if state == "countdown":

            s = pygame.Surface(
                (WIDTH, HEIGHT),
                pygame.SRCALPHA
            )

            s.fill((0, 0, 0, 200))
            screen.blit(s, (0, 0))

            count_text = font_huge.render(
                str(max(1, math.ceil(start_countdown))),
                True,
                ACCENT_COLOR
            )

            screen.blit(
                count_text,
                (
                    WIDTH // 2 - count_text.get_width() // 2,
                    HEIGHT // 2 - count_text.get_height() // 2
                )
            )

            info = font_main.render(
                "ПРИГОТОВЬТЕСЬ",
                True,
                TEXT_COLOR
            )

            screen.blit(
                info,
                (
                    WIDTH // 2 - info.get_width() // 2,
                    HEIGHT // 2 + 60
                )
            )

        elif state == "pause":

            s = pygame.Surface(
                (WIDTH, HEIGHT),
                pygame.SRCALPHA
            )

            s.fill((0, 0, 0, 220))
            screen.blit(s, (0, 0))

            title = font_big.render(
                "ПАУЗА",
                True,
                TEXT_COLOR
            )

            screen.blit(
                title,
                (
                    WIDTH // 2 - title.get_width() // 2,
                    150
                )
            )

            draw_button(
                screen,
                "ПРОДОЛЖИТЬ",
                pygame.Rect(WIDTH // 2 - 100, 250, 200, 50),
                SNAKE_COLOR,
                pygame.Rect(
                    WIDTH // 2 - 100, 250, 200, 50
                ).collidepoint(mouse_pos)
            )

            draw_button(
                screen,
                "ЗАНОВО",
                pygame.Rect(WIDTH // 2 - 100, 320, 200, 50),
                ACCENT_COLOR,
                pygame.Rect(
                    WIDTH // 2 - 100, 320, 200, 50
                ).collidepoint(mouse_pos)
            )

            draw_button(
                screen,
                "В МЕНЮ",
                pygame.Rect(WIDTH // 2 - 100, 390, 200, 50),
                BUFF_COLOR,
                pygame.Rect(
                    WIDTH // 2 - 100, 390, 200, 50
                ).collidepoint(mouse_pos)
            )

            draw_button(
                screen,
                "ВЫЙТИ",
                pygame.Rect(WIDTH // 2 - 100, 460, 200, 50),
                FOOD_COLOR,
                pygame.Rect(
                    WIDTH // 2 - 100, 460, 200, 50
                ).collidepoint(mouse_pos)
            )

        elif state == "win":

            s = pygame.Surface(
                (WIDTH, HEIGHT),
                pygame.SRCALPHA
            )

            s.fill((0, 0, 0, 220))
            screen.blit(s, (0, 0))

            title = font_big.render(
                "УРОВЕНЬ ПРОЙДЕН!",
                True,
                SNAKE_COLOR
            )

            screen.blit(
                title,
                (
                    WIDTH // 2 - title.get_width() // 2,
                    150
                )
            )

            score_txt = font_main.render(
                f"Собрано яблок: {score}",
                True,
                TEXT_COLOR
            )

            screen.blit(
                score_txt,
                (
                    WIDTH // 2 - score_txt.get_width() // 2,
                    230
                )
            )

            if level_num < 10:

                draw_button(
                    screen,
                    "СЛЕДУЮЩИЙ",
                    pygame.Rect(WIDTH // 2 - 100, 400, 200, 50),
                    SNAKE_COLOR,
                    pygame.Rect(
                        WIDTH // 2 - 100, 400, 200, 50
                    ).collidepoint(mouse_pos)
                )

            draw_button(
                screen,
                "ПОВТОРИТЬ",
                pygame.Rect(WIDTH // 2 - 100, 470, 200, 50),
                ACCENT_COLOR,
                pygame.Rect(
                    WIDTH // 2 - 100, 470, 200, 50
                ).collidepoint(mouse_pos)
            )

            draw_button(
                screen,
                "В МЕНЮ",
                pygame.Rect(WIDTH // 2 - 100, 540, 200, 50),
                BUFF_COLOR,
                pygame.Rect(
                    WIDTH // 2 - 100, 540, 200, 50
                ).collidepoint(mouse_pos)
            )

        elif state == "lose":

            s = pygame.Surface(
                (WIDTH, HEIGHT),
                pygame.SRCALPHA
            )

            s.fill((0, 0, 0, 220))
            screen.blit(s, (0, 0))

            title = font_big.render(
                "ИГРА ОКОНЧЕНА",
                True,
                FOOD_COLOR
            )

            screen.blit(
                title,
                (
                    WIDTH // 2 - title.get_width() // 2,
                    150
                )
            )

            score_txt = font_main.render(
                f"Ваш счет: {score}",
                True,
                TEXT_COLOR
            )

            screen.blit(
                score_txt,
                (
                    WIDTH // 2 - score_txt.get_width() // 2,
                    230
                )
            )

            draw_button(
                screen,
                "ЗАНОВО",
                pygame.Rect(WIDTH // 2 - 100, 400, 200, 50),
                ACCENT_COLOR,
                pygame.Rect(
                    WIDTH // 2 - 100, 400, 200, 50
                ).collidepoint(mouse_pos)
            )

            draw_button(
                screen,
                "В МЕНЮ",
                pygame.Rect(WIDTH // 2 - 100, 470, 200, 50),
                BUFF_COLOR,
                pygame.Rect(
                    WIDTH // 2 - 100, 470, 200, 50
                ).collidepoint(mouse_pos)
            )

        pygame.display.flip()


def main():
    logger.info("Игра запущена")

    try:
        while True:
            save_data = load_save()
            level_to_play = draw_menu()

            playing = True
            current_level = level_to_play

            while playing:
                result = play_level(
                    current_level,
                    save_data
                )

                if result == "next":
                    current_level += 1

                    if current_level > 10:
                        playing = False

                elif result == "menu":
                    playing = False

                elif result == "restart":
                    pass

    except Exception:
        logger.exception("Критическая ошибка во время работы игры")
        raise

    finally:
        pygame.quit()
        logger.info("Игра завершила работу")


if __name__ == "__main__":
    main()
