import pygame as p
import sys as s
import math as m
from pygame.locals import *

s.set_int_max_str_digits(1000000)

def log2add(logx, logy):
    if logx > logy:
        return logx + m.log2(1 + 2**(logy - logx))
    else:
        return logy + m.log2(1 + 2**(logx - logy))

def log2sub(logx, logy):
    if logy > logx:
        raise ValueError("log2sub: result would be negative")
    if logy>logx:
        return '-inf'
    else:
        return logx + m.log2(1 - 2**(logy - logx))

def calc_cost(cost_func, level, amt):
    log_sum = float('-inf')  # log2(0)
    for i in range(amt):
        log_cost = cost_func(level + i)  # Should already return log2(cost)
        log_sum = log2add(log_sum, log_cost)
    return log_sum

def get_max_affordable(func, level, pts):
    total, count = 0, 0
    while True:
        cost = func(level + count)
        if log2add(total,cost) > pts:
            break
        total=log2add(total, cost)
        count += 1
    return total, count

def cost_base(n):
    return (m.log2(5)) +((m.log2(1 + 0.0075 / prestige[2]))*n)

def cost_mult(n):
    return (m.log2(1000)) +((m.log2(1 + 0.0175 / prestige[2]))*n)

def cost_exp(n):
    return (6 * ((1 + (0.005 / prestige[2])) ** n))*m.log2(10)

def sci_notation(logn):
    if logn == '-inf':
        return "0.00"
    logten_n=logn/(m.log2(10))
    exponent = int(logten_n)
    mantissa =  10**((logten_n)-exponent)
    mantissa_str = f"{mantissa:.2f}"
    if exponent >= 10000:
        return f"e{exponent}"
    else:
        return f"{mantissa_str}e{exponent}"

def format_points(logn, p):
    if logn >= (9*m.log2(10)):
        return sci_notation(logn)
    elif logn >= (3*m.log2(10)):
        return str(int(2**logn))
    else:
        return "{:.{}f}".format((2**logn), p)

def change(image, scale_factor, darkness_per_scale=50):
    new_width = max(1, int(image.get_width() * scale_factor))
    new_height = max(1, int(image.get_height() * scale_factor))
    scaled_image = p.transform.scale(image, (new_width, new_height))
    darkness = min(int(darkness_per_scale * scale_factor), 255)
    dark_surface = p.Surface(scaled_image.get_size(), p.SRCALPHA)
    dark_surface.fill((0, 0, 0, darkness))
    result = scaled_image.copy()
    result.blit(dark_surface, (0, 0))
    return result

def draw_points(surf, number, images, y_pos, spacing=8, n=0, x_align="center", x_override=0, clear_width=None, bg_color=None):
    text=str(number)
    char_images = []
    total_width = 0

    lookup = "0123456789e.Px+"

    for ch in text:
        if ch in lookup:
            if ch == "+":
                idx = 54
            else:
                idx = n + lookup.index(ch)
        elif ch == '/':
            idx = 45
        elif ch == 's':
            idx = 46
        else:
            raise ValueError(f"Unknown character: {ch}")

        img = images[idx]
        char_images.append(img)
        total_width += img.get_width() + spacing
    total_width -= spacing  # remove last extra spacing

    # Determine starting X position
    if x_align == "center":
        x_pos = (surf.get_width() - total_width) // 2
    elif x_align in ("left", "custom"):
        x_pos = x_override
    else:
        raise ValueError("Invalid x_align option. Use 'center', 'left', or 'custom'.")

    # Dynamically determine clear width if needed
    if bg_color is not None:
        clear_x = x_pos
        clear_w = total_width if clear_width is None else clear_width
        surf.fill(bg_color, (clear_x, y_pos, clear_w, char_images[0].get_height()))

    # Draw the actual characters
    for img in char_images:
        surf.blit(img, (x_pos, y_pos))
        x_pos += img.get_width() + spacing

# --- Pygame Setup ---
p.init()
screen = p.display.set_mode((1280, 740), p.RESIZABLE)
p.display.set_caption("pygame practice one")
scr = p.image.load("screen.png")
rect = scr.get_rect(center=(640, 370))
screen.blit(scr, rect)
Images = [0] * 55
buybutton = 0
buttonavailible = False

