"""v070 · ¿El rodillo de espuma de verdad «suelta» tu fascia? (mito de la fascia, efecto neural, movilidad antes de
entrenar, fuerza/salto sin cambios, dolor muscular después, uso por semanas y cómo usarlo) · serie RODILLO ·
paleta verde azulado profundo + magenta + lima + ámbar
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.38, 0.74)   # magenta


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.020, 0.090, 0.088], [0.004, 0.022, 0.030])
from engine_ext import *
CY = ACC
MG = ACC
LI = (0.72, 1.0, 0.36)    # lima
TQ = (0.36, 0.95, 0.90)   # turquesa
NO = (1.0, 0.42, 0.45)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


# ------------------------------------------------------------------ módulos del episodio
def lying_leg(ctx, x0, y, s, a, col=TQ, fascia=0.0, t=0.0):
    """pierna acostada de lado (cadera a la izquierda); fascia = brillo lima en la cara inferior del muslo"""
    if a <= 0: return
    ctx.save(); ctx.translate(x0, y); ctx.scale(s, s)
    ctx.move_to(0, -62); ctx.curve_to(140, -70, 300, -58, 400, -36)          # muslo arriba
    ctx.curve_to(450, -40, 520, -30, 640, -24); ctx.line_to(690, -70); ctx.line_to(720, -64)
    ctx.line_to(700, 22); ctx.curve_to(560, 26, 470, 30, 400, 34)              # pierna abajo
    ctx.curve_to(300, 56, 140, 66, 0, 62); ctx.close_path()
    ctx.set_source_rgba(*col, 0.07 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(4 / s); ctx.stroke()
    ctx.new_path(); ctx.arc(405, 0, 14, 0, 6.283); ctx.set_source_rgba(*col, 0.7 * a); ctx.set_line_width(3 / s); ctx.stroke()
    for j in range(4):   # fibras del muslo
        yy = -36 + j * 24
        ctx.move_to(40, yy); ctx.curve_to(150, yy - 4, 260, yy - 2, 370, yy * 0.5)
        ctx.set_source_rgba(*col, 0.25 * a); ctx.set_line_width(2 / s); ctx.stroke()
    if fascia > 0:
        ctx.new_path()
        for k in range(61):
            x = 20 + k * 6
            yy = 56 - 0.00045 * (x - 200) ** 2 * 0.9 + 3 * math.sin(k * 0.9 + t * 4)
            (ctx.move_to if k == 0 else ctx.line_to)(x, yy)
        ctx.set_source_rgba(*LI, fascia * a); ctx.set_line_width(6 / s); ctx.stroke()
    ctx.restore()


def roller(ctx, cx, cy, r, ang, a, col=MG):
    """rodillo visto de lado (sección circular) con nervaduras que giran"""
    if a <= 0: return
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283)
    ctx.set_source_rgba(*col, 0.16 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, cy, r * 0.35, 0, 6.283); ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
    for k in range(8):
        aa = ang + k * math.pi / 4
        ctx.move_to(cx + math.cos(aa) * r * 0.45, cy + math.sin(aa) * r * 0.45)
        ctx.line_to(cx + math.cos(aa) * r * 0.9, cy + math.sin(aa) * r * 0.9)
        ctx.set_source_rgba(*col, 0.6 * a); ctx.set_line_width(3); ctx.stroke()


def leg_on_roller(ctx, x0, y, s, t, a, fascia=0.0, speed=1.0):
    """pierna acostada que rueda sobre el rodillo (el rodillo va y viene bajo el muslo)"""
    if a <= 0: return
    ph = math.sin(t * 1.6 * speed)
    rx = x0 + s * (200 + 120 * ph)
    r = 52 * s
    lying_leg(ctx, x0, y, s, a, fascia=fascia, t=t)
    roller(ctx, rx, y + 62 * s + r - 4 * s, r, -(120 * s * ph) / r, a)
    ctx.move_to(x0 - 30 * s, y + 62 * s + 2 * r); ctx.line_to(x0 + 760 * s, y + 62 * s + 2 * r)
    ctx.set_source_rgba(*WH, 0.25 * a); ctx.set_line_width(3); ctx.stroke()


def mesh(ctx, x, y, w, h, dent, a, col=LI):
    """trozo de fascia como malla de fibras cruzadas; dent = hundimiento central"""
    if a <= 0: return
    for j in range(9):
        yy = y + j * h / 8
        ctx.new_path()
        for k in range(41):
            xx = x + k * w / 40
            dd = dent * math.exp(-((xx - (x + w / 2)) / (w * 0.18)) ** 2)
            (ctx.move_to if k == 0 else ctx.line_to)(xx, yy + dd + 5 * math.sin(k * 0.8 + j))
        ctx.set_source_rgba(*col, 0.75 * a); ctx.set_line_width(3); ctx.stroke()
    for k in range(13):
        xx = x + k * w / 12
        ctx.move_to(xx, y); ctx.line_to(xx + 30, y + h)
        ctx.set_source_rgba(*col, 0.28 * a); ctx.set_line_width(2); ctx.stroke()


def arrow_down(ctx, x, y0, y1, a, col=MG, w=8):
    if a <= 0: return
    ctx.move_to(x, y0); ctx.line_to(x, y1 - 26); ctx.set_source_rgba(*col, a); ctx.set_line_width(w); ctx.stroke()
    ctx.move_to(x - 24, y1 - 34); ctx.line_to(x, y1); ctx.line_to(x + 24, y1 - 34); ctx.close_path(); ctx.fill()


def cross(ctx, x, y, r, a, col=NO):
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    d = r * 0.42
    ctx.move_to(x - d, y - d); ctx.line_to(x + d, y + d); ctx.move_to(x + d, y - d); ctx.line_to(x - d, y + d); ctx.stroke()


def check(ctx, x, y, a, col=LI, r=30):
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 13, y + 2); ctx.line_to(x - 3, y + 13); ctx.line_to(x + 15, y - 11); ctx.stroke()


def chip(ctx, s, cx, cy, col, a, icon):
    if a <= 0: return
    font(ctx, F_MONO, 28, True)
    tw = ctx.text_extents(s).x_advance; pw = tw + 110; ph = 74
    rrect(ctx, cx - pw / 2, cy - ph / 2, pw, ph, ph / 2)
    ctx.set_source_rgba(*col, 0.10 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
    if icon == "x":
        cross(ctx, cx - pw / 2 + 40, cy, 22, a, col=col)
    else:
        check(ctx, cx - pw / 2 + 40, cy, a, col=col, r=22)
    text(ctx, s, cx - pw / 2 + 76, cy + 10, F_MONO, 28, WH, a, bold=True)


def dumbbell(ctx, cx, cy, s, a, col=TQ):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.move_to(-70, 0); ctx.line_to(70, 0); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(12); ctx.stroke()
    for sg in (-1, 1):
        for k, (hh, ww) in enumerate([(120, 30), (90, 24)]):
            x = sg * (78 + k * 30)
            rrect(ctx, x - ww / 2, -hh / 2, ww, hh, 8)
            ctx.set_source_rgba(*col, 0.2 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def jumper(ctx, cx, base, s, t, a, col=TQ):
    if a <= 0: return
    h = 40 * abs(math.sin(t * 3.0)) * s
    y = base - h
    ctx.new_path(); ctx.arc(cx, y - 150 * s, 18 * s, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.fill()
    ctx.set_line_width(9 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(cx, y - 128 * s); ctx.line_to(cx, y - 60 * s)
    ctx.move_to(cx, y - 115 * s); ctx.line_to(cx - 40 * s, y - 150 * s); ctx.move_to(cx, y - 115 * s); ctx.line_to(cx + 40 * s, y - 150 * s)
    ctx.move_to(cx, y - 60 * s); ctx.line_to(cx - 28 * s, y); ctx.move_to(cx, y - 60 * s); ctx.line_to(cx + 28 * s, y)
    ctx.stroke()
    ctx.move_to(cx - 70 * s, base + 6); ctx.line_to(cx + 70 * s, base + 6); ctx.set_source_rgba(*WH, 0.3 * a); ctx.set_line_width(3); ctx.stroke()


def timer_ring(ctx, cx, cy, r, f, a, col=LI, label="90 S"):
    if a <= 0: return
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283); ctx.set_source_rgba(*col, 0.15 * a); ctx.set_line_width(22); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + 6.283 * clamp(f)); ctx.set_source_rgba(*col, a); ctx.set_line_width(22); ctx.stroke()
    text(ctx, "%d S" % int(round(90 * clamp(f))), cx, cy + 30, F_BIG, 92, WH, a, align="center")


def soreness_sin(x):   # ESQUEMA: dolor muscular tras el ejercicio (pico ~48 h)
    return 0.12 + 0.78 * math.exp(-((x - 0.62) / 0.33) ** 2)


def soreness_con(x):
    return 0.12 + 0.55 * math.exp(-((x - 0.58) / 0.31) ** 2)


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        leg_on_roller(ctx, 200, 640, 0.95, t, k, fascia=0.4 + 0.6 * ease((u - 0.8) / 0.6))
        kq = easeb((u - 1.2) / 0.5)
        if kq > 0:
            ctx.save(); ctx.translate(540, 960); ctx.scale(kq, kq)
            text(ctx, "¿SUELTA LA FASCIA?", 0, 0, F_BIG, 90, AM, 1, align="center"); ctx.restore()
        kf = ease((u - 0.9) / 0.5)
        text(ctx, "FASCIA →", 150, 712, F_MONO, 28, LI, kf, align="center", bold=True)
    elif i == 1:
        km = ease((u - 0.1) / 0.5)
        push = ease(clamp((u - lt(1) - 0.6) / 1.5))
        mesh(ctx, 220, 500, 640, 150, 10 * push, km)
        arrow_down(ctx, 540, 420 + 20 * math.sin(t * 6) * push, 500 + 6 * push, km * push, MG, 10)
        # medidor de fuerza
        kb = ease((u - lt(1) - 1.4) / 0.5)
        x0, x1, y = 160, 920, 770
        if kb > 0:
            rrect(ctx, x0, y, x1 - x0, 46, 23); ctx.set_source_rgba(*WH, 0.06 * kb); ctx.fill_preserve()
            ctx.set_source_rgba(*WH, 0.5 * kb); ctx.set_line_width(3); ctx.stroke()
            rrect(ctx, x0, y, 220, 46, 23); ctx.set_source_rgba(*LI, 0.6 * kb); ctx.fill()
            text(ctx, "RANGO NORMAL", x0 + 110, y + 92, F_MONO, 24, LI, kb, align="center", bold=True)
        kn = clamp((u - lt(1) - 2.4) / 2.2)
        if kn > 0:
            xe = x0 + 220 + (x1 - x0 - 220) * ease(kn)
            rrect(ctx, x0 + 220, y + 8, xe - x0 - 220, 30, 15); ctx.set_source_rgba(*NO, 0.85); ctx.fill()
            if kn > 0.9:
                fl = 0.6 + 0.4 * math.sin(t * 10)
                for j in range(3):
                    xx = x1 + 22 + j * 26
                    ctx.move_to(xx, y + 6); ctx.line_to(xx + 18, y + 23); ctx.line_to(xx, y + 40)
                    ctx.set_source_rgba(*NO, fl); ctx.set_line_width(6); ctx.stroke()
        kt = easeb((u - lt(1) - 4.0) / 0.5)
        if kt > 0:
            ctx.save(); ctx.translate(540, 960); ctx.scale(kt, kt)
            text(ctx, "PARA DEFORMAR SOLO 1 %", 0, 0, F_BIG, 70, AM, 1, align="center"); ctx.restore()
    elif i == 2:
        brain(ctx, 540, 590, 0.66, t, k, col=TQ, fire=ease((u - lt(2) - 3.0) / 0.6))
        kl = ease((u - 0.3) / 0.5)
        lying_leg(ctx, 300, 860, 0.62, kl, fascia=0.5, t=t)
        kn = ease((u - lt(2) - 2.6) / 0.6)
        nerve(ctx, [(420, 845), (460, 790), (560, 760), (558, 705)], t, kn, col=MG, rate=1.4)
        kx = ease((u - lt(2) - 0.8) / 0.5)
        chip(ctx, "¿LIBERA LA FASCIA?", 330, 990, NO, kx, "x")
        kc = ease((u - lt(2) - 3.0) / 0.5)
        chip(ctx, "SISTEMA NERVIOSO", 770, 990, LI, kc, "v")
    elif i == 3:
        # movilidad: pierna que sube en arco (flexión de cadera)
        px, py = 300, 900
        kk = ease((u - 0.1) / 0.5)
        ang0 = math.radians(62); ang1 = math.radians(66)
        g = ease(clamp((u - lt(3) - 2.0) / 1.6))
        osc = 0.04 * math.sin(t * 2.2) * (1 - g)
        ang = ang0 + (ang1 - ang0) * g + osc
        L = 360
        ctx.new_path(); ctx.arc_negative(px, py, L + 40, 0, -ang0); ctx.set_source_rgba(*TQ, 0.5 * kk); ctx.set_line_width(14); ctx.stroke()
        if g > 0:
            ctx.new_path(); ctx.arc_negative(px, py, L + 40, -ang0, -(ang0 + (ang1 - ang0) * g)); ctx.set_source_rgba(*LI, kk); ctx.set_line_width(14); ctx.stroke()
        ctx.move_to(px, py); ctx.line_to(px + L + 80, py); ctx.set_source_rgba(*WH, 0.35 * kk); ctx.set_line_width(3); ctx.stroke()
        ex, ey = px + math.cos(ang) * L, py - math.sin(ang) * L
        ctx.move_to(px, py); ctx.line_to(ex, ey); ctx.set_source_rgba(*TQ, kk); ctx.set_line_width(46); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.new_path(); ctx.arc(px, py, 20, 0, 6.283); ctx.set_source_rgba(*WH, kk); ctx.fill()
        kp = easeb((u - lt(3) - 3.4) / 0.5)
        if kp > 0:
            ctx.save(); ctx.translate(800, 780); ctx.scale(kp, kp)
            text(ctx, "≈ +4 %", 0, 0, F_BIG, 128, AM, 1, align="center")
            text(ctx, "MOVILIDAD", 0, 64, F_MONO, 32, WH, 1, align="center", bold=True); ctx.restore()
    elif i == 4:
        kd = ease((u - 0.1) / 0.5)
        dumbbell(ctx, 320, 640, 1.1, kd)
        jumper(ctx, 760, 720, 1.1, t, kd)
        kl = ease((u - lt(4) - 0.6) / 0.5)
        text(ctx, "FUERZA  +1,8 %", 320, 800, F_MONO, 30, WH, kl, align="center", bold=True)
        text(ctx, "SALTO  −1,9 %", 760, 800, F_MONO, 30, WH, kl, align="center", bold=True)
        kz = easeb((u - lt(4) - 2.2) / 0.5)
        if kz > 0:
            ctx.save(); ctx.translate(540, 970); ctx.scale(kz, kz)
            text(ctx, "≈ CASI NULO", 0, 0, F_BIG, 96, AM, 1, align="center"); ctx.restore()
    elif i == 5:
        kc = ease((u - 0.1) / 0.5)
        p = clamp((u - lt(5) - 0.4) / 2.6)
        series = [(soreness_sin, NO, p, False), (soreness_con, LI, clamp(p - 0.05), True)]
        line_chart(ctx, 210, 520, 660, 360, series, [(0, "0 H"), (1 / 3, "24 H"), (2 / 3, "48 H"), (1, "72 H")], "", "DOLOR", kc)
        kl = ease((u - lt(5) - 2.6) / 0.5)
        text(ctx, "— SIN RODILLO", 240, 560, F_MONO, 24, NO, kl, bold=True)
        text(ctx, "— CON RODILLO", 240, 596, F_MONO, 24, LI, kl, bold=True)
    elif i == 6:
        kk = ease((u - 0.1) / 0.5)
        fill = clamp((u - 0.3) / 2.4)
        for w in range(4):
            for dd in range(7):
                idx = w * 7 + dd
                on = idx / 28 < fill
                x = 225 + dd * 92; y = 470 + w * 78
                rrect(ctx, x, y, 76, 62, 12)
                ctx.set_source_rgba(*(MG if on else TQ), (0.35 if on else 0.06) * kk); ctx.fill_preserve()
                ctx.set_source_rgba(*(MG if on else TQ), 0.85 * kk); ctx.set_line_width(2.5); ctx.stroke()
        kr = ease((u - lt(6) - 2.4) / 0.5)
        text(ctx, "VELOCIDAD  =", 360, 870, F_MONO, 34, WH, kr, align="center", bold=True)
        text(ctx, "FUERZA  =", 760, 870, F_MONO, 34, WH, kr, align="center", bold=True)
        ke = easeb((u - lt(6) - 3.4) / 0.5)
        if ke > 0:
            ctx.save(); ctx.translate(540, 985); ctx.scale(ke, ke)
            text(ctx, "8 ESTUDIOS: SIN MEJORAS", 0, 0, F_BIG, 70, AM, 1, align="center"); ctx.restore()
    elif i == 7:
        kt = ease((u - 0.1) / 0.5)
        timer_ring(ctx, 320, 650, 140, clamp((u - lt(7) - 2.0) / 2.0), kt)
        kr = ease((u - lt(7) - 2.0) / 0.5)
        roller(ctx, 760, 610, 70, t * 2.5, kr)
        text(ctx, "POR MÚSCULO", 760, 750, F_MONO, 30, WH, kr, align="center", bold=True)
        kc = ease((u - lt(7) - 4.4) / 0.5)
        if kc > 0:
            rrect(ctx, 170, 880, 740, 110, 26)
            ctx.set_source_rgba(*LI, 0.10 * kc); ctx.fill_preserve(); ctx.set_source_rgba(*LI, 0.9 * kc); ctx.set_line_width(3); ctx.stroke()
            check(ctx, 230, 935, kc, LI, 28)
            text(ctx, "+ TUS SERIES DE CALENTAMIENTO", 280, 946, F_MONO, 30, WH, kc, bold=True)
    elif i == 8:
        leg_on_roller(ctx, 200, 640, 0.95, t, k, fascia=0.5)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 100, AM, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "MITO VS. REALIDAD", W / 2, 214, MG, k, 30)
        title(ctx, "EL RODILLO DE ESPUMA", WH, 380, 90, k)
    elif i == 1:
        pill(ctx, "EL MITO", W / 2, 214, NO, k, 32, filled=True)
        title(ctx, "LA FASCIA ES MUY RESISTENTE", WH, 380, 84, k)
        note(ctx, "ESQUEMA · MODELO MATEMÁTICO (FASCIA DEL MUSLO Y PLANTAR) · FUERZAS FUERA DEL RANGO NORMAL", k, 1072)
        src(ctx, "Chaudhry et al., J Am Osteopath Assoc 2008 · doi:10.7556/jaoa.2008.108.8.379", k, 1110)
    elif i == 2:
        pill(ctx, "REVISIÓN", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "MÁS NERVIOS QUE FASCIA", WH, 380, 90, k)
        note(ctx, "SIN PRUEBAS DE QUE «LIBERE» LA FASCIA · EFECTO PROBABLE: DOLOR Y TOLERANCIA AL ESTIRAMIENTO", k, 1072)
        src(ctx, "Behm y Wilke, Sports Med 2019 · doi:10.1007/s40279-019-01149-y", k, 1110)
    elif i == 3:
        pill(ctx, "METAANÁLISIS", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "ANTES DE ENTRENAR: MÁS MOVILIDAD", WH, 380, 80, k)
        note(ctx, "21 ESTUDIOS · MOVILIDAD +4 % · SPRINT +0,7 % (EFECTOS PEQUEÑOS) · ARCO: ESQUEMA", k, 1072)
        src(ctx, "Wiewelhove et al., Front Physiol 2019 · doi:10.3389/fphys.2019.00376", k, 1110)
    elif i == 4:
        pill(ctx, "LO QUE NO CAMBIA", W / 2, 214, MG, k, 30, filled=True)
        title(ctx, "NO TE QUITA FUERZA", WH, 380, 90, k)
        note(ctx, "MISMO METAANÁLISIS · EFECTOS DESPRECIABLES EN FUERZA Y SALTO", k, 1072)
        src(ctx, "Wiewelhove et al., Front Physiol 2019", k, 1110)
    elif i == 5:
        pill(ctx, "DESPUÉS DE ENTRENAR", W / 2, 214, LI, k, 30, filled=True)
        title(ctx, "UN POCO MENOS DE DOLOR", WH, 380, 90, k)
        note(ctx, "ESQUEMA · 16 ENSAYOS (515 PERSONAS): MENOS DOLOR PERCIBIDO A LAS 24–72 H", k, 1072)
        src(ctx, "Zhou et al., J Bodyw Mov Ther 2024 · doi:10.1016/j.jbmt.2024.10.009", k, 1110)
    elif i == 6:
        pill(ctx, "METAANÁLISIS", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "USARLO POR SEMANAS", WH, 380, 90, k)
        note(ctx, "PROGRAMAS DE MÁS DE 2 SEMANAS · SIN CAMBIOS SIGNIFICATIVOS EN RENDIMIENTO", k, 1072)
        src(ctx, "Konrad et al., Int J Environ Res Public Health 2022 · doi:10.3390/ijerph191811638", k, 1110)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, LI, k, 30, filled=True)
        title(ctx, "CÓMO USARLO", WH, 380, 90, k)
        note(ctx, "≈90 S/MÚSCULO: DOSIS MÍNIMA QUE ALIVIÓ EL DOLOR EN UNA REVISIÓN DE 22 ESTUDIOS", k, 1072)
        src(ctx, "Hughes y Ramer, Int J Sports Phys Ther 2019 · Warneke et al., J Sport Health Sci 2024", k, 1110)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 70 · RODILLO")
