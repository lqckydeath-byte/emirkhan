import pygame
import sys
import os
import math
import random
import db

pygame.init()
pygame.mixer.init()


w, h = 1920, 1080
okno = pygame.display.set_mode((w, h))
clock = pygame.time.Clock()

pause_img = pygame.image.load("assets/pause.png").convert_alpha()
paused = False
last_pause_time = 0
pause_cooldown = 15000
cooldown_message = ""
cooldown_message_time = 0
try:
    font = pygame.font.Font("assets/font.ttf", 60)
except:
    font = pygame.font.SysFont(None, 60)

bg = pygame.image.load("assets/fightbg1.png").convert()

def load_list(paths, scale=1.0):
    out = []
    for p in paths:
        img = pygame.image.load(p).convert_alpha()
        if scale != 1.0:
            w1, h1 = img.get_size()
            img = pygame.transform.scale(img, (int(w1*scale), int(h1*scale)))
        out.append(img)
    return out

def load_character_animations(char_name):
    base_path = "assets/characters/"
    if char_name == "shadowfiend":
        walk = load_list([
            base_path + "shadowfiend\\sf_walk1.png",
            base_path + "shadowfiend\\sf_walk2.png",
            base_path + "shadowfiend\\sf_walk3.png",
            base_path + "shadowfiend\\sf_walk4.png",
            base_path + "shadowfiend\\sf_walk5.png"
        ])

        idle = load_list([
            base_path + "shadowfiend\\sf_idle.png",
            base_path + "shadowfiend\\sf_idle1.png",
            base_path + "shadowfiend\\sf_idle2.png"
        ])

        jump = load_list([
            base_path + "shadowfiend\\sf_jump1.png",
            base_path + "shadowfiend\\sf_jump2.png"
        ])

        fall = load_list([
            base_path + "shadowfiend\\sf_jumpfall1.png",
            base_path + "shadowfiend\\sf_jumpfall2.png"
        ])

        attack = load_list([
            base_path + "shadowfiend\\sf_attack1.png",
            base_path + "shadowfiend\\sf_attack2.png",
            base_path + "shadowfiend\\sf_attack3.png",
            base_path + "shadowfiend\\sf_attack4.png"
        ])

        raze_char_anim = load_list([
            base_path + "shadowfiend\\sf_raze1.png",
            base_path + "shadowfiend\\sf_raze2.png",
            base_path + "shadowfiend\\sf_raze3.png",
            base_path + "shadowfiend\\sf_raze4.png",
            base_path + "shadowfiend\\sf_raze5.png"
        ])

        coil_vfx = load_list([
            base_path + "shadowfiend\\coil1.png",
            base_path + "shadowfiend\\coil2.png",
            base_path + "shadowfiend\\coil3.png",
            base_path + "shadowfiend\\coil4.png",
            base_path + "shadowfiend\\coil5.png"
        ], scale=0.8)

        ult_coil_vfx = load_list([
            base_path + "shadowfiend\\ultcoil1.png",
            base_path + "shadowfiend\\ultcoil2.png",
            base_path + "shadowfiend\\ultcoil3.png",
            base_path + "shadowfiend\\ultcoil4.png",
            base_path + "shadowfiend\\ultcoil5.png"
        ], scale=0.8) 

        ult_anim = load_list([
            base_path + "shadowfiend\\sf_ult1.png",
            base_path + "shadowfiend\\sf_ult2.png",
            base_path + "shadowfiend\\sf_ult3.png",
            base_path + "shadowfiend\\sf_ult4.png",
            base_path + "shadowfiend\\sf_ult5.png",
            base_path + "shadowfiend\\sf_ult6.png",
            base_path + "shadowfiend\\sf_ult7.png",
            base_path + "shadowfiend\\sf_ult8.png",
            base_path + "shadowfiend\\sf_ult9.png",
            base_path + "shadowfiend\\sf_ult10.png"
        ])

        death = load_list([
            base_path + "shadowfiend\\sf_death1.png",
            base_path + "shadowfiend\\sf_death2.png",
            base_path + "shadowfiend\\sf_death3.png",
            base_path + "shadowfiend\\sf_death4.png",
            base_path + "shadowfiend\\sf_death5.png",
            base_path + "shadowfiend\\sf_death6.png",
            base_path + "shadowfiend\\sf_death7.png",
            base_path + "shadowfiend\\sf_death8.png"
        ])

    else:
        # For other characters, use shadowfiend as placeholder
        return load_character_animations("shadowfiend")
    
    # Load sounds for shadowfiend (assuming same for pudge for now)
    sound_base_path = "assets/sounds/shadowfiend/"
    sf_coil_sounds = [
        pygame.mixer.Sound(sound_base_path + "sf_coil1.wav"),
        pygame.mixer.Sound(sound_base_path + "sf_coil2.wav"),
        pygame.mixer.Sound(sound_base_path + "sf_coil3.wav")
    ]
    sf_hit_sound = pygame.mixer.Sound(sound_base_path + "sf_hit.wav")
    sf_ult_sound = pygame.mixer.Sound(sound_base_path + "sf_ult.wav")
    sf_death_sound = pygame.mixer.Sound(sound_base_path + "sf_death.wav")
    
    return walk, idle, jump, fall, attack, raze_char_anim, coil_vfx, ult_coil_vfx, ult_anim, death, sf_coil_sounds, sf_hit_sound, sf_ult_sound, sf_death_sound


