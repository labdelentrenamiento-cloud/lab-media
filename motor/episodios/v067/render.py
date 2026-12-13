"""v067 · ¿Gritar te hace más fuerte? (grito / gruñido y fuerza máxima + APUESTA SÍ/NO,
serie TU CEREBRO TE ESCONDE FUERZA · paleta noche violeta + naranja grito + cian cerebro + ámbar)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.55, 0.22)   # naranja grito


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.085, 0.055, 0.135], [0.014, 0.010, 0.030])
from engine_ext import *
CY = ACC
SH = (1.0, 0.55, 0.22)    # grito (naranja)
BR = (0.40, 0.88, 1.0)    # cerebro (cian)
OK = (0.42, 1.0, 0.66)    # verde (suma)
NO = (1.0, 0.40, 0.50)    # rojo (no cambió)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def head(ctx, cx, cy, s, col, a, fill=0.06, open_m=1.0):
    """cabeza de perfil mirando a la derecha, boca abierta (grito)"""
    if a <= 0: return
    m = 34 * open_m
    ctx.new_path()
    ctx.move_to(cx - 40 * s, cy + 230 * s)
    ctx.curve_to(cx - 40 * s, cy + 170 * s, cx - 150 * s, cy + 130 * s, cx - 150 * s, cy)
    ctx.curve_to(cx - 150 * s, cy - 120 * s, cx - 60 * s, cy - 170 * s, cx + 20 * s, cy - 170 * s)
    ctx.curve_to(cx + 120 * s, cy - 170 * s, cx + 160 * s, cy - 90 * s, cx + 150 * s, cy - 20 * s)
    ctx.line_to(cx + 190 * s, cy + 50 * s)                        # nariz
    ctx.line_to(cx + 155 * s, cy + 62 * s)
    ctx.line_to(cx + 165 * s, cy + 72 * s)                        # labio sup.
    ctx.line_to(cx + 125 * s, cy + (88 + m * 0.4) * s)            # boca abierta
    ctx.line_to(cx + 160 * s, cy + (104 + m) * s)                 # labio inf.
    ctx.curve_to(cx + 150 * s, cy + (140 + m) * s, cx + 120 * s, cy + (150 + m) * s, cx + 70 * s, cy + (150 + m) * s)
    ctx.line_to(cx + 60 * s, cy + 230 * s)
    ctx.set_source_rgba(*col, fill * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()


def waves(ctx, x, y, t, col, a, n=3, r0=30, dr=34, rate=1.6, ang=0.6, lw=6):
    if a <= 0: return
    for j in range(n):
        ph = (t * rate + j / n) % 1.0
        r = r0 + ph * dr * n
        ctx.new_path(); ctx.arc(x, y, r, -ang, ang)
        ctx.set_source_rgba(*col, a * (1 - ph)); ctx.set_line_width(lw); ctx.stroke()


def bubble(ctx, cx, cy, w, h, col, a, label, tail=-1, size=44, fill=0.12):
    if a <= 0: return
    x0 = cx - w / 2; y0 = cy - h / 2
    rrect(ctx, x0, y0, w, h, h / 2.6)
    ctx.set_source_rgba(*col, fill * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    tx = cx + tail * w * 0.28
    ctx.move_to(tx - 22, y0 + h - 2); ctx.line_to(tx + tail * 34, y0 + h + 46); ctx.line_to(tx + 22, y0 + h - 2)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    sz = fit_size(ctx, label, F_BIG, size, w - 50)
    text(ctx, label, cx, cy + sz * 0.36, F_BIG, sz, WH, a, align="center")


def hbar(ctx, x0, y, wmax, frac, col, a, label, val, h=54):
    if a <= 0: return
    text(ctx, label, x0, y - 14, F_MONO, 24, WH, a, bold=True)
    rrect(ctx, x0, y, wmax, h, 12); ctx.set_source_rgba(*col, 0.08 * a); ctx.fill()
    if frac > 0.01:
        rrect(ctx, x0, y, wmax * frac, h, 12); ctx.set_source_rgba(*col, 0.85 * a); ctx.fill()
    text(ctx, val, x0 + wmax * frac + 16, y + h * 0.72, F_MONO, 28, col, a, bold=True)


def check(ctx, x, y, a, col=OK, r=30):
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 13, y + 2); ctx.line_to(x - 3, y + 13); ctx.line_to(x + 15, y - 11); ctx.stroke()


def cross(ctx, x, y, a, col=NO, r=30):
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 11, y - 11); ctx.line_to(x + 11, y + 11); ctx.move_to(x + 11, y - 11); ctx.line_to(x - 11, y + 11); ctx.stroke()


def arm(ctx, sx, sy, s, ang, col, a):
    """brazo esquemático: hombro (sx, sy), codo fijo, antebrazo que sube con ang (0 = horizontal)"""
    if a <= 0: return
    ex, ey = sx + 0 * s, sy + 190 * s                     # codo bajo el hombro
    hx, hy = ex + 200 * s * math.cos(-ang), ey + 200 * s * math.sin(-ang)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (x0, y0, x1, y1, w) in ((sx, sy, ex, ey, 64), (ex, ey, hx, hy, 52)):
        ctx.move_to(x0, y0); ctx.line_to(x1, y1)
        ctx.set_source_rgba(*col, 0.14 * a); ctx.set_line_width(w * s); ctx.stroke_preserve()
        ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    # bíceps
    ctx.save(); ctx.translate(sx + 30 * s, sy + 95 * s); ctx.scale(1, 1.9)
    ctx.new_path(); ctx.arc(0, 0, 26 * s, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    ctx.new_path(); ctx.arc(hx, hy, 30 * s, 0, 6.283); ctx.set_source_rgba(*col, 0.2 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    # cable al suelo (tensiómetro)
    ctx.move_to(hx, hy + 30 * s); ctx.line_to(hx, sy + 420 * s)
    ctx.set_source_rgba(*AM, 0.9 * a); ctx.set_line_width(4); ctx.set_dash([10, 8]); ctx.stroke(); ctx.set_dash([])
    rrect(ctx, hx - 40 * s, sy + 420 * s, 80 * s, 26 * s, 6); ctx.set_source_rgba(*AM, a); ctx.set_line_width(4); ctx.stroke()
    return hx, hy


def grip(ctx, cx, cy, s, squeeze, col, a):
    """dinamómetro de mano esquemático"""
    if a <= 0: return
    rrect(ctx, cx - 60 * s, cy - 150 * s, 120 * s, 300 * s, 30 * s)
    ctx.set_source_rgba(*col, 0.12 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    off = 40 * s * (1 - squeeze)
    rrect(ctx, cx + 70 * s + off, cy - 120 * s, 40 * s, 240 * s, 18 * s)
    ctx.set_source_rgba(*col, 0.22 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    for j in range(3):
        yy = cy - 70 * s + j * 70 * s
        ctx.move_to(cx + 60 * s, yy); ctx.line_to(cx + 70 * s + off, yy)
        ctx.set_source_rgba(*col, 0.6 * a); ctx.set_line_width(4); ctx.stroke()


def eye(ctx, cx, cy, s, pupil, col, a):
    if a <= 0: return
    ctx.new_path()
    ctx.move_to(cx - 120 * s, cy)
    ctx.curve_to(cx - 60 * s, cy - 80 * s, cx + 60 * s, cy - 80 * s, cx + 120 * s, cy)
    ctx.curve_to(cx + 60 * s, cy + 80 * s, cx - 60 * s, cy + 80 * s, cx - 120 * s, cy)
    ctx.set_source_rgba(*col, 0.08 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, cy, 50 * s, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, cy, 50 * s * pupil, 0, 6.283); ctx.set_source_rgba(*col, 0.85 * a); ctx.fill()


def bag(ctx, cx, top, s, t, hit, col, a):
    """saco de boxeo que se balancea con el golpe"""
    if a <= 0: return
    sw = 0.10 * hit * math.sin(t * 7)
    ctx.save(); ctx.translate(cx, top); ctx.rotate(sw)
    ctx.move_to(0, 0); ctx.line_to(0, 60 * s); ctx.set_source_rgba(*MU, a); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, -70 * s, 60 * s, 140 * s, 300 * s, 50 * s)
    ctx.set_source_rgba(*col, 0.12 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    for j in range(2):
        yy = (130 + j * 150) * s
        ctx.move_to(-70 * s, yy); ctx.line_to(70 * s, yy); ctx.set_source_rgba(*col, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
    if hit > 0:
        for j in range(3):
            ph = (t * 1.8 + j / 3) % 1
            ctx.new_path(); ctx.arc(-70 * s, 200 * s, 20 + ph * 90, 2.3, 3.98)
            ctx.set_source_rgba(*AM, hit * (1 - ph) * a); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        head(ctx, 430, 720, 1.25, BR, k, open_m=0.4 + 0.6 * ease((u - 0.6) / 0.4))
        brain(ctx, 405, 650, 0.55, t, ease((u - 0.3) / 0.5), col=BR, fire=0.4 + 0.5 * clamp((u - 1.0) / 2))
        kw = ease((u - 0.8) / 0.5)
        waves(ctx, 640, 850, t, SH, kw, n=4, r0=30, dr=36, rate=2.0, ang=0.7, lw=8)
        kb = easeb((u - 1.6) / 0.5)
        bubble(ctx, 770, 520, 280, 130, SH, kb, "¡AAAH!", tail=-1, size=64)
    elif i == 1:
        kl = easeb((u - 0.2) / 0.5); kr = easeb((u - 0.9) / 0.5)
        bubble(ctx, 300, 640, 320, 160, OK, kl, "SÍ SUMA", tail=1, size=62)
        bubble(ctx, 780, 640, 320, 160, NO, kr, "NO SUMA", tail=-1, size=62)
        kv = ease((u - 1.4) / 0.4)
        big(ctx, "VS", 540, 870, 110, AM, kv, 200)
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA SÍ O NO" + cur, 540, 1040, F_MONO, 34, AM, ease((u - 1.8) / 0.4), align="center", bold=True)
    elif i == 2:
        ka = ease((u - 0.1) / 0.5)
        up = 0.25 + 0.35 * ease(clamp((u - lt(2) - 2.2) / 1.0))
        arm(ctx, 300, 540, 1.0, up, BR, ka)
        k1 = ease((u - lt(2) - 0.2) / 0.5)
        big(ctx, "1961", 760, 600, 120, MU, k1, 300)
        kb = ease((u - lt(2) - 1.8) / 0.5)
        g = clamp((u - lt(2) - 2.4) / 1.2)
        hbar(ctx, 600, 740, 300, 0.75 * kb, MU, kb, "SIN GRITO", "100")
        hbar(ctx, 600, 850, 300, (0.75 + 0.09 * ease(g)) * kb, SH, kb, "GRITANDO", "112" if g > 0.95 else "")
        kp = easeb((u - lt(2) - 3.6) / 0.5)
        if kp > 0:
            ctx.save(); ctx.translate(750, 1000); ctx.scale(kp, kp)
            text(ctx, "≈ +12 %", 0, 0, F_BIG, 90, AM, 1, align="center"); ctx.restore()
    elif i == 3:
        kg = ease((u - 0.1) / 0.5)
        sq = 0.5 + 0.5 * abs(math.sin(t * 2.2))
        grip(ctx, 260, 700, 1.0, sq, BR, kg)
        waves(ctx, 420, 520, t, SH, ease((u - lt(3) - 2.4) / 0.4), n=3, r0=20, dr=24, rate=2.2, ang=0.6)
        kb = ease((u - lt(3) - 1.0) / 0.5)
        g = clamp((u - lt(3) - 3.0) / 1.2)
        hbar(ctx, 460, 660, 360, 0.66 * kb, MU, kb, "SIN GRITO", "260 N")
        hbar(ctx, 460, 780, 360, (0.66 + 0.11 * ease(g)) * kb, SH, kb, "GRITANDO", "304 N" if g > 0.95 else "")
        kp = easeb((u - lt(3) - 4.4) / 0.5)
        if kp > 0:
            ctx.save(); ctx.translate(650, 960); ctx.scale(kp, kp)
            text(ctx, "≈ +15 %", 0, 0, F_BIG, 100, AM, 1, align="center"); ctx.restore()
    elif i == 4:
        kb = ease((u - 0.1) / 0.5)
        brain(ctx, 300, 640, 0.75, t, kb, col=BR, fire=0.5 + 0.5 * clamp((u - 0.8) / 1.5))
        # freno que baja
        fr = 1.0 - 0.45 * ease(clamp((u - lt(4) - 0.6) / 1.6))
        kf = ease((u - lt(4) - 0.4) / 0.5)
        text(ctx, "FRENO", 300, 860, F_MONO, 26, WH, kf, align="center", bold=True)
        rrect(ctx, 160, 880, 280, 40, 10); ctx.set_source_rgba(*NO, 0.10 * kf); ctx.fill()
        rrect(ctx, 160, 880, 280 * fr, 40, 10); ctx.set_source_rgba(*NO, 0.85 * kf); ctx.fill()
        ke = ease((u - lt(4) - 2.6) / 0.5)
        pu = 0.45 + 0.17 * ease(clamp((u - lt(4) - 3.0) / 1.2))
        eye(ctx, 770, 660, 1.1, pu, AM, ke)
        text(ctx, "PUPILA", 770, 800, F_MONO, 26, WH, ke, align="center", bold=True)
        text(ctx, "MÁS GRANDE", 770, 840, F_MONO, 24, AM, ke, align="center", bold=True)
    elif i == 5:
        kb = ease((u - 0.1) / 0.5)
        hit = clamp((u - lt(5) - 0.4) / 0.6)
        bag(ctx, 280, 470, 1.0, t, hit, BR, kb)
        kv = clamp((u - lt(5) - 1.6) / 1.0)
        vbars(ctx, [("GOLPE\n+9–10 %", 0.95, SH), ("PATADA\n+5–10 %", 0.75, AM)], 500, 960, 150, 60, 360, kv, 1.0, 24)
    elif i == 6:
        kk = ease((u - 0.1) / 0.4)
        text(ctx, "SUMÓ", 300, 560, F_BIG, 60, OK, kk, align="center")
        text(ctx, "NO CAMBIÓ", 780, 560, F_BIG, 60, NO, kk, align="center")
        for j, s in enumerate(("AGARRE", "BRAZO", "GOLPES")):
            kj = ease((u - lt(6) - 0.6 - j * 0.4) / 0.5)
            check(ctx, 200, 660 + j * 100, kj)
            text(ctx, s, 250, 672 + j * 100, F_MONO, 30, WH, kj, bold=True)
        for j, s in enumerate(("PESO MUERTO", "LANZAMIENTO")):
            kj = ease((u - lt(6) - 3.6 - j * 0.9) / 0.5)
            cross(ctx, 630, 660 + j * 100, kj)
            text(ctx, s, 680, 672 + j * 100, F_MONO, 28, WH, kj, bold=True)
        ctx.move_to(560, 520); ctx.line_to(560, 940); ctx.set_source_rgba(*MU, 0.4 * kk); ctx.set_line_width(2); ctx.stroke()
    elif i == 7:
        kk = ease((u - 0.1) / 0.5)
        barbell_icon(ctx, 540, 690, t, kk)
        kb = easeb((u - 0.6) / 0.5)
        bubble(ctx, 540, 480, 240, 120, SH, kb, "¡HA!", tail=-1, size=64)
        for j, s in enumerate(("INTENTO MÁS PESADO", "GRITO CORTO", "AVISA AL DE AL LADO")):
            kj = ease((u - lt(7) - 0.6 - j * 1.2) / 0.5)
            check(ctx, 270, 1010 + j * 66, kj, r=24)
            text(ctx, s, 315, 1021 + j * 66, F_MONO, 28, WH, kj, bold=True)
    elif i == 8:
        head(ctx, 460, 660, 0.95, BR, k, open_m=0.8)
        waves(ctx, 600, 760, t, SH, k, n=3, r0=26, dr=28)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 100, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "TU CEREBRO TE ESCONDE FUERZA", W / 2, 214, BR, k, 30)
        title(ctx, "¿GRITAR TE HACE MÁS FUERTE?", WH, 380, 90, k)
        note(ctx, "ESQUEMA · GRITO DURANTE UN ESFUERZO MÁXIMO", k, 1120)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿EL GRITO SUMA FUERZA?", WH, 380, 96, k)
    elif i == 2:
        pill(ctx, "EL PRIMER EXPERIMENTO", W / 2, 214, BR, k, 30, filled=True)
        title(ctx, "UN GRITO EN PLENO ESFUERZO", WH, 380, 84, k)
        note(ctx, "ESQUEMA · FLEXIÓN DE CODO · FUERZA SIN GRITO = 100", k, 1072)
        src(ctx, "Ikai y Steinhaus, J Appl Physiol 1961 · doi:10.1152/jappl.1961.16.1.157", k, 1110)
    elif i == 3:
        pill(ctx, "ESTUDIO EXPLICADO", W / 2, 214, SH, k, 30, filled=True)
        title(ctx, "APRETAR GRITANDO", WH, 380, 96, k)
        note(ctx, "19 JÓVENES · DINAMÓMETRO DE MANO · FUERZA MÁXIMA PROMEDIO", k, 1072)
        src(ctx, "Takarada y Nozaki, Sci Rep 2021 · doi:10.1038/s41598-021-97949-2", k, 1110)
    elif i == 4:
        pill(ctx, "QUÉ PASÓ POR DENTRO", W / 2, 214, BR, k, 30, filled=True)
        title(ctx, "TU CEREBRO SUELTA EL FRENO", WH, 380, 86, k)
        note(ctx, "ESQUEMA · MENOS INHIBICIÓN EN LA CORTEZA MOTORA · PUPILA +12 %", k, 1072)
        src(ctx, "Takarada y Nozaki, Sci Rep 2021 y 2022 · doi:10.1038/s41598-022-20643-4", k, 1110)
    elif i == 5:
        pill(ctx, "ARTES MARCIALES", W / 2, 214, SH, k, 30, filled=True)
        title(ctx, "GRUÑIR AL GOLPEAR", WH, 380, 96, k)
        note(ctx, "24 ARTISTAS MARCIALES · POTENCIA VS. EXHALAR O AGUANTAR EL AIRE", k, 1072)
        src(ctx, "Sawyer et al., Sci J Sport Perform 2025 · doi:10.55860/PJWI5346", k, 1110)
    elif i == 6:
        pill(ctx, "LA RESPUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "SÍ, PERO NO SIEMPRE", WH, 380, 100, k)
        note(ctx, "PESO MUERTO ISOMÉTRICO: 31 HOMBRES · LANZAMIENTO: 24 ARTISTAS MARCIALES", k, 1072)
        src(ctx, "Morales et al., Percept Mot Skills 1999 · doi:10.2466/pms.1999.89.1.233 · Sawyer et al. 2025", k, 1110)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, OK, k, 30, filled=True)
        title(ctx, "TU GRITO PARA EL INTENTO DURO", WH, 380, 84, k)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 67 · EL GRITO")
