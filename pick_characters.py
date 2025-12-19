import pygame
import sys

pygame.init()
pygame.mixer.init()

# -------------------------

# -------------------------
# SCREEN SETTINGS
# -------------------------
WIDTH, HEIGHT = 1920, 1080
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Character Select")

# -------------------------
# FONTS
# -------------------------
font_title = pygame.font.Font("assets/font.ttf", 60)
font_name = pygame.font.Font("assets/font.ttf", 30)
font_small = pygame.font.Font("assets/font.ttf", 26)
font_desc = pygame.font.Font("assets/font.ttf", 24)
font_big = pygame.font.Font("assets/font.ttf", 50)
font_select = pygame.font.Font("assets/font.ttf", 80)

# -------------------------
# COLORS
# -------------------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 40, 40)
RED_BORDER = (255, 60, 60)
GREEN = (80, 200, 80)
BLUE = (80, 160, 255)
GRAY = (180, 180, 180)
DARK_BG = (15, 15, 15)
DARK_PANEL = (25, 0, 0)

# ------------------------------------------------
# CHARACTER DATA
# ------------------------------------------------
characters_data = {
    "Невермор": {
        "color": RED,
        "description": [
            "Демон тьмы, крадет души врагов, усиливает",
            "свою магию и наносит мощный урон на расстоянии."
        ],
        "abilities": [
            ("Взрыв Тени", "assets/sf_coil.png", "Наносит урон по площади и замедляет врагов."),
            ("Присутствие Темного Лорда", "assets/sf_passive.png", "Пассивно усиливает урон и снижает броню врагов."),
            ("Реквием", "assets/sf_requiem.png", "Выпускает волны душ, нанося ОГРОМНЫЙ урон врагам.")
        ]
    }
}

# -------------------------
# CHARACTER LIST
# -------------------------
characters = list(characters_data.keys()) + ["???" for i in range(18)]
selected = 0

# PLAYERS SELECTION
current_player = 1
player1_char = None
player2_char = None

# -------------------------
# GRID SETTINGS
# -------------------------
grid_x = 80
grid_y = 160
cell_w = 150
cell_h = 150
padding_x = 30
padding_y = 50

# -------------------------
# PLACEHOLDER BOX
# -------------------------
def draw_placeholder(x, y, w, h):
    pygame.draw.rect(screen, BLACK, (x, y, w, h))
    pygame.draw.rect(screen, RED_BORDER, (x, y, w, h), 3)

# -------------------------
# ICONS FOR GRID
# -------------------------
character_grid_icons = {
    "Невермор": pygame.image.load("assets/sf_icon.png").convert_alpha()
}

# ------------------------------------------------
# FRAME LOADING
# ------------------------------------------------
def load_frames(folder, prefix, count, ext, size=(120,120)):
    frames = []
    for i in range(count):
        if ext == "jpg":
            path = f"assets/frames/{folder}/{prefix}{i:04}.jpg"
        else:
            path = f"assets/frames/{folder}/{prefix}{i}.png"
        try:
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.smoothscale(img, size)
            frames.append(img)
        except:
            pass
    return frames

sf_frames = load_frames("sf", "sf_portrait-", 60, "png")

sf_index = 0
portrait_speed = 0.25

# FOR "???" QUESTION MARK
question_color = WHITE

# ------------------------------------------------
# RIGHT PANEL
# ------------------------------------------------
def draw_right_panel():
    pygame.draw.rect(screen, DARK_PANEL, (1100, 0, 820, HEIGHT))

    name = characters[selected]

    # UNKNOWN CHARACTER
    if name not in characters_data:
        text1 = font_big.render("ПЕРСОНАЖ", True, WHITE)
        text2 = font_big.render("В РАЗРАБОТКЕ", True, RED)
        screen.blit(text1, (1300, 400))
        screen.blit(text2, (1275, 470))
        return

    data = characters_data[name]
    color = data["color"]

    avatar_rect = pygame.Rect(1150, 70, 120, 120)
    pygame.draw.rect(screen, BLACK, avatar_rect)
    pygame.draw.rect(screen, RED_BORDER, avatar_rect, 3)

    # ANIMATED PORTRAITS
    if name == "Невермор" and sf_frames:
        frame = sf_frames[int(sf_index)]
        screen.blit(frame, (1150, 70))

    # NAME
    title = font_name.render(name, True, WHITE)
    screen.blit(title, (1300, 80))

    stat = font_small.render("0 раз сыграно", True, GRAY)
    screen.blit(stat, (1300, 130))

    # DESCRIPTION
    y = 220
    for line in data["description"]:
        t = font_desc.render(line, True, WHITE)
        screen.blit(t, (1150, y))
        y += 32
    y += 40

    # ABILITIES
    y = 300
    ability_size = 70

    for ability_name, icon_path, desc in data["abilities"]:
        try:
            img = pygame.image.load(icon_path).convert_alpha()
            img = pygame.transform.smoothscale(img, (ability_size, ability_size))
            screen.blit(img, (1150, y))
        except:
            pygame.draw.rect(screen, BLACK, (1150, y, ability_size, ability_size))

        pygame.draw.rect(screen, color, (1150, y, ability_size, ability_size), 2)

        ability_title = font_small.render(ability_name, True, color)
        screen.blit(ability_title, (1235, y))

        ability_desc = font_desc.render(desc, True, WHITE)
        screen.blit(ability_desc, (1235, y + 32))

        y += 90


