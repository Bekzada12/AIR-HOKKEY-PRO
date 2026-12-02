import pygame
import random
import math
import sys

pygame.init()

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
W, H = screen.get_size()
pygame.display.set_caption("AIR HOCKEY PRO")
clock = pygame.time.Clock()

BG = (12, 22, 38)
WHITE = (245, 245, 245)
BLUE = (40, 150, 255)
RED = (255, 65, 65)
GREEN = (50, 220, 130)
YELLOW = (255, 210, 50)
GRAY = (120, 130, 145)
DARK = (25, 38, 58)

LEFT = int(W * 0.08)
RIGHT = int(W * 0.92)
TOP = int(H * 0.05)
BOTTOM = int(H * 0.95)
MID = H // 2

GOAL_W = int((RIGHT - LEFT) * 0.34)
GOAL_L = W // 2 - GOAL_W // 2
GOAL_R = W // 2 + GOAL_W // 2

PR = max(35, int(W * 0.10))
BR = max(12, int(W * 0.035))

# ДОП ЖЫЛДАМДЫҒЫ - ТӨМЕНДЕТІЛДІ
PUCK_SPEED = max(9, W * 0.022)
MAX_SPEED = PUCK_SPEED * 2.3
MIN_SPEED = PUCK_SPEED * 0.65
PUCK_DRAG = 0.999995

WALL_BOOST = 1.10
PLAYER_BOOST = 1.15

# БОТ ЖЫЛДАМДЫҒЫ
BOT_SPEED = W * 0.022
BOT_MAX_SPEED = W * 0.036

font = pygame.font.SysFont("arial", max(25, int(W * 0.07)), bold=True)

state = "menu"
mode = "bot"

blue_score = 0
red_score = 0
WIN_SCORE = 15

blue_x = W // 2
blue_y = TOP + (MID - TOP) // 2

red_x = W // 2
red_y = MID + (BOTTOM - MID) // 2

puck_x = W // 2
puck_y = H // 2

puck_vx = 0
puck_vy = 0

blue_vx = 0
blue_vy = 0

finger_owner = {}
mouse_owner = None

corner_timer = 0
corner_release_timer = 0

bot_target_x = W // 2
bot_target_y = TOP + (MID - TOP) * 0.3


def clamp(v, a, b):
    return max(a, min(v, b))


def limit_puck_speed():
    global puck_vx, puck_vy

    speed = math.hypot(puck_vx, puck_vy)

    if speed > MAX_SPEED:
        puck_vx = puck_vx / speed * MAX_SPEED
        puck_vy = puck_vy / speed * MAX_SPEED

    elif 0 < speed < MIN_SPEED:
        puck_vx = puck_vx / speed * MIN_SPEED
        puck_vy = puck_vy / speed * MIN_SPEED


def boost_puck(factor):
    global puck_vx, puck_vy

    puck_vx *= factor
    puck_vy *= factor

    limit_puck_speed()


def draw_text(txt, x, y, color=WHITE):
    img = font.render(str(txt), True, color)
    screen.blit(img, img.get_rect(center=(x, y)))


def make_button(rect, txt, color):
    pygame.draw.rect(screen, color, rect, border_radius=18)
    pygame.draw.rect(screen, WHITE, rect, 3, border_radius=18)
    draw_text(txt, rect.centerx, rect.centery)


def menu_buttons():
    w, h = int(W * .65), int(H * .085)
    x = W // 2 - w // 2

    return [
        pygame.Rect(x, int(H * .40), w, h),
        pygame.Rect(x, int(H * .52), w, h),
        pygame.Rect(x, int(H * .64), w, h)
    ]


def pause_rect():
    s = max(55, int(W * .14))
    return pygame.Rect(W - s - 15, TOP + 12, s, s)


def pause_buttons():
    w, h = int(W * .65), int(H * .085)
    x = W // 2 - w // 2

    return [
        pygame.Rect(x, int(H * .39), w, h),
        pygame.Rect(x, int(H * .51), w, h),
        pygame.Rect(x, int(H * .63), w, h)
    ]


