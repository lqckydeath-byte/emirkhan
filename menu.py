import pygame, sys, os
import subprocess

pygame.init()
pygame.mixer.init()
info = pygame.display.Info()
w, h = info.current_w, info.current_h
okno = pygame.display.set_mode((w, h), pygame.FULLSCREEN)
pygame.display.set_caption("Razenhook")
clock = pygame.time.Clock()

WHITE, RED_HOVER = (255, 255, 255), (255, 80, 80)
FPS, ANIM_SPEED = 60, 50
LOGO_SIZE, FONT_SIZE = (500, 260), 100
GIF_TOP_OFFSET = 0
BG_DARK_BG_ALPHA, BG_DARK_GIF_ALPHA, DIVIDER_ALPHA = 150, 50, 150
DIVIDER_WIDTH = 470
MENU_BTN = ["БИТВА", "НАСТРОЙКИ", "УПРАВЛЕНИЕ"]

def load_frames(path, size, flip=False):
    files = sorted([f for f in os.listdir(path) if f.endswith(".png")],
                   key=lambda x: int(os.path.splitext(x)[0].split('-')[-1]))
    frames = []
    for f in files:
        img = pygame.image.load(os.path.join(path, f)).convert_alpha()
        img = pygame.transform.scale(img, size)
        if flip: img = pygame.transform.flip(img, True, False)
        frames.append(img)
    if not frames:
        fallback = pygame.Surface(size, pygame.SRCALPHA)
        frames.append(fallback)
    for img in frames: img.set_alpha(180)
    return frames

def draw_btn(text, x, y, mx, my, clicked, font):
    color = WHITE
    rect = font.render(text, True, WHITE).get_rect(topleft=(x, y))
    if rect.collidepoint(mx, my):
        color = RED_HOVER
        if clicked: x += 2; y += 2
    okno.blit(font.render(text, True, color), (x, y))
    return rect.collidepoint(mx, my) and clicked

try:
    bg_static = pygame.transform.scale(pygame.image.load("assets/bg.png").convert(), (w, h))
    logo = pygame.transform.scale(pygame.image.load("assets/logo.png").convert_alpha(), LOGO_SIZE)
    anim_width = w*2//3
    bg_frames = load_frames("assets/sf_portrait_frames", (anim_width, h), flip=True)
    fnt = pygame.font.Font("assets/font.ttf", FONT_SIZE)
except Exception as e:
    print(f"Ошибка при загрузке ассетов: {e}")
    sys.exit()

bg_dark_bg = pygame.Surface((w, h), pygame.SRCALPHA)
bg_dark_bg.fill((0,0,0,BG_DARK_BG_ALPHA))
bg_dark_gif = pygame.Surface((anim_width, h), pygame.SRCALPHA)
bg_dark_gif.fill((0,0,0,BG_DARK_GIF_ALPHA))
divider = pygame.Surface((DIVIDER_WIDTH, h), pygame.SRCALPHA)
divider.fill((0,0,0,DIVIDER_ALPHA))

current_frame, last_update = 0, pygame.time.get_ticks()
logo_x, logo_y = 100, 50

# INITIAL FADE-IN
initial_fade_time = 1000
initial_fade_start = pygame.time.get_ticks()
initial_fade_active = True

def main_menu():
    import settings
    settings.load_settings()  # Reload latest settings
    global current_frame, last_update
    
    # Load and play menu music
    pygame.mixer.music.load("assets/sounds/music/music_menu.wav")
    pygame.mixer.music.set_volume(settings.global_music_volume)
    pygame.mixer.music.play(-1)  # Loop indefinitely
    
    # Load UI sounds
    ui_buttonclick = pygame.mixer.Sound("assets/sounds/Ui_buttonclick.mp3.wav")
    ui_buttonclick.set_volume(settings.global_volume)
    
    run = True
    while run:
        mx, my = pygame.mouse.get_pos()
        click = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button==1:
                click = True

        now = pygame.time.get_ticks()
        if now - last_update > ANIM_SPEED:
            current_frame = (current_frame + 1) % len(bg_frames)
            last_update = now

        okno.blit(bg_static, (0,0))
        okno.blit(bg_dark_bg, (0,0))
        anim_x = w - bg_frames[current_frame].get_width()
        okno.blit(divider, (anim_x - DIVIDER_WIDTH//2, 0))
        okno.blit(bg_frames[current_frame], (anim_x, GIF_TOP_OFFSET))
        okno.blit(bg_dark_gif, (anim_x, GIF_TOP_OFFSET))
        okno.blit(logo, (logo_x, logo_y))

        start_y = logo_y + LOGO_SIZE[1] + 40
        for i, txt in enumerate(MENU_BTN):
            btn_y = start_y + i*(FONT_SIZE+20)
            if draw_btn(txt, logo_x, btn_y, mx, my, click, fnt):
                ui_buttonclick.set_volume(settings.global_volume)
                ui_buttonclick.play()
                if txt == "БИТВА":
                    # Fade out
                    fade_out_time = 500
                    fade_start = pygame.time.get_ticks()
                    fade_surf = pygame.Surface((w, h), pygame.SRCALPHA)
                    while True:
                        now = pygame.time.get_ticks()
                        alpha = min(255, int((now - fade_start) / fade_out_time * 255))
                        fade_surf.fill((0,0,0,alpha))
                        okno.blit(fade_surf, (0,0))
                        pygame.display.update()
                        if alpha >= 255:
                            break
                    pygame.mixer.music.stop()
                    import pick_characters
                    pick_characters.start_pick(okno, w, h)
                elif txt == "НАСТРОЙКИ":
                    import settings
                    settings.show_settings(okno, w, h)
                elif txt == "УПРАВЛЕНИЕ":
                    import control
                    control.show_control(okno, w, h)

        if draw_btn("ВЫХОД", logo_x, h-FONT_SIZE-50, mx, my, click, fnt):
            ui_buttonclick.set_volume(settings.global_volume)
            ui_buttonclick.play()
            pygame.quit()
            sys.exit()

        pygame.display.update()
        clock.tick(FPS)

if __name__ == "__main__":
    main_menu()