# ------------------------------------------------
# CHARACTER GRID
# ------------------------------------------------
def draw_character_grid(mouse_pos):
    global selected
    index = 0

    for row in range(4):
        for col in range(5):
            if index >= len(characters):
                return

            x = grid_x + col * (cell_w + padding_x)
            y = grid_y + row * (cell_h + padding_y)
            rect = pygame.Rect(x, y, cell_w, cell_h)

            if rect.collidepoint(mouse_pos) and pygame.mouse.get_pressed()[0]:
                selected = index

            # highlight
            if index == selected:
                pygame.draw.rect(screen, RED_BORDER, (x-6, y-6, cell_w+12, cell_h+12), 4)
            elif rect.collidepoint(mouse_pos):
                pygame.draw.rect(screen, WHITE, (x-3, y-3, cell_w+6, cell_h+6), 2)

            draw_placeholder(x, y, cell_w, cell_h)

            name = characters[index]

            if name in character_grid_icons:
                img = character_grid_icons[name]

                target_size = 120

                ow, oh = img.get_size()
                scale = target_size / max(ow, oh)
                nw = int(ow * scale)
                nh = int(oh * scale)
                img = pygame.transform.smoothscale(img, (nw, nh))

                img_x = x + (cell_w - nw) // 2
                img_y = y + (cell_h - nh) // 2

                screen.blit(img, (img_x, img_y))

            else:
                # DRAW QUESTION MARK FOR EMPTY SLOT
                q = font_title.render("?", True, WHITE)
                qx = x + (cell_w - q.get_width()) // 2
                qy = y + (cell_h - q.get_height()) // 2
                screen.blit(q, (qx, qy))

            label = font_small.render(name, True, WHITE)
            screen.blit(label, (x, y + cell_h + 10))

            index += 1


# ------------------------------------------------
# SELECTION OVERLAY EFFECT
# ------------------------------------------------
selection_message = ""
selection_color = RED
selection_start = 0
FADE_TIME = 1500
overlay_alpha = 0