# Load digits and letters
for i, name in enumerate(['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'e', 'dot', 'P', 'x']):
    Images[i] = p.image.load(f'{name}.png')

# Load scaled font styles
for i in range(14):
    Images[17 + i] = change(Images[i], 2, 55)
for i in range(14):
    Images[31 + i] = change(Images[i], 1, 110)

# Extra characters
Images[45] = change(p.image.load("Slash.png"), 1, 110)
Images[46] = change(p.image.load("s.png"), 1, 110)
Images[54] = p.image.load("plus.png")

# Load UI buttons
Images[14] = p.image.load('Base upd points inc.png')
Images[15] = p.image.load('Mult upd points inc.png')
Images[16] = p.image.load('Exp upd points inc.png')
Images[47] = p.image.load('Prestige.png')
Images[48] = p.image.load('buy 1.png')
Images[49] = p.image.load('buy 5.png')
Images[50] = p.image.load('buy 10.png')
Images[51] = p.image.load('buy 25.png')
Images[52] = p.image.load('buy 100.png')
Images[53] = p.image.load('buy max.png')

# Pre-darkened upgrade buttons
DarkImages = [change(Images[14], 1, 110), change(Images[15], 1, 110), change(Images[16], 1, 110)]

# UI positioning
rects = [(Images[14], (365, 488)), (Images[15], (632, 488)), (Images[16], (898, 488))]
buy = [Images[i + 48] for i in range(6)]

# Game state
x = 0
y = 0
points = float('-inf')
base = [1, m.log2(5), 0]
mult = [1, m.log2(1000), 0]
exp = [1, m.log2(10**6), 0]
p_income = 0
prestige = [False, m.log2(10**27), 1]
clock = p.time.Clock()
inf_broken=False
infinities=0
while True:
    if points > m.log2(1000):
        buttonavailible = True

    if buybutton == 0:
        b = 1
    elif buybutton == 1:
        b = 5
    elif buybutton == 2:
        b = 10
    elif buybutton == 3:
        b = 25
    elif buybutton == 4:
        b = 100
    else:
        b = 'max'

    if isinstance(b, int):
        base[1] = calc_cost(cost_base, base[2], b)
        mult[1] = calc_cost(cost_mult, mult[2], b)
        exp[1] = calc_cost(cost_exp, exp[2], b)
        maxbase = maxmult = maxexp = 0
    else:
        base[1], maxbase = get_max_affordable(cost_base, base[2], points)
        mult[1], maxmult = get_max_affordable(cost_mult, mult[2], points)
        exp[1], maxexp = get_max_affordable(cost_exp, exp[2], points)

    buy_rect = buy[buybutton].get_rect(center=(640, 395)) if buttonavailible else None

    for event in p.event.get():
        pos = p.mouse.get_pos()
        if event.type == p.QUIT:
            p.quit(); s.exit(1)

        if event.type == p.MOUSEMOTION:
            hovered = any(r.collidepoint(pos) for r in [
                p.Rect(249, 414, 270, 147),
                p.Rect(497, 414, 270, 147),
                p.Rect(773, 414, 270, 147)
            ]) or (buy_rect and buy_rect.collidepoint(pos))
            p.mouse.set_cursor(p.SYSTEM_CURSOR_HAND if hovered else p.SYSTEM_CURSOR_ARROW)

        if event.type == p.MOUSEBUTTONDOWN:
            if any(r.collidepoint(pos) for r in [
                p.Rect(249, 414, 270, 147),
                p.Rect(497, 414, 270, 147),
                p.Rect(773, 414, 270, 147)
            ]) or (buy_rect and buy_rect.collidepoint(pos)):
                p.mouse.set_cursor(p.SYSTEM_CURSOR_CROSSHAIR)

            amt = b if isinstance(b, int) else float('inf')
            if p.Rect(249, 414, 270, 147).collidepoint(pos):
                while amt > 0 and points >= cost_base(base[2]):
                    points = log2sub(points,(cost_base(base[2])))
                    base[2] += 1
                    amt -= 1
            elif p.Rect(497, 414, 270, 147).collidepoint(pos):
                while amt > 0 and points >= cost_mult(mult[2]):
                    points = log2sub(points, cost_mult(mult[2]))
                    mult[2] += 1
                    amt -= 1
            elif p.Rect(773, 414, 270, 147).collidepoint(pos):
                while amt > 0 and points >= cost_exp(exp[2]):
                    points = log2sub(points, cost_exp(exp[2]))
                    exp[2] += 1
                    amt -= 1

            if buy_rect and buy_rect.collidepoint(pos):
                buybutton = (buybutton + 1) % 6
   
    base[0] = m.log2(1 + (base[2] * 0.5))
    mult[0] = m.log2(1 + (mult[2] * 1.5))
    exp[0] = 1 + (exp[2] * 0.01)
    p_income = ((base[0] + mult[0]) * exp[0])
    x = p.time.get_ticks()
    points = log2add(points, (m.log2(x - y) + (p_income))) #-m.log2(1000)
    y = x
    
    screen.blit(scr, scr.get_rect(center=(640, 370)))

    for i, (img, pos) in enumerate(rects):
        cost = [base[1], mult[1], exp[1]][i]
        owned = [base[2], mult[2], exp[2]][i]
        maxamt = [maxbase, maxmult, maxexp][i]
        enabled = points >= cost if isinstance(b, int) else maxamt > 0
        rect = (DarkImages[i] if not enabled else img).get_rect(center=pos)
        screen.blit(DarkImages[i] if not enabled else img, rect)

        draw_cost = cost_base if i == 0 else cost_mult if i == 1 else cost_exp
        single_cost = draw_cost(owned)

        if i == 0:
            draw_points(screen, format_points(cost if enabled else single_cost, 2) + "P", Images, 500, spacing=4, n=0 if enabled else 31, x_align="left", x_override=322, clear_width=140, bg_color=(179, 179, 179) if enabled else (102, 102, 102))
            draw_points(screen, str(owned) + "x", Images, 536, spacing=4, n=0 if enabled else 31, x_align="left", x_override=253, clear_width=140, bg_color=(179, 179, 179) if enabled else (102, 102, 102))
            if b == 'max' and maxamt > 0:
                width = len(f"+{maxamt}") * 16 - 4
                x_adj = 474 - width
                draw_points(screen, f"+{maxamt}", Images, 536, spacing=4, n=0, x_align="left", x_override=x_adj, clear_width=width, bg_color=(179, 179, 179))
        elif i == 1:
            draw_points(screen, format_points(cost if enabled else single_cost, 2) + "P", Images, 500, spacing=4, n=0 if enabled else 31, x_align="left", x_override=574, clear_width=170, bg_color=(179, 179, 179) if enabled else (102, 102, 102))
            draw_points(screen, str(owned) + "x", Images, 536, spacing=4, n=0 if enabled else 31, x_align="left", x_override=504, clear_width=140, bg_color=(179, 179, 179) if enabled else (102, 102, 102))
            if b == 'max' and maxamt > 0:
                width = len(f"+{maxamt}") * 16 - 4
                x_adj = 756 - width
                draw_points(screen, f"+{maxamt}", Images, 536, spacing=4, n=0, x_align="left", x_override=x_adj, clear_width=width, bg_color=(179, 179, 179))
        elif i == 2:
            draw_points(screen, format_points(cost if enabled else single_cost, 2) + "P", Images, 500, spacing=4, n=0 if enabled else 31, x_align="left", x_override=851, clear_width=160, bg_color=(179, 179, 179) if enabled else (102, 102, 102))
            draw_points(screen, str(owned) + "x", Images, 536, spacing=4, n=0 if enabled else 31, x_align="left", x_override=781, clear_width=140, bg_color=(179, 179, 179) if enabled else (102, 102, 102))
            if b == 'max' and maxamt > 0:
                width = len(f"+{maxamt}") * 16 - 4
                x_adj = 1012 - width
                draw_points(screen, f"+{maxamt}", Images, 536, spacing=4, n=0, x_align="left", x_override=x_adj, clear_width=width, bg_color=(179, 179, 179))
    prestige[0] = points > prestige[1]
    prestige_rect = Images[47].get_rect(center=(640, 300))
    if prestige[0]:
        screen.blit(Images[47], prestige_rect)
        draw_points(screen, "x" + format_points(1 / prestige[2], 5), Images, 288, spacing=4, n=0, x_align="left", x_override=531, clear_width=140, bg_color=(179, 179, 179))
        draw_points(screen, "x" + format_points(1 /m.log((points*m.log(2,10)),5) , 5), Images, 348, spacing=4, n=0, x_align="left", x_override=531, clear_width=140, bg_color=(179, 179, 179))
        if event.type == p.MOUSEBUTTONDOWN and prestige_rect.collidepoint(p.mouse.get_pos()):
            prestige[1], points = points, '-inf'
            base[2] = mult[2] = exp[2] = 0
            prestige[2] = m.log((points*m.log(2,10)),5)
    else:
        p.draw.rect(screen, (102, 102, 102), prestige_rect)

    draw_points(screen, format_points(points, 2) + "P", Images, 125, spacing=8, n=17, x_align="center", clear_width=600, bg_color=(102, 102, 102))
    draw_points(screen, format_points(p_income, 2) + "P/s", Images, 175, spacing=4, n=31, x_align="center", clear_width=600, bg_color=(102, 102, 102))
    
    if buttonavailible:
        screen.blit(buy[buybutton], buy_rect)
    p.display.update()
    clock.tick(60)
    