def clear_inputs():
    global finger_owner, mouse_owner
    finger_owner = {}
    mouse_owner = None


def reset_positions():
    global blue_x, blue_y, red_x, red_y
    global blue_vx, blue_vy

    blue_x = W // 2
    blue_y = TOP + (MID - TOP) // 2

    red_x = W // 2
    red_y = MID + (BOTTOM - MID) // 2

    blue_vx = 0
    blue_vy = 0


def reset_puck(direction=None):
    global puck_x, puck_y, puck_vx, puck_vy
    global corner_timer, corner_release_timer

    puck_x = W // 2
    puck_y = H // 2

    corner_timer = 0
    corner_release_timer = 0

    if direction is None:
        direction = random.choice([-1, 1])

    angle = random.uniform(-0.65, 0.65)

    puck_vx = math.sin(angle) * PUCK_SPEED
    puck_vy = math.cos(angle) * PUCK_SPEED * direction


def new_game():
    global blue_score, red_score, state

    blue_score = 0
    red_score = 0

    reset_positions()
    reset_puck()
    clear_inputs()

    state = "playing"


# АЛАҢ

def draw_field():
    screen.fill(BG)

    pygame.draw.rect(
        screen, WHITE,
        (LEFT, TOP, RIGHT - LEFT, BOTTOM - TOP),
        4, border_radius=12
    )

    pygame.draw.line(screen, GRAY, (LEFT, MID), (RIGHT, MID), 3)
    pygame.draw.circle(screen, GRAY, (W // 2, MID), int(W * .12), 3)

    pygame.draw.line(screen, BLUE, (GOAL_L, TOP), (GOAL_R, TOP), 10)
    pygame.draw.line(screen, RED, (GOAL_L, BOTTOM), (GOAL_R, BOTTOM), 10)


def draw_players():
    pygame.draw.circle(screen, BLUE, (int(blue_x), int(blue_y)), PR)
    pygame.draw.circle(screen, WHITE, (int(blue_x), int(blue_y)), PR, 4)

    pygame.draw.circle(screen, RED, (int(red_x), int(red_y)), PR)
    pygame.draw.circle(screen, WHITE, (int(red_x), int(red_y)), PR, 4)

    pygame.draw.circle(screen, WHITE, (int(puck_x), int(puck_y)), BR)
    pygame.draw.circle(screen, YELLOW, (int(puck_x), int(puck_y)), BR, 3)


def draw_score():
    draw_text(blue_score, W // 2 - 65, TOP + 35, BLUE)
    draw_text(red_score, W // 2 + 65, BOTTOM - 35, RED)


# ОЙЫНШЫ ҚОЗҒАЛЫСЫ

def move_player(player, pos):
    global blue_x, blue_y, red_x, red_y

    x, y = pos
    x = clamp(x, LEFT + PR, RIGHT - PR)

    if player == "blue":
        blue_x = x
        blue_y = clamp(y, TOP + PR, MID - PR)

    elif player == "red":
        red_x = x
        red_y = clamp(y, MID + PR, BOTTOM - PR)


def player_from_start(pos):
    return "blue" if pos[1] < MID else "red"


# TOUCH CONTROLS

def finger_down(event):
    fid = event.finger_id
    pos = (int(event.x * W), int(event.y * H))

    if state != "playing" or pause_rect().collidepoint(pos):
        return

    if mode == "2p":
        player = player_from_start(pos)
    else:
        if pos[1] < MID:
            return
        player = "red"

    finger_owner[fid] = player
    move_player(player, pos)


def finger_motion(event):
    fid = event.finger_id

    if fid in finger_owner:
        pos = (int(event.x * W), int(event.y * H))
        move_player(finger_owner[fid], pos)


def finger_up(event):
    finger_owner.pop(event.finger_id, None)


# ДОП БАҒЫТЫН БОЛЖАУ

def predict_puck(seconds):
    x = puck_x
    y = puck_y
    vx = puck_vx
    vy = puck_vy

    for _ in range(int(seconds * 60)):
        x += vx
        y += vy

        if x - BR < LEFT:
            x = LEFT + BR
            vx = abs(vx)

        if x + BR > RIGHT:
            x = RIGHT - BR
            vx = -abs(vx)

        if y - BR < TOP:
            y = TOP + BR
            vy = abs(vy)

        if y + BR > BOTTOM:
            y = BOTTOM - BR
            vy = -abs(vy)

    return x, y


def predict_x_at_y(target_y):
    if abs(puck_vy) < 0.01:
        return puck_x

    t = (target_y - puck_y) / puck_vy
    t = clamp(t, 0, 1.0)

    x, y = predict_puck(t)
    return x


# БОТ ҚОЗҒАЛЫСЫ

def move_bot_towards(tx, ty, speed):
    global blue_x, blue_y, blue_vx, blue_vy

    tx = clamp(tx, LEFT + PR, RIGHT - PR)
    ty = clamp(ty, TOP + PR, MID - PR)

    dx = tx - blue_x
    dy = ty - blue_y

    distance = math.hypot(dx, dy)

    old_x = blue_x
    old_y = blue_y

    if distance > 1:
        step = min(speed, distance)

        blue_x += dx / distance * step
        blue_y += dy / distance * step

    blue_x = clamp(blue_x, LEFT + PR, RIGHT - PR)
    blue_y = clamp(blue_y, TOP + PR, MID - PR)

    blue_vx = blue_x - old_x
    blue_vy = blue_y - old_y


def bot_corner_escape():
    global bot_target_x, bot_target_y

    bot_target_x = W // 2
    bot_target_y = TOP + (MID - TOP) * 0.38


def update_bot():
    global bot_target_x, bot_target_y
    global corner_release_timer

    home_x = W // 2
    home_y = TOP + (MID - TOP) * 0.30

    distance = math.hypot(
        puck_x - blue_x,
        puck_y - blue_y
    )

    if corner_release_timer > 0:
        corner_release_timer -= 1
        bot_corner_escape()

        move_bot_towards(
            bot_target_x,
            bot_target_y,
            BOT_MAX_SPEED
        )
        return

    future_x, future_y = predict_puck(0.35)

    near_left = puck_x < LEFT + BR + PR
    near_right = puck_x > RIGHT - BR - PR
    near_top = puck_y < TOP + BR + PR

    if near_top and (near_left or near_right):
        bot_corner_escape()

    elif (
        abs(puck_vy) < PUCK_SPEED * 0.35
        and abs(puck_y - MID) < PR + BR + 65
    ):
        bot_target_x, _ = predict_puck(0.22)
        bot_target_y = MID - PR - 2

    elif puck_y < MID + PR + BR + 40:

        if puck_vy > 0:
            intercept_x = predict_x_at_y(
                min(MID - BR, puck_y + PR)
            )

            bot_target_x = intercept_x
            bot_target_y = clamp(
                puck_y - PR * 1.1,
                TOP + PR,
                MID - PR
            )

        elif puck_vy < 0:
            px, py = predict_puck(0.16)

            bot_target_x = px
            bot_target_y = clamp(
                py - PR * 1.1,
                TOP + PR,
                MID - PR
            )

        else:
            bot_target_x = future_x
            bot_target_y = MID - PR - 2

    else:
        bot_target_x = home_x + (future_x - home_x) * 0.35
        bot_target_y = home_y

    if distance < PR + BR + 25 and puck_y < MID:
        bot_target_x = puck_x
        bot_target_y = clamp(
            puck_y - PR * 1.1,
            TOP + PR,
            MID - PR
        )

    target_distance = math.hypot(
        bot_target_x - blue_x,
        bot_target_y - blue_y
    )

    speed = BOT_SPEED

    if target_distance > PR * 2:
        speed = BOT_MAX_SPEED

    elif target_distance < PR:
        speed = BOT_SPEED * 0.75

    move_bot_towards(
        bot_target_x,
        bot_target_y,
        speed
    )


# СОҚТЫҒЫС ФИЗИКАСЫ

def collide_player(px, py, player_vx=0, player_vy=0):
    global puck_x, puck_y, puck_vx, puck_vy

    dx = puck_x - px
    dy = puck_y - py

    distance = math.hypot(dx, dy)
    minimum = PR + BR

    if distance >= minimum:
        return

    if distance < 0.001:
        dx = 1
        dy = 0
        distance = 1

    nx = dx / distance
    ny = dy / distance

    overlap = minimum - distance

    puck_x += nx * (overlap + 0.5)
    puck_y += ny * (overlap + 0.5)

    relative_vx = puck_vx - player_vx
    relative_vy = puck_vy - player_vy

    approach = relative_vx * nx + relative_vy * ny

    if approach < 0:
        impulse = -approach * 1.65

        puck_vx += nx * impulse
        puck_vy += ny * impulse

        puck_vx += player_vx * 0.30
        puck_vy += player_vy * 0.30

        boost_puck(PLAYER_BOOST)

    limit_puck_speed()


# БҰРЫШТАН ШЫҒАРУ

def fix_corner_stuck():
    global puck_x, puck_y
    global puck_vx, puck_vy
    global corner_timer, corner_release_timer

    near_left = puck_x < LEFT + BR + PR
    near_right = puck_x > RIGHT - BR - PR

    near_top = puck_y < TOP + BR + PR
    near_bottom = puck_y > BOTTOM - BR - PR

    stuck = (
        (near_left or near_right)
        and (near_top or near_bottom)
    )

    if stuck:
        corner_timer += 1
    else:
        corner_timer = 0

    if corner_timer > 40:
        dx = W // 2 - puck_x
        dy = H // 2 - puck_y

        d = max(1, math.hypot(dx, dy))

        puck_vx = dx / d * PUCK_SPEED * 1.25
        puck_vy = dy / d * PUCK_SPEED * 1.25

        puck_x = clamp(
            puck_x,
            LEFT + BR + 4,
            RIGHT - BR - 4
        )

        puck_y = clamp(
            puck_y,
            TOP + BR + 4,
            BOTTOM - BR - 4
        )

        corner_timer = 0
        corner_release_timer = 55


# ДОП ҚОЗҒАЛЫСЫ

def update_puck():
    global puck_x, puck_y
    global puck_vx, puck_vy
    global blue_score, red_score, state

    puck_vx *= PUCK_DRAG
    puck_vy *= PUCK_DRAG

    puck_x += puck_vx
    puck_y += puck_vy

    if puck_x - BR <= LEFT:
        puck_x = LEFT + BR
        puck_vx = abs(puck_vx)
        boost_puck(WALL_BOOST)

    if puck_x + BR >= RIGHT:
        puck_x = RIGHT - BR
        puck_vx = -abs(puck_vx)
        boost_puck(WALL_BOOST)

    if puck_y - BR <= TOP:
        if GOAL_L < puck_x < GOAL_R:
            red_score += 1
            reset_positions()
            reset_puck(1)
            return
        else:
            puck_y = TOP + BR
            puck_vy = abs(puck_vy)
            boost_puck(WALL_BOOST)

    if puck_y + BR >= BOTTOM:
        if GOAL_L < puck_x < GOAL_R:
            blue_score += 1
            reset_positions()
            reset_puck(-1)
            return
        else:
            puck_y = BOTTOM - BR
            puck_vy = -abs(puck_vy)
            boost_puck(WALL_BOOST)

    collide_player(
        blue_x,
        blue_y,
        blue_vx,
        blue_vy
    )

    collide_player(red_x, red_y)

    fix_corner_stuck()

    limit_puck_speed()

    if blue_score >= WIN_SCORE or red_score >= WIN_SCORE:
        state = "finished"


# МӘЗІРЛЕР

def draw_menu():
    screen.fill(BG)

    draw_text("AIR HOCKEY PRO", W // 2, H // 4)

    b = menu_buttons()

    make_button(b[0], "BOT", BLUE)
    make_button(b[1], "2 PLAYERS", RED)
    make_button(b[2], "EXIT", GRAY)


def draw_pause():
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    screen.blit(overlay, (0, 0))

    draw_text("PAUSED", W // 2, H // 3)

    b = pause_buttons()

    make_button(b[0], "CONTINUE", GREEN)
    make_button(b[1], "NEW GAME", BLUE)
    make_button(b[2], "MAIN MENU", RED)


def draw_finished():
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    screen.blit(overlay, (0, 0))

    winner = "BLUE WINS!" if blue_score >= WIN_SCORE else "RED WINS!"

    draw_text(winner, W // 2, H // 3)

    b = pause_buttons()

    make_button(b[0], "NEW GAME", GREEN)
    make_button(b[1], "MAIN MENU", BLUE)
    make_button(b[2], "EXIT", RED)


def menu_click(pos):
    global mode

    b = menu_buttons()

    if b[0].collidepoint(pos):
        mode = "bot"
        new_game()

    elif b[1].collidepoint(pos):
        mode = "2p"
        new_game()

    elif b[2].collidepoint(pos):
        pygame.quit()
        sys.exit()


def pause_click(pos):
    global state

    b = pause_buttons()

    if b[0].collidepoint(pos):
        state = "playing"
        clear_inputs()

    elif b[1].collidepoint(pos):
        new_game()

    elif b[2].collidepoint(pos):
        state = "menu"
        clear_inputs()


def finished_click(pos):
    global state

    b = pause_buttons()

    if b[0].collidepoint(pos):
        new_game()

    elif b[1].collidepoint(pos):
        state = "menu"
        clear_inputs()

    elif b[2].collidepoint(pos):
        pygame.quit()
        sys.exit()


# НЕГІЗГІ ОЙЫН

def main():
    global state, mouse_owner

    running = True

    while running:
        clock.tick(60)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.FINGERDOWN:
                pos = (int(event.x * W), int(event.y * H))

                if state == "playing":
                    if pause_rect().collidepoint(pos):
                        state = "paused"
                        clear_inputs()
                        continue

                    finger_down(event)

            elif event.type == pygame.FINGERMOTION:
                finger_motion(event)

            elif event.type == pygame.FINGERUP:
                finger_up(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos

                if state == "menu":
                    menu_click(pos)

                elif state == "paused":
                    pause_click(pos)

                elif state == "finished":
                    finished_click(pos)

                elif state == "playing":
                    if pause_rect().collidepoint(pos):
                        state = "paused"
                        clear_inputs()

                    elif mode == "2p":
                        mouse_owner = player_from_start(pos)
                        move_player(mouse_owner, pos)

                    elif pos[1] >= MID:
                        mouse_owner = "red"
                        move_player("red", pos)

            elif event.type == pygame.MOUSEMOTION:
                if state == "playing" and event.buttons[0] and mouse_owner:
                    move_player(mouse_owner, event.pos)

            elif event.type == pygame.MOUSEBUTTONUP:
                mouse_owner = None

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if state == "playing":
                        state = "paused"
                        clear_inputs()

                    elif state == "paused":
                        state = "playing"

        if state == "playing":

            if mode == "bot":
                update_bot()

            update_puck()

            draw_field()
            draw_players()
            draw_score()

            pr = pause_rect()

            pygame.draw.rect(screen, DARK, pr, border_radius=12)
            pygame.draw.rect(screen, WHITE, pr, 2, border_radius=12)

            pygame.draw.rect(screen, WHITE, (
                pr.x + pr.width * .30,
                pr.y + pr.height * .25,
                pr.width * .12,
                pr.height * .50
            ))

            pygame.draw.rect(screen, WHITE, (
                pr.x + pr.width * .58,
                pr.y + pr.height * .25,
                pr.width * .12,
                pr.height * .50
            ))

        elif state == "menu":
            draw_menu()

        elif state == "paused":
            draw_field()
            draw_players()
            draw_score()
            draw_pause()

        elif state == "finished":
            draw_field()
            draw_players()
            draw_score()
            draw_finished()

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()