def draw_selection_overlay():
    global overlay_alpha
    if selection_start == 0:
        return

    now = pygame.time.get_ticks()
    t = now - selection_start
    if t > FADE_TIME:
        return

    if t < FADE_TIME / 2:
        overlay_alpha = int((t / (FADE_TIME / 2)) * 200)
    else:
        overlay_alpha = int((1 - (t - FADE_TIME / 2) / (FADE_TIME / 2)) * 200)

    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.fill((0, 0, 0))
    overlay.set_alpha(overlay_alpha)
    screen.blit(overlay, (0, 0))

    bar = pygame.Surface((WIDTH, 200))
    bar.set_alpha(overlay_alpha + 40)
    bar.fill((0, 0, 0))
    screen.blit(bar, (0, HEIGHT // 2 - 100))

    for ox, oy in [(-3,0),(3,0),(0,-3),(0,3)]:
        shadow = font_select.render(selection_message, True, BLACK)
        screen.blit(shadow, (WIDTH//2 - shadow.get_width()//2 + ox,
                             HEIGHT//2 - shadow.get_height()//2 + oy))

    txt = font_select.render(selection_message, True, selection_color)
    screen.blit(txt, (WIDTH//2 - txt.get_width()//2,
                      HEIGHT//2 - txt.get_height()//2))


# INITIAL FADE-IN
initial_fade_time = 1000
initial_fade_start = pygame.time.get_ticks()
initial_fade_active = True

def draw_initial_fade():
    global initial_fade_active
    if not initial_fade_active:
        return
    now = pygame.time.get_ticks()
    t = now - initial_fade_start
    alpha = max(0, 180 - int((t / initial_fade_time) * 180))
    if t >= initial_fade_time:
        initial_fade_active = False
        alpha = 0
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.fill((0, 0, 0))
    overlay.set_alpha(alpha)
    screen.blit(overlay, (0, 0))


# ------------------------------------------------
# MAIN LOOP
# ------------------------------------------------
def start_pick(okno, w, h):
    global screen, WIDTH, HEIGHT
    global sf_index
    screen = okno
    WIDTH, HEIGHT = w, h
    
    # Load UI sounds
    ui_hero_picked = pygame.mixer.Sound("assets/sounds/Ui_hero_picked.mp3.wav")
    ui_buttonclick = pygame.mixer.Sound("assets/sounds/Ui_buttonclick.mp3.wav")
    ui_portal_disappear = pygame.mixer.Sound("assets/sounds/Ui_portal_disappear.mp3.wav")
    
    # Load replica sounds
    sound_base_path = "assets/sounds/shadowfiend/"
    sf1_replica_laugh = pygame.mixer.Sound(sound_base_path + "sf1_replica_laugh.wav")
    sf2_replica_laugh = pygame.mixer.Sound(sound_base_path + "sf2_replica_laugh.wav")
    
    # Set volumes
    import settings
    settings.load_settings()  # Reload latest settings
    ui_hero_picked.set_volume(settings.global_volume)
    ui_buttonclick.set_volume(settings.global_volume)
    ui_portal_disappear.set_volume(settings.global_volume)
    sf1_replica_laugh.set_volume(settings.global_volume)
    sf2_replica_laugh.set_volume(settings.global_volume)
    
    # Load and play hero select music
    pygame.mixer.music.load("assets/sounds/music/music_heroselect.wav")
    pygame.mixer.music.set_volume(settings.global_music_volume)
    pygame.mixer.music.play(-1)  # Loop indefinitely
    
    # Reset globals
    global current_player, player1_char, player2_char, selected, selection_message, selection_start
    current_player = 1
    player1_char = None
    player2_char = None
    selected = 0
    selection_message = ""
    selection_start = 0

    clock = pygame.time.Clock()

    while True:
        mouse_pos = pygame.mouse.get_pos()

        # UPDATE ANIMATION INDICES
        if sf_frames:
            sf_index = (sf_index + portrait_speed) % len(sf_frames)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key == pygame.K_LEFT:
                    selected = (selected - 1) % len(characters)
                    ui_buttonclick.play()
                if event.key == pygame.K_RIGHT:
                    selected = (selected + 1) % len(characters)
                    ui_buttonclick.play()
                if event.key == pygame.K_UP:
                    selected = (selected - 5) % len(characters)
                    ui_buttonclick.play()
                if event.key == pygame.K_DOWN:
                    selected = (selected + 5) % len(characters)
                    ui_buttonclick.play()

                if event.key == pygame.K_RETURN:
                    name = characters[selected]
                    if name in characters_data:  # Only allow real characters
                        if current_player == 1:
                            player1_char = name
                            current_player = 2
                            selected = 0  # Reset selection
                            selection_message = f"Первый игрок выбрал {name}"
                            selection_color = RED
                            selection_start = pygame.time.get_ticks()
                            ui_hero_picked.play()
                            if name == "Невермор":
                                sf1_replica_laugh.play()
                        else:
                            player2_char = name
                            selection_message = f"Второй игрок выбрал {name}"
                            selection_color = RED
                            selection_start = pygame.time.get_ticks()
                            ui_hero_picked.play()
                            if name == "Невермор":
                                sf2_replica_laugh.play()
                            # After selection, fade out and start game
                            pygame.time.wait(1000)  # Wait for message
                            fade_out_time = 500
                            fade_start = pygame.time.get_ticks()
                            fade_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                            while True:
                                now = pygame.time.get_ticks()
                                alpha = min(255, int((now - fade_start) / fade_out_time * 255))
                                fade_surf.fill((0,0,0,alpha))
                                screen.blit(fade_surf, (0,0))
                                pygame.display.flip()
                                if alpha >= 255:
                                    break
                            pygame.mixer.music.stop()
                            ui_portal_disappear.play()
                            import game
                            ret = game.start_game(player1_char, player2_char)
                            if ret == 'main_menu':
                                # Fade back into menu smoothly and restart menu music
                                try:
                                    fade_in_time = 800
                                    fade_start = pygame.time.get_ticks()
                                    fade_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                                    while True:
                                        now = pygame.time.get_ticks()
                                        alpha = max(0, 255 - int((now - fade_start) / fade_in_time * 255))
                                        fade_surf.fill((0, 0, 0, alpha))
                                        screen.blit(fade_surf, (0, 0))
                                        pygame.display.flip()
                                        clock.tick(60)
                                        if alpha <= 0:
                                            break
                                except Exception:
                                    pass
                                try:
                                    import settings
                                    pygame.mixer.music.load("assets/sounds/music/music_menu.wav")
                                    pygame.mixer.music.set_volume(settings.global_music_volume)
                                    pygame.mixer.music.play(-1)
                                except Exception:
                                    pass
                                return
                            # If returned from game, reset selection
                            current_player = 1
                            player1_char = None
                            player2_char = None
                            selected = 0
                            selection_message = ""
                    else:
                        selection_message = "Персонаж недоступен"
                        selection_color = RED
                        selection_start = pygame.time.get_ticks()

        screen.fill(DARK_BG)

        if current_player == 1:
            title_text = "Выбирает первый игрок"
        else:
            title_text = "Выбирает второй игрок"
        title = font_title.render(title_text, True, RED)
        screen.blit(title, (80, 50))

        draw_character_grid(mouse_pos)
        draw_right_panel()
        draw_initial_fade()
        draw_selection_overlay()

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    start_pick(screen, WIDTH, HEIGHT)