def start_game(player1_char, player2_char):
    global walk, idle, jump, fall, attack, raze_char_anim, coil_vfx, ult_coil_vfx, ult_anim, death
    global p2_walk, p2_idle, p2_jump, p2_fall, p2_attack, p2_raze_char_anim, p2_coil_vfx, p2_ult_coil_vfx, p2_ult_anim, p2_death
    global paused, last_pause_time, pause_cooldown, cooldown_message, cooldown_message_time
    
    char1 = "shadowfiend"
    char2 = "shadowfiend"
    
    walk, idle, jump, fall, attack, raze_char_anim, coil_vfx, ult_coil_vfx, ult_anim, death, sf_coil_sounds, sf_hit_sound, sf_ult_sound, sf_death_sound = load_character_animations(char1)
    p2_walk, p2_idle, p2_jump, p2_fall, p2_attack, p2_raze_char_anim, p2_coil_vfx, p2_ult_coil_vfx, p2_ult_anim, p2_death, p2_sf_coil_sounds, p2_sf_hit_sound, p2_sf_ult_sound, p2_sf_death_sound = load_character_animations(char2)
    
    # Load replica sounds based on player
    sound_base_path = "assets/sounds/shadowfiend/"
    if player1_char == "shadowfiend":
        sf_replica_death = pygame.mixer.Sound(sound_base_path + "sf1_replica_death.wav")
        sf_replica_kill = pygame.mixer.Sound(sound_base_path + "sf1_replica_kill.wav")
        sf_replica_win = pygame.mixer.Sound(sound_base_path + "sf1_replica_win.wav")
    else:
        sf_replica_death = pygame.mixer.Sound(sound_base_path + "sf2_replica_death.wav")
        sf_replica_kill = pygame.mixer.Sound(sound_base_path + "sf2_replica_kill.wav")
        sf_replica_win = pygame.mixer.Sound(sound_base_path + "sf2_replica_win.wav")
    
    # Load UI sounds
    ui_deny_cooldown = pygame.mixer.Sound("assets/sounds/Ui_deny_cooldown.mp3.wav")
    firstblood_sound = pygame.mixer.Sound("assets/sounds/firstblood.wav")
    doublekill_sound = pygame.mixer.Sound("assets/sounds/doublekill.wav")
    
    # Load and play battle music
    pygame.mixer.music.load("assets/sounds/music/music_battle.wav")
    pygame.mixer.music.play(-1)  # Loop indefinitely

    # ------------------------
    # player
    x = 300
    y = h - 127 - walk[0].get_height()
    speed_y = 0
    gravity = 1
    on_ground = True
    frame = 0.0
    direction = 1
    anim_speed = 0.15
    current_anim = idle
    prev_anim = current_anim

    attacking = False
    attack_frame = 0.0
    attack_speed = 0.25
    attack_cooldown = 600
    last_attack_time = 0

    raze_active = False
    raze_frame = 0.0
    raze_speed = 0.2
    raze_distance = 0
    raze_cooldown = 900
    last_raze_time = 0
    raze_base_damage = 1
    raze_multiplier = 1.05
    raze_hits = 0

    ult_active = False
    ult_frame = 0.0
    ult_speed = 0.25
    ult_cooldown = 6000
    last_ult_time = 0

    requiem_casting = False
    requiem_schedule = []
    active_raze = []
    requiem_shots_total = 10
    requiem_spacing = 250
    requiem_interval = 160
    requiem_start_time = 0

    # Sound flags
    attack_sound_played = False
    raze_sound_played = False
    win_sound_timer = 0

    # Rounds
    round_num = 1
    player1_kills = 0
    player2_kills = 0
    round_text = f"Раунд {round_num}"
    round_text_timer = 180
    countdown_timer = 180
    win_text = ""
    win_text_timer = 0
    # Match timing and DB flag
    match_start_ticks = pygame.time.get_ticks()
    battle_logged = False

    def display_name_from_internal(internal):
        # Return names matching typical DB entries (English)
        if internal == "shadowfiend":
            return "Nevermore"
        if internal.lower() in ("pudge", "пудж"):
            return "Pudge"
        if internal.lower() in ("kunkka", "kunnka", "кункка", "Кункка"):
            return "Kunkka"
        return internal

    # ------------------------
    # player2 as shadowfiend (physics only)
    player2 = {
        "x": 1300,
        "y": h - 127 - p2_walk[0].get_height(),
    "w": p2_walk[0].get_width(),
    "h": p2_walk[0].get_height(),
    "speed_y": 0,
    "on_ground": True,
    "max_hp": 100,
    "hp": 100,
    "anim": p2_idle,
    "frame": 0.0,
    "direction": 1,
    "hitstun_timer": 0,
    "dead": False,
    "death_frame": 0.0

    }

    # Player2 control variables
    player2_attacking = False
    player2_attack_frame = 0.0
    player2_attack_speed = 0.2
    player2_move_speed = 5

    player2_raze_active = False
    player2_raze_frame = 0.0
    player2_raze_speed = 0.2
    player2_raze_distance = 0
    player2_raze_cooldown = 900
    player2_last_raze_time = 0
    player2_raze_base_damage = 1
    player2_raze_multiplier = 1.05
    player2_raze_hits = 0

    player2_ult_active = False
    player2_ult_frame = 0.0
    player2_ult_speed = 0.25
    player2_ult_cooldown = 6000
    player2_last_ult_time = 0

    player2_requiem_casting = False
    player2_requiem_schedule = []
    player2_active_raze = []
    player2_requiem_shots_total = 10
    player2_requiem_spacing = 250
    player2_requiem_interval = 160
    player2_requiem_start_time = 0

    player2_last_attack_time = 0
    player2_attack_cooldown = 600

    # Sound flags for player2
    player2_attack_sound_played = False
    player2_raze_sound_played = False
    player2_win_sound_timer = 0

    player_max_hp = 100
    player_hp = player_max_hp
    player_dead = False

    # HP bars
    player_hp_pos = (50,50)
    player_hp_size = (400,40)
    enemy_hp_pos = (w-450,50)
    enemy_hp_size = (400,40)

    # ------------------------
    # FEEL EFFECTS

    shake_time = 0
    shake_strength = 8

    enemy_flash_timer = 0
    enemy_flash_duration = 8

    def draw_hp_bar(pos,size,hp,max_hp):
        pygame.draw.rect(okno,(0,0,0),(*pos,size[0],size[1]))
        inner=4
        inner_w = int((size[0]-inner*2) * hp / max_hp)
        pygame.draw.rect(okno,(255,0,0),(pos[0]+inner,pos[1]+inner,inner_w,size[1]-inner*2))

    def schedule_requiem(center_x, center_y, count, spacing, interval, start_time):
        res=[]
        half = count//2
        t = start_time
        for i in range(1, half+1):
            left_x = center_x - i*spacing
            right_x = center_x + i*spacing
            res.append((t, left_x, center_y))
            res.append((t, right_x, center_y))
            t += interval
        if count % 2 == 1:
            res.append((t, center_x, center_y))
        res.sort(key=lambda x: x[0])
        return res

    # ------------------------
    run = True
    prepare_exit = False
    while run:
        now = pygame.time.get_ticks()
        if countdown_timer > 0:
            countdown_timer -= 1
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                run = False
            if e.type == pygame.KEYDOWN and e.key == pygame.K_F9:
                if paused:
                    paused = False
                else:
                    current_time = pygame.time.get_ticks()
                    if current_time - last_pause_time >= pause_cooldown:
                        paused = True
                        last_pause_time = current_time
                    else:
                        remaining = (pause_cooldown - (current_time - last_pause_time)) // 1000
                        if remaining > 0:
                            cooldown_message = f"Паузу можно поставить через {remaining} секунд"
                            cooldown_message_time = current_time

            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_j and not attacking and not raze_active and not ult_active and not requiem_casting:
                    if now - last_attack_time > attack_cooldown:
                        attacking = True
                        attack_frame = 0.0
                        last_attack_time = now
                        attack_sound_played = False
                    else:
                        ui_deny_cooldown.play()
                elif e.key == pygame.K_k and not attacking and not ult_active and not requiem_casting and on_ground:
                    if now - last_raze_time > raze_cooldown:
                        raze_active = True; raze_frame = 0.0; raze_distance = 350; last_raze_time = now
                        raze_sound_played = False
                    else:
                        ui_deny_cooldown.play()
                elif e.key == pygame.K_l and not attacking and not ult_active and not requiem_casting and on_ground:
                    if now - last_raze_time > raze_cooldown:
                        raze_active = True; raze_frame = 0.0; raze_distance = 600; last_raze_time = now
                        raze_sound_played = False
                    else:
                        ui_deny_cooldown.play()
                elif e.key == pygame.K_i and not attacking and not ult_active and not requiem_casting and on_ground:
                    if now - last_raze_time > raze_cooldown:
                        raze_active = True; raze_frame = 0.0; raze_distance = 750; last_raze_time = now
                        raze_sound_played = False
                    else:
                        ui_deny_cooldown.play()
                elif e.key == pygame.K_o and not ult_active and not requiem_casting and on_ground:
                    if now - last_ult_time > ult_cooldown:
                        ult_active = True
                        ult_frame = 0.0
                        last_ult_time = now
                        sf_ult_sound.play()
                    else:
                        ui_deny_cooldown.play()
                # Player2 controls
                elif e.key == pygame.K_KP1 and not player2_attacking and not player2_raze_active and not player2_ult_active and not player2_requiem_casting:
                    if now - player2_last_attack_time > attack_cooldown:
                        player2_attacking = True
                        player2_attack_frame = 0.0
                        player2_last_attack_time = now
                        player2_attack_sound_played = False
                    else:
                        ui_deny_cooldown.play()
                elif e.key == pygame.K_KP4 and not player2_attacking and not player2_ult_active and not player2_requiem_casting and player2["on_ground"]:
                    if now - player2_last_raze_time > player2_raze_cooldown:
                        player2_raze_active = True; player2_raze_frame = 0.0; player2_raze_distance = 350; player2_last_raze_time = now
                        player2_raze_sound_played = False
                    else:
                        ui_deny_cooldown.play()
                elif e.key == pygame.K_KP5 and not player2_attacking and not player2_ult_active and not player2_requiem_casting and player2["on_ground"]:
                    if now - player2_last_raze_time > player2_raze_cooldown:
                        player2_raze_active = True; player2_raze_frame = 0.0; player2_raze_distance = 600; player2_last_raze_time = now
                        player2_raze_sound_played = False
                    else:
                        ui_deny_cooldown.play()
                elif e.key == pygame.K_KP6 and not player2_attacking and not player2_ult_active and not player2_requiem_casting and player2["on_ground"]:
                    if now - player2_last_raze_time > player2_raze_cooldown:
                        player2_raze_active = True; player2_raze_frame = 0.0; player2_raze_distance = 750; player2_last_raze_time = now
                        player2_raze_sound_played = False
                    else:
                        ui_deny_cooldown.play()
                elif e.key == pygame.K_KP7 and not player2_ult_active and not player2_requiem_casting and player2["on_ground"]:
                    if now - player2_last_ult_time > player2_ult_cooldown:
                        player2_ult_active = True
                        player2_ult_frame = 0.0
                        player2_last_ult_time = now
                        sf_ult_sound.play()
                    else:
                        ui_deny_cooldown.play()

        keys = pygame.key.get_pressed()
        moving = False
        control_locked = attacking or raze_active or ult_active or requiem_casting

        player2_moving = False
        player2_control_locked = player2_attacking or player2_raze_active or player2_ult_active or player2_requiem_casting

        if not paused and countdown_timer == 0 and win_text_timer == 0:
            if not control_locked:
                if keys[pygame.K_d]:
                    x += 5
                    moving = True
                    direction = 1
                if keys[pygame.K_a]:
                    x -= 5
                    moving = True
                    direction = -1
                if keys[pygame.K_w] and on_ground:
                    speed_y = -20
                    on_ground = False

            if not player2_control_locked:
                if keys[pygame.K_RIGHT]:
                    player2["x"] += player2_move_speed
                    player2_moving = True
                    player2["direction"] = 1
                if keys[pygame.K_LEFT]:
                    player2["x"] -= player2_move_speed
                    player2_moving = True
                    player2["direction"] = -1
                if keys[pygame.K_UP] and player2["on_ground"]:
                    player2["speed_y"] = -20
                    player2["on_ground"] = False

            # ------------------------
            # Player gravity
            y += speed_y
            speed_y += gravity
            ground_y = h - 127 - walk[0].get_height()
            if y >= ground_y:
                y = ground_y
                speed_y = 0
                on_ground = True
            if x < 0: x = 0
            if x + walk[0].get_width() > w: x = w - walk[0].get_width()

            # Enemy gravity
            player2["y"] += player2["speed_y"]
            player2["speed_y"] += gravity
            if player2["y"] >= h - 127 - player2["h"]:
                player2["y"] = h - 127 - player2["h"]
                player2["speed_y"] = 0
                player2["on_ground"] = True
            player2_rect = pygame.Rect(player2["x"], player2["y"], player2["w"], player2["h"])

            # Attack hitbox for player1
            attack_rect = None
            if attacking:
                aw, ah = 200, 80
                ay = y + 200
                ax = x + 120 if direction == 1 else x - 120 - aw
                attack_rect = pygame.Rect(ax, ay, aw, ah)
            if attacking and attack_rect and attack_rect.colliderect(player2_rect):
                if int(attack_frame) == 2:
                    player2["hp"] -= 1
                    player2["hp"] = max(0, player2["hp"])
                    enemy_flash_timer = enemy_flash_duration
                    player2["hitstun_timer"] = 15

            # Attack hitbox for player2
            player2_attack_rect = None
            if player2_attacking:
                aw, ah = 200, 80
                ay = player2["y"] + 200
                ax = player2["x"] + 120 if player2["direction"] == 1 else player2["x"] - 120 - aw
                player2_attack_rect = pygame.Rect(ax, ay, aw, ah)
            player1_rect = pygame.Rect(x, y, walk[0].get_width(), walk[0].get_height())
            if player2_attacking and player2_attack_rect and player2_attack_rect.colliderect(player1_rect):
                if int(player2_attack_frame) == 2:
                    player_hp -= 1
                    player_hp = max(0, player_hp)
                    enemy_flash_timer = enemy_flash_duration
                    # No hitstun for player1 yet
            if player_hp <= 0 and not player_dead:
                player_dead = True
                player2_kills += 1
                if player2_kills == 2:
                    sf_replica_kill.play()
                    sf_replica_win.play()
                    win_text = "Победил игрок 2"
                    win_text_timer = 180
                    win_sound_timer = win_text_timer
                    pygame.mixer.music.load("assets/sounds/music/music_2win.wav")
                    pygame.mixer.music.play()
                    # Log battle to DB once
                    if not battle_logged:
                        try:
                            char1 = display_name_from_internal(player1_char)
                            char2 = display_name_from_internal(player2_char)
                            winner = char2
                            duration = int((pygame.time.get_ticks() - match_start_ticks) / 1000)
                            bid = db.log_battle(char1, char2, winner, duration)
                            if not bid:
                                print(f"[DB] log_battle returned None for {char1},{char2},{winner},{duration}")
                            else:
                                print(f"[DB] battle logged id={bid}")
                        except Exception as e:
                            print("[DB] log_battle exception:", e)
                        battle_logged = True
                elif round_num < 4:
                    # Respawn both
                    player_hp = 100
                    x = 300
                    y = h - 127 - walk[0].get_height()
                    speed_y = 0
                    on_ground = True
                    direction = 1
                    # Reset cooldowns
                    last_attack_time = 0
                    last_raze_time = 0
                    last_ult_time = 0
                    raze_hits = 0
                    # Reset animations
                    attacking = False
                    raze_active = False
                    ult_active = False
                    requiem_casting = False
                    attack_sound_played = False
                    raze_sound_played = False
                    player_dead = False
                    # Respawn player2
                    player2["hp"] = 100
                    player2["x"] = 1300
                    player2["y"] = h - 127 - player2["h"]
                    player2["speed_y"] = 0
                    player2["on_ground"] = True
                    player2["dead"] = False
                    player2["death_frame"] = 0.0
                    player2["hitstun_timer"] = 0
                    round_num += 1
                    round_text = f"Раунд {round_num}"
                    countdown_timer = 180
                else:
                    pass
            if player2["hp"] <= 0 and not player2["dead"]:
                player2["dead"] = True
                player2["death_frame"] = 0.0
                player1_kills += 1
                if player1_kills == 2:
                    sf_replica_kill.play()
                    sf_replica_win.play()
                    win_sound_timer = 180
                    win_text = "Победил игрок 1"
                    win_text_timer = 180
                    pygame.mixer.music.load("assets/sounds/music/music_1win.wav")
                    pygame.mixer.music.play()
                    # Log battle to DB once
                    if not battle_logged:
                        try:
                            char1 = display_name_from_internal(player1_char)
                            char2 = display_name_from_internal(player2_char)
                            winner = char1
                            duration = int((pygame.time.get_ticks() - match_start_ticks) / 1000)
                            bid = db.log_battle(char1, char2, winner, duration)
                            if not bid:
                                print(f"[DB] log_battle returned None for {char1},{char2},{winner},{duration}")
                            else:
                                print(f"[DB] battle logged id={bid}")
                        except Exception as e:
                            print("[DB] log_battle exception:", e)
                        battle_logged = True
                elif round_num < 4:
                    # Respawn
                    player2["hp"] = 100
                    player2["x"] = 1300
                    player2["y"] = h - 127 - player2["h"]
                    player2["speed_y"] = 0
                    player2["on_ground"] = True
                    player2["dead"] = False
                    player2["death_frame"] = 0.0
                    player2["hitstun_timer"] = 0
                    # Reset player1
                    x = 300
                    y = h - 127 - walk[0].get_height()
                    speed_y = 0
                    on_ground = True
                    direction = 1
                    # Reset cooldowns
                    last_attack_time = 0
                    last_raze_time = 0
                    last_ult_time = 0
                    raze_hits = 0
                    # Reset animations
                    attacking = False
                    raze_active = False
                    ult_active = False
                    requiem_casting = False
                    attack_sound_played = False
                    raze_sound_played = False
                    round_num += 1
                    round_text = f"Раунд {round_num}"
                    countdown_timer = 180
                else:
                    # If round 4 and kills not 2, but since kills incremented, should be 2
                    pass



            # Обычный raze for player1
            if raze_active and int(raze_frame) == 2:
                rz_x = x + walk[0].get_width()//2 + direction*raze_distance
                rz_y = y + 130
                hitbox = pygame.Rect(int(rz_x)-100,int(rz_y)-100,200,200)
                if hitbox.colliderect(player2_rect):
                    current_stack = raze_hits
                    dmg = int(raze_base_damage * (raze_multiplier ** current_stack))
                    player2["hp"] -= dmg
                    raze_hits += 1
                    player2["hp"] = max(0, player2["hp"])
                    enemy_flash_timer = enemy_flash_duration
                    player2["hitstun_timer"] = 15

            # Обычный raze for player2
            if player2_raze_active and int(player2_raze_frame) == 2:
                rz_x = player2["x"] + player2["w"]//2 + player2["direction"]*player2_raze_distance
                rz_y = player2["y"] + 130
                hitbox = pygame.Rect(int(rz_x)-100,int(rz_y)-100,200,200)
                if hitbox.colliderect(player1_rect):
                    current_stack = player2_raze_hits
                    dmg = int(player2_raze_base_damage * (player2_raze_multiplier ** current_stack))
                    player_hp -= dmg
                    player2_raze_hits += 1
                    player_hp = max(0, player_hp)
                    enemy_flash_timer = enemy_flash_duration
                    # No hitstun for player1
            if player_hp <= 0 and not player_dead:
                player_dead = True
                player2_kills += 1
                if player2_kills == 2:
                    sf_replica_kill.play()
                    sf_replica_win.play()
                    win_text = "Победил игрок 2"
                    win_text_timer = 180
                    win_sound_timer = win_text_timer
                    pygame.mixer.music.load("assets/sounds/music/music_2win.wav")
                    pygame.mixer.music.play()
                elif round_num < 4:
                    # Respawn both
                    player_hp = 100
                    x = 300
                    y = h - 127 - walk[0].get_height()
                    speed_y = 0
                    on_ground = True
                    direction = 1
                    # Reset cooldowns
                    last_attack_time = 0
                    last_raze_time = 0
                    last_ult_time = 0
                    raze_hits = 0
                    # Reset animations
                    attacking = False
                    raze_active = False
                    ult_active = False
                    requiem_casting = False
                    attack_sound_played = False
                    raze_sound_played = False
                    player_dead = False
                    # Respawn player2
                    player2["hp"] = 100
                    player2["x"] = 1300
                    player2["y"] = h - 127 - player2["h"]
                    player2["speed_y"] = 0
                    player2["on_ground"] = True
                    player2["dead"] = False
                    player2["death_frame"] = 0.0
                    player2["hitstun_timer"] = 0
                    round_num += 1
                    round_text = f"Раунд {round_num}"
                    countdown_timer = 180
                else:
                    pass
            if player2["hp"] <= 0 and not player2["dead"]:
                player2["dead"] = True
                player2["death_frame"] = 0.0
                player1_kills += 1
                if player1_kills == 2:
                    sf_replica_kill.play()
                    sf_replica_win.play()
                    win_sound_timer = 180
                    win_text = "Победил игрок 1"
                    win_text_timer = 180
                    pygame.mixer.music.load("assets/sounds/music/music_1win.wav")
                    pygame.mixer.music.play()
                elif round_num < 4:
                    # Respawn
                    player2["hp"] = 100
                    player2["x"] = 1300
                    player2["y"] = h - 127 - player2["h"]
                    player2["speed_y"] = 0
                    player2["on_ground"] = True
                    player2["dead"] = False
                    player2["death_frame"] = 0.0
                    player2["hitstun_timer"] = 0
                    # Reset player1
                    x = 300
                    y = h - 127 - walk[0].get_height()
                    speed_y = 0
                    on_ground = True
                    direction = 1
                    # Reset cooldowns
                    last_attack_time = 0
                    last_raze_time = 0
                    last_ult_time = 0
                    raze_hits = 0
                    # Reset animations
                    attacking = False
                    raze_active = False
                    ult_active = False
                    requiem_casting = False
                    attack_sound_played = False
                    raze_sound_played = False
                    round_num += 1
                    round_text = f"Раунд {round_num}"
                    countdown_timer = 180
                else:
                    # If round 4 and kills not 2, but since kills incremented, should be 2
                    pass



            # ------------------------
            # Animation updates
            if attacking:
                current_anim = attack
            elif ult_active:
                current_anim = ult_anim
            elif raze_active:
                current_anim = raze_char_anim
            else:
                current_anim = walk if moving else idle if on_ground else jump if speed_y < 0 else fall
            if current_anim != prev_anim:
                frame = 0.0
                prev_anim = current_anim
            if attacking:
                attack_frame += attack_speed
                if int(attack_frame) == 2 and not attack_sound_played:
                    sf_hit_sound.play()
                    attack_sound_played = True
                if attack_frame >= len(attack):
                    attacking = False
                    attack_frame = 0.0
            if raze_active:
                raze_frame += raze_speed
                if int(raze_frame) == 2 and not raze_sound_played:
                    random.choice(sf_coil_sounds).play()
                    raze_sound_played = True
                if raze_frame >= len(raze_char_anim):
                    raze_active = False
                    raze_frame = 0.0

            if ult_active:
                ult_frame += ult_speed
                if ult_frame >= len(ult_anim):
                    ult_active = False
                    ult_frame = 0.0
                    center_x = x + walk[0].get_width()//2
                    center_y = y + 130  # совпадает с обычным coil
                    now_t = now + 120
                    half = requiem_shots_total // 2
                    schedule = []
                    for i in range(1, half+1):
                        offset = i * requiem_spacing
                        schedule.append((now_t + (i-1)*requiem_interval, center_x - offset, center_y))
                        schedule.append((now_t + (i-1)*requiem_interval, center_x + offset, center_y))
                    if requiem_shots_total % 2 == 1:
                        schedule.append((now_t + half*requiem_interval, center_x, center_y))
                    schedule.sort(key=lambda x: x[0])
                    requiem_schedule = schedule
                    requiem_casting = True
                    requiem_start_time = now_t

            # Player2 animation
            if player2["dead"]:
                player2["death_frame"] += 0.15
                if player2["death_frame"] >= len(death):
                    player2["death_frame"] = len(death) - 1
            else:
                if player2["hitstun_timer"] <= 0:
                    player2["frame"] += 0.1
                else:
                    player2["hitstun_timer"] -= 1
                if player2["frame"] >= len(player2["anim"]):
                    player2["frame"] = 0.0

            # Player2 animations
            player2_current_anim = p2_walk if player2_moving else p2_idle if player2["on_ground"] else p2_jump if player2["speed_y"] < 0 else p2_fall
            if player2_current_anim != player2["anim"]:
                player2["frame"] = 0.0
                player2["anim"] = player2_current_anim
            if player2_attacking:
                player2_attack_frame += player2_attack_speed
                if int(player2_attack_frame) == 2 and not player2_attack_sound_played:
                    sf_hit_sound.play()
                    player2_attack_sound_played = True
                if player2_attack_frame >= len(p2_attack):
                    player2_attacking = False
                    player2_attack_frame = 0.0
            if player2_raze_active:
                player2_raze_frame += player2_raze_speed
                if int(player2_raze_frame) == 2 and not player2_raze_sound_played:
                    random.choice(sf_coil_sounds).play()
                    player2_raze_sound_played = True
                if player2_raze_frame >= len(p2_raze_char_anim):
                    player2_raze_active = False
                    player2_raze_frame = 0.0

            if player2_ult_active:
                player2_ult_frame += player2_ult_speed
                if player2_ult_frame >= len(p2_ult_anim):
                    player2_ult_active = False
                    player2_ult_frame = 0.0
                    center_x = player2["x"] + player2["w"]//2
                    center_y = player2["y"] + 130
                    now_t = now + 120
                    half = player2_requiem_shots_total // 2
                    schedule = []
                    for i in range(1, half+1):
                        offset = i * player2_requiem_spacing
                        schedule.append((now_t + (i-1)*player2_requiem_interval, center_x - offset, center_y))
                        schedule.append((now_t + (i-1)*player2_requiem_interval, center_x + offset, center_y))
                    if player2_requiem_shots_total % 2 == 1:
                        schedule.append((now_t + half*player2_requiem_interval, center_x, center_y))
                    schedule.sort(key=lambda x: x[0])
                    player2_requiem_schedule = schedule
                    player2_requiem_casting = True
                    player2_requiem_start_time = now_t

            if requiem_casting:
                while requiem_schedule and now >= requiem_schedule[0][0]:
                    _t, sx, sy = requiem_schedule.pop(0)
                    inst = {"x": sx,"y": sy,"frame": 0.0,"speed":0.2,"damage_done":False}
                    active_raze.append(inst)
                if not requiem_schedule and not active_raze:
                    requiem_casting = False

            if player2_requiem_casting:
                while player2_requiem_schedule and now >= player2_requiem_schedule[0][0]:
                    _t, sx, sy = player2_requiem_schedule.pop(0)
                    inst = {"x": sx,"y": sy,"frame": 0.0,"speed":0.2,"damage_done":False}
                    player2_active_raze.append(inst)
                if not player2_requiem_schedule and not player2_active_raze:
                    player2_requiem_casting = False


            # Ult coil - урон + отталкивание for player1
            for inst in active_raze[:]:
                inst["frame"] += inst["speed"]
                idx = int(inst["frame"])
                if idx == 2 and not inst["damage_done"]:
                    hitbox = pygame.Rect(int(inst["x"])-100,int(inst["y"])-100,200,200)
                    if hitbox.colliderect(player2_rect):
                        current_stack = raze_hits
                        dmg = int(raze_base_damage * (raze_multiplier ** current_stack))
                        player2["hp"] -= dmg
                        player2["hp"] = max(0, player2["hp"])
                        enemy_flash_timer = enemy_flash_duration
                        player2["hitstun_timer"] = 15
                        shake_time = 12
                        push_x = 120
                        push_y = -7
                        if player2["x"] < x:
                            player2["x"] -= push_x
                        else:
                            player2["x"] += push_x
                        player2["speed_y"] = push_y
                        player2["x"] = max(0, min(w - player2["w"], player2["x"]))
                        raze_hits += 1
                    inst["damage_done"] = True
                if inst["frame"] >= len(coil_vfx):
                    active_raze.remove(inst)

            # Ult coil for player2
            for inst in player2_active_raze[:]:
                inst["frame"] += inst["speed"]
                idx = int(inst["frame"])
                if idx == 2 and not inst["damage_done"]:
                    hitbox = pygame.Rect(int(inst["x"])-100,int(inst["y"])-100,200,200)
                    if hitbox.colliderect(player1_rect):
                        current_stack = player2_raze_hits
                        dmg = int(player2_raze_base_damage * (player2_raze_multiplier ** current_stack))
                        player_hp -= dmg
                        player_hp = max(0, player_hp)
                        enemy_flash_timer = enemy_flash_duration
                        shake_time = 12
                        push_x = 120
                        push_y = -7
                        if x < player2["x"]:
                            x -= push_x
                        else:
                            x += push_x
                        speed_y = push_y
                        x = max(0, min(w - walk[0].get_width(), x))
                        player2_raze_hits += 1
                    inst["damage_done"] = True
                if inst["frame"] >= len(coil_vfx):
                    player2_active_raze.remove(inst)
            if player_hp <= 0 and not player_dead:
                player_dead = True
                player2_kills += 1
                if player2_kills == 2:
                    sf_replica_kill.play()
                    sf_replica_win.play()
                    win_text = "Победил игрок 2"
                    win_text_timer = 180
                    win_sound_timer = win_text_timer
                    pygame.mixer.music.load("assets/sounds/music/music_2win.wav")
                    pygame.mixer.music.play()
                elif round_num < 4:
                    # Respawn both
                    player_hp = 100
                    x = 300
                    y = h - 127 - walk[0].get_height()
                    speed_y = 0
                    on_ground = True
                    direction = 1
                    # Reset cooldowns
                    last_attack_time = 0
                    last_raze_time = 0
                    last_ult_time = 0
                    raze_hits = 0
                    # Reset animations
                    attacking = False
                    raze_active = False
                    ult_active = False
                    requiem_casting = False
                    attack_sound_played = False
                    raze_sound_played = False
                    player_dead = False
                    # Respawn player2
                    player2["hp"] = 100
                    player2["x"] = 1300
                    player2["y"] = h - 127 - player2["h"]
                    player2["speed_y"] = 0
                    player2["on_ground"] = True
                    player2["dead"] = False
                    player2["death_frame"] = 0.0
                    player2["hitstun_timer"] = 0
                    round_num += 1
                    round_text = f"Раунд {round_num}"
                    round_text_timer = 180
                    countdown_timer = 180
                else:
                    pass

            frame += anim_speed
            if frame >= len(current_anim):
                frame = 0.0

        # ------------------------
        cam_x = 0
        cam_y = 0
        if shake_time > 0:
            shake_time -= 0.5
            angle = shake_time * 0.2
            cam_x = int(shake_strength * math.sin(angle))
            cam_y = int(shake_strength * math.cos(angle))

        okno.blit(bg, (cam_x, cam_y))


        # рисуем player2 как shadowfiend
        if player2_ult_active:
            player2_sprite = p2_ult_anim[int(min(len(p2_ult_anim)-1, int(player2_ult_frame)))]
        elif player2_raze_active:
            player2_sprite = p2_raze_char_anim[int(min(len(p2_raze_char_anim)-1, int(player2_raze_frame)))]
        elif player2_attacking:
            player2_sprite = p2_attack[int(min(len(p2_attack)-1, int(player2_attack_frame)))]
        elif player2["dead"]:
            player2_sprite = p2_death[int(player2["death_frame"])]
        else:
            player2_sprite = player2["anim"][int(player2["frame"])]

        if enemy_flash_timer > 0 and not player2["dead"]:
            enemy_flash_timer -= 1

        if player2["direction"] == -1:
            player2_sprite = pygame.transform.flip(player2_sprite, True, False)

        okno.blit(player2_sprite, (player2["x"] + cam_x, player2["y"] + cam_y))


        # player
        if attacking:
            sprite = attack[int(min(len(attack)-1, int(attack_frame)))]
        elif ult_active:
            sprite = ult_anim[int(min(len(ult_anim)-1, int(ult_frame)))]
        elif raze_active:
            sprite = raze_char_anim[int(min(len(raze_char_anim)-1, int(raze_frame)))]
        else:
            sprite = current_anim[int(min(len(current_anim)-1, int(frame)))]
        if direction == -1:
            sprite = pygame.transform.flip(sprite, True, False)
        okno.blit(sprite, (x + cam_x, y + cam_y))

        # draw coil for player raze
        if raze_active:
            idx = int(min(len(coil_vfx)-1, int(raze_frame)))
            coil_img = coil_vfx[idx].copy()
            if idx >= len(coil_vfx)-2:
                alpha = int((len(coil_vfx)-idx-1)/2 * 255)
                alpha = max(0, min(255, alpha))
                coil_img.set_alpha(alpha)
            rz_x = x + walk[0].get_width()//2 + direction*raze_distance
            rz_y = y + 130  # совпадает с ult
            if direction == -1:
                coil_img = pygame.transform.flip(coil_img, True, False)
            okno.blit(coil_img, coil_img.get_rect(center=(int(rz_x + cam_x), int(rz_y + cam_y))))

        # draw ult coil for player1
        for inst in active_raze:
            idx = int(min(len(ult_coil_vfx)-1, int(inst["frame"])))
            img = ult_coil_vfx[idx].copy()
            if idx >= len(ult_coil_vfx)-2:
                alpha = int((len(ult_coil_vfx)-idx-1)/2 * 255)
                img.set_alpha(max(0, min(255, alpha)))
            okno.blit(img, img.get_rect(center=(int(inst["x"] + cam_x), int(inst["y"] + cam_y))))

        # draw coil for player2 raze
        if player2_raze_active:
            idx = int(min(len(p2_coil_vfx)-1, int(player2_raze_frame)))
            coil_img = p2_coil_vfx[idx].copy()
            if idx >= len(p2_coil_vfx)-2:
                alpha = int((len(p2_coil_vfx)-idx-1)/2 * 255)
                alpha = max(0, min(255, alpha))
                coil_img.set_alpha(alpha)
            rz_x = player2["x"] + player2["w"]//2 + player2["direction"]*player2_raze_distance
            rz_y = player2["y"] + 130
            if player2["direction"] == -1:
                coil_img = pygame.transform.flip(coil_img, True, False)
            okno.blit(coil_img, coil_img.get_rect(center=(int(rz_x + cam_x), int(rz_y + cam_y))))

        # draw ult coil for player2
        for inst in player2_active_raze:
            idx = int(min(len(p2_ult_coil_vfx)-1, int(inst["frame"])))
            img = p2_ult_coil_vfx[idx].copy()
            if idx >= len(p2_ult_coil_vfx)-2:
                alpha = int((len(p2_ult_coil_vfx)-idx-1)/2 * 255)
                img.set_alpha(max(0, min(255, alpha)))
            okno.blit(img, img.get_rect(center=(int(inst["x"] + cam_x), int(inst["y"] + cam_y))))

        draw_hp_bar(player_hp_pos, player_hp_size, player_hp, player_max_hp)
        draw_hp_bar(enemy_hp_pos, enemy_hp_size, player2["hp"], player2["max_hp"])

        if paused:
            darken = pygame.Surface((w, h))
            darken.fill((0, 0, 0))
            darken.set_alpha(60)
            okno.blit(darken, (0, 0))
            pw, ph = pause_img.get_size()
            scaled_pause = pygame.transform.scale(pause_img, (int(pw * 0.8), int(ph * 0.8)))
            spw, sph = scaled_pause.get_size()
            px = (w - spw) // 2
            py = (h - sph) // 2
            okno.blit(scaled_pause, (px, py))

        if round_text_timer > 0:
            round_text_timer -= 1
            text_surf = font.render(round_text, True, (255,255,255))
            okno.blit(text_surf, (w//2 - text_surf.get_width()//2, h//2 - 100))

        if countdown_timer > 0:
            num = ((countdown_timer - 1) // 60) + 1
            if num > 3: num = 3
            text_surf = font.render(str(num), True, (255,255,255))
            okno.blit(text_surf, (w//2 - text_surf.get_width()//2, h//2))

        if win_text_timer > 0:
            win_text_timer -= 1
            text_surf = font.render(win_text, True, (255,255,255))
            okno.blit(text_surf, (w//2 - text_surf.get_width()//2, h//2))

        if cooldown_message:
            elapsed = now - cooldown_message_time
            if elapsed < 1500:
                alpha = max(0, 255 - (elapsed / 1500) * 255)
                text_surf = font.render(cooldown_message, True, (255,255,255))
                text_surf.set_alpha(int(alpha))
                okno.blit(text_surf, (w//2 - text_surf.get_width()//2, h//2))
            else:
                cooldown_message = ""
                cooldown_message_time = 0

        pygame.display.update()
        clock.tick(60)

        if win_sound_timer > 0:
            win_sound_timer -= 1
            if win_sound_timer == 0:
                try:
                    sf_death_sound.play()
                except Exception:
                    pass
                prepare_exit = True
                running = False

    # After loop ends, if we are exiting due to a win, play fade and return to main menu
    if prepare_exit:
        try:
            fade_out_time = 800
            fade_start = pygame.time.get_ticks()
            fade_surf = pygame.Surface((w, h), pygame.SRCALPHA)
            while True:
                now2 = pygame.time.get_ticks()
                alpha = min(255, int((now2 - fade_start) / fade_out_time * 255))
                fade_surf.fill((0, 0, 0, alpha))
                okno.blit(fade_surf, (0, 0))
                pygame.display.update()
                clock.tick(60)
                if alpha >= 255:
                    break
        except Exception:
            pass
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        return 'main_menu'

    return
