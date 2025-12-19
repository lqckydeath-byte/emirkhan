import pygame
import sys
import math

pygame.init()
pygame.mixer.init()

# Load UI sound
ui_buttonclick = pygame.mixer.Sound("assets/sounds/Ui_buttonclick.mp3.wav")

def show_control(okno, w, h):
    # -------------------------
    WIN_W, WIN_H = w, h
    screen = okno
    pygame.display.set_caption("Управление")

    # -------------------------
    # FONTS
    # -------------------------
    font_title = pygame.font.Font("assets/font.ttf", 60)          # Заголовок сверху
    font_control_title = pygame.font.Font("assets/font.ttf", 55)  # "Игрок 1 / Игрок 2"
    font_control = pygame.font.Font("assets/font.ttf", 45)        # Текст управления

    # -------------------------
    # COLORS
    # -------------------------
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)

    CHAR_COLORS_FIXED = {
        "Невермор": (200, 40, 40)
    }

    # -------------------------
    # BACKGROUND (AUTO SCALE)
    # -------------------------
    bg_raw = pygame.image.load("assets/background_control.png").convert()
    bg_w, bg_h = bg_raw.get_size()
    scale = WIN_H / bg_h
    new_w = int(bg_w * scale)
    bg = pygame.transform.smoothscale(bg_raw, (new_w, WIN_H))
    bg_x = (WIN_W - new_w) // 2

    # -------------------------
    # CHARACTERS
    # -------------------------
    characters = ["Невермор"]
    selected = 0
    previous_selected = "Невермор"


    # -------------------------
    # LOAD CHARACTER IMAGES
    # -------------------------
    character_images = {
        "Невермор": pygame.image.load("assets/shadowfiend.png").convert_alpha(),
    }

    # Масштабируем изображения (примерно по высоте 400px)
    for name, img in character_images.items():
        scale_factor = 750 / img.get_height()
        w, h = img.get_size()
        character_images[name] = pygame.transform.smoothscale(img, (int(w * scale_factor), 750 ))

    # Переменные для анимации персонажа в центре
    center_anim_active = False
    center_anim_start = 0
    center_anim_direction = 1  # 1 = появление, -1 = исчезновение
    current_center_alpha = 255

    # -------------------------
    # CONTROL DATA
    # -------------------------
    controls_data = {
        "Игрок 1": [
            ("Влево", "A"), ("Вправо", "D"), ("Прыжок", "W"),
            ("Атака", "J"), ("Скилл 1", "K"), ("Скилл 2", "L"), ("Скилл 3", "I")
        ],
        "Игрок 2": [
            ("Влево", "Стрелка лево"), ("Вправо", "Стрелка вправо"), ("Прыжок", "Стрелка вверх"),
            ("Атака", "NUM1"), ("Скилл 1", "NUM2"), ("Скилл 2", "NUM3"), ("Скилл 3", "NUM5")
        ]
    }

    # -------------------------
    # FADE-IN / FADE-OUT
        # -------------------------
    # ANIMATION VARIABLES
    # -------------------------
    anim_time = 300
    anim_start = 0
    anim_active = False
    anim_direction = 0  # -1 = влево, 1 = вправо

    def start_column_transition(direction=1):
        nonlocal anim_active, anim_start, anim_direction
        anim_active = True
        anim_start = pygame.time.get_ticks()
        anim_direction = direction

    # -------------------------
    # CHARACTER COLOR ANIMATION
    # -------------------------
    def get_character_color(name, t):
        speed = 0.003
        phase = t * speed
        if name == "Невермор":
            r = 200 + 55 * math.sin(phase)
            g = 40 + 15 * math.sin(phase)
            b = 40 + 15 * math.sin(phase)
            r = max(145, min(255, r))
            g = max(50, min(255, g))
            b = max(50, min(255, b))
        else:
            r = g = b = 255
        return (int(r), int(g), int(b))

    # -------------------------
    # DRAW TOP BAR
    # -------------------------
    def draw_top_bar(character, t):
        bar_height = 100
        pygame.draw.rect(screen, BLACK, (0, 0, WIN_W, bar_height))
        color = get_character_color(character, t)
        text = font_title.render(f"<-    {character}    ->", True, color)
        text_rect = text.get_rect(center=(WIN_W // 2, bar_height // 2))
        screen.blit(text, text_rect)

        # Кликабельные зоны стрелок
        left_arrow = pygame.Rect(text_rect.left, text_rect.top, 80, text_rect.height)
        right_arrow = pygame.Rect(text_rect.right - 80, text_rect.top, 80, text_rect.height)
        return left_arrow, right_arrow

    # -------------------------
    # DRAW CONTROLS
    # -------------------------
    def draw_controls(character, t):
        nonlocal anim_active
        color = CHAR_COLORS_FIXED.get(character, WHITE)
        left_x_base = int(WIN_W * 0.10)
        right_x_base = int(WIN_W * 0.65) + 75
        y_start = 200
        line_h = 65

        offset = 0
        if anim_active:
            elapsed = pygame.time.get_ticks() - anim_start
            k = min(1, elapsed / anim_time)
            smooth = 1 - (1 - k) ** 2
            offset = anim_direction * (1 - smooth) * 600
            if elapsed >= anim_time:
                anim_active = False
                offset = 0

        left_x = left_x_base + offset
        right_x = right_x_base + offset

        # Игрок 1
        title1 = font_control_title.render("Игрок 1", True, color)
        screen.blit(title1, (left_x, y_start))
        for i, (action, key) in enumerate(controls_data["Игрок 1"]):
            text_line = font_control.render(f"{action}: {key}", True, WHITE)
            screen.blit(text_line, (left_x, y_start + 80 + i * line_h))

        # Игрок 2
        title2 = font_control_title.render("Игрок 2", True, color)
        screen.blit(title2, (right_x, y_start))
        for i, (action, key) in enumerate(controls_data["Игрок 2"]):
            text_line = font_control.render(f"{action}: {key}", True, WHITE)
            screen.blit(text_line, (right_x, y_start + 80 + i * line_h))

    # -------------------------
    # DRAW CENTER CHARACTER
    # -------------------------
    def draw_center_character(name, t):
        nonlocal center_anim_active, center_anim_start, center_anim_direction, current_center_alpha

        img = character_images[name]
        img_rect = img.get_rect(center=(WIN_W // 2 - 30, WIN_H // 2 + 100))


        if center_anim_active:
            elapsed = pygame.time.get_ticks() - center_anim_start
            k = min(1, elapsed / anim_time)
            smooth = 1 - (1 - k) ** 2
            if center_anim_direction == -1:
                alpha = int(255 * (1 - smooth))
            else:
                alpha = int(255 * smooth)
            current_center_alpha = alpha
            if elapsed >= anim_time:
                center_anim_active = False
                current_center_alpha = 255 if center_anim_direction == 1 else 0
        else:
            current_center_alpha = 255

        img_to_draw = img.copy()
        img_to_draw.set_alpha(current_center_alpha)
        screen.blit(img_to_draw, img_rect)

    # -------------------------
    # MAIN LOOP
    # -------------------------
    clock = pygame.time.Clock()
    running = True

    while running:
        t = pygame.time.get_ticks()
        screen.blit(bg, (bg_x, 0))

        # --- Верхняя панель ---
        left_arrow, right_arrow = draw_top_bar(characters[selected], t)

        # --- Управление ---
        draw_controls(characters[selected], t)

        # --- Персонаж в центре ---
        draw_center_character(previous_selected, t)
        pygame.display.flip()
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    if not center_anim_active:
                        # Исчезновение старого персонажа
                        center_anim_active = True
                        center_anim_start = pygame.time.get_ticks()
                        center_anim_direction = -1

                        # Меняем selected
                        selected = (selected - 1) % len(characters)

                        # Новое имя для анимации
                        previous_selected = characters[selected]

                        # Появление нового персонажа
                        center_anim_active = True
                        center_anim_start = pygame.time.get_ticks()
                        center_anim_direction = 1

                        start_column_transition(-1)

                if event.key == pygame.K_RIGHT:
                    center_anim_active = True
                    center_anim_start = pygame.time.get_ticks()
                    center_anim_direction = -1

                    selected = (selected + 1) % len(characters)
                    previous_selected = characters[selected]

                    center_anim_active = True
                    center_anim_start = pygame.time.get_ticks()
                    center_anim_direction = 1

                    start_column_transition(1)

                if event.key == pygame.K_ESCAPE:
                    ui_buttonclick.play()
                    return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if left_arrow.collidepoint(mx, my):
                ui_buttonclick.play()
                center_anim_active = True
                center_anim_start = pygame.time.get_ticks()
                center_anim_direction = -1

                selected = (selected - 1) % len(characters)
                previous_selected = characters[selected]

                center_anim_active = True
                center_anim_start = pygame.time.get_ticks()
                center_anim_direction = 1

                start_column_transition(-1)

            if right_arrow.collidepoint(mx, my):
                ui_buttonclick.play()
                center_anim_active = True
                center_anim_start = pygame.time.get_ticks()
                center_anim_direction = -1

                selected = (selected + 1) % len(characters)
                previous_selected = characters[selected]

                center_anim_active = True
                center_anim_start = pygame.time.get_ticks()
                center_anim_direction = 1

                start_column_transition(1)

    return
