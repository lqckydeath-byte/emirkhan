import pygame, sys
import json
import os

pygame.init()
pygame.mixer.init()

# Load UI sound
ui_buttonclick = pygame.mixer.Sound("assets/sounds/Ui_buttonclick.mp3.wav")

# Global volume variables
global_volume = 0.5
global_music_volume = 0.7

# Settings file
SETTINGS_FILE = "settings.json"

def load_settings():
    global global_volume, global_music_volume
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r') as f:
                data = json.load(f)
                global_volume = data.get('volume', 0.5)
                global_music_volume = data.get('music_volume', 0.7)
        except:
            pass

def save_settings():
    data = {
        'volume': global_volume,
        'music_volume': global_music_volume
    }
    try:
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(data, f)
    except:
        pass

# Load settings on import
load_settings()

def show_settings(okno, w, h):
    # --- РЕАЛЬНЫЙ FULLSCREEN (НАТИВНЫЙ) ---
    screen = okno
    REAL_W, REAL_H = w, h
    native_w, native_h = REAL_W, REAL_H
    pygame.display.set_caption("Настройки")
    clock = pygame.time.Clock()

    # --- ВИРТУАЛЬНОЕ РАЗРЕШЕНИЕ ---
    BASE_W, BASE_H = 1920, 1080
    scene = pygame.Surface((BASE_W, BASE_H))

    FPS = 60

    WHITE = (255,255,255)
    YELLOW = (255,255,100)
    GREEN = (100,255,100)
    DARK_BG = (20,20,20)
    SLIDER_BG = (60,60,60)
    SLIDER_COLOR = (255,255,255)

    try:
        font = pygame.font.Font("assets/font.ttf", 40)
    except:
        font = pygame.font.SysFont(None, 40)

    def load_background():
        try:
            img = pygame.image.load("assets/background_settings.jpg").convert()
            return pygame.transform.scale(img, (BASE_W, BASE_H))
        except:
            surf = pygame.Surface((BASE_W, BASE_H))
            surf.fill(DARK_BG)
            return surf

    bg = load_background()

    tabs = ["ЗВУК"]
    current_tab = 0

    volume = 0.5
    music_volume = 0.7
    drag_vol = False
    drag_music = False

    # Apply initial volumes
    pygame.mixer.music.set_volume(music_volume)

    def draw_text(text, x, y, color):
        surf = font.render(text, True, color)
        rect = surf.get_rect(topleft=(x, y))
        scene.blit(surf, rect)
        return rect

    fade = pygame.Surface((BASE_W, BASE_H))
    fade.fill((0,0,0))
    fade_alpha = 255

    running = True
    while running:
        sx = REAL_W / BASE_W
        sy = REAL_H / BASE_H

        mx, my = pygame.mouse.get_pos()
        mx /= sx
        my /= sy

        click = False

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return  # Return to menu
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                click = True
            if e.type == pygame.MOUSEBUTTONUP:
                drag_vol = False
                drag_music = False

        scene.blit(bg, (0,0))

        x0, y0 = 100, 60
        for i, t in enumerate(tabs):
            c = YELLOW if i == current_tab else WHITE
            r = draw_text(t, x0 + i*200, y0, c)
            if click and r.collidepoint(mx,my):
                ui_buttonclick.play()
                current_tab = i

        cx, cy = 100, 150

        if current_tab == 0:
            draw_text("ГРОМКОСТЬ", cx, cy, GREEN)

            draw_text("Общая громкость", cx, cy+60, WHITE)
            pygame.draw.rect(scene, SLIDER_BG, (cx, cy+100, 300, 10))
            handle = pygame.Rect(cx + volume*300 - 10, cy+95, 20, 20)
            pygame.draw.rect(scene, SLIDER_COLOR, handle)
            if click and handle.collidepoint(mx,my):
                ui_buttonclick.play()
                drag_vol = True
            if drag_vol:
                volume = max(0, min(1, (mx - cx) / 300))
                global_volume = volume
                save_settings()

            draw_text("Громкость музыки", cx, cy+160, WHITE)
            pygame.draw.rect(scene, SLIDER_BG, (cx, cy+200, 300, 10))
            handle2 = pygame.Rect(cx + music_volume*300 - 10, cy+195, 20, 20)
            pygame.draw.rect(scene, SLIDER_COLOR, handle2)
            if click and handle2.collidepoint(mx,my):
                ui_buttonclick.play()
                drag_music = True
            if drag_music:
                music_volume = max(0, min(1, (mx - cx) / 300))
                global_music_volume = music_volume
                pygame.mixer.music.set_volume(music_volume)
                save_settings()

        if fade_alpha > 0:
            fade.set_alpha(fade_alpha)
            scene.blit(fade,(0,0))
            fade_alpha -= 6

        scaled = pygame.transform.scale(scene, (REAL_W, REAL_H))
        screen.blit(scaled,(0,0))
        pygame.display.flip()
        clock.tick(FPS)

    return
