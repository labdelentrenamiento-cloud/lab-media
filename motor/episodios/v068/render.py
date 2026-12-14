"""v068 · ¿Bandas elásticas o pesas? (comparación de fuerza: metaanálisis, flexiones con banda vs. press,
mayores, curva de tensión y sentadilla) · serie EN CASA VS. GIMNASIO · paleta noche verde azulado + magenta banda
+ cian pesas + ámbar
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.36, 0.78)   # magenta banda


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.030, 0.105, 0.110], [0.006, 0.022, 0.026])
from engine_ext import *
CY = ACC
BD = (1.0, 0.36, 0.78)    # banda (magenta)
PW = (0.36, 0.90, 1.0)    # pesas (cian)
OK = (0.42, 1.0, 0.66)    # verde
NO = (1.0, 0.42, 0.45)    # rojo


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def band(ctx, x0, y0, x1, y1, slack, col, a, lw=16):
    """banda elástica entre dos puntos; slack > 0 la deja colgando (floja)"""
    if a <= 0: return
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    if ny < 0: nx, ny = -nx, -ny
    cx, cy = mx + nx * slack, my + ny * slack
    thin = lw * (1.0 - 0.45 * clamp(1 - slack / 60))   # más delgada cuando se estira
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(x0, y0); ctx.curve_to(cx, cy, cx, cy, x1, y1)
    ctx.set_source_rgba(*col, 0.22 * a); ctx.set_line_width(thin * 2.2); ctx.stroke_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(thin); ctx.stroke()
    for (x, y) in ((x0, y0), (x1, y1)):
        rrect(ctx, x - 34, y - 14, 68, 28, 12)
        ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve(); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(3); ctx.stroke()


def dumbbell(ctx, cx, cy, s, col, a, ang=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang); ctx.scale(s, s)
    ctx.move_to(-90, 0); ctx.line_to(90, 0); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(14); ctx.stroke()
    for sg in (-1, 1):
        for k, (h, w) in enumerate([(130, 34), (100, 26)]):
            x = sg * (70 + k * 34)
            rrect(ctx, x - w / 2, -h / 2, w, h, 8)
            ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def doc(ctx, x, y, col, a):
    if a <= 0: return
    rrect(ctx, x - 34, y - 44, 68, 88, 8)
    ctx.set_source_rgba(*col, 0.12 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(3); ctx.stroke()
    for j in range(3):
        ctx.move_to(x - 20, y - 20 + j * 18); ctx.line_to(x + 20 - (j == 2) * 14, y - 20 + j * 18)
        ctx.set_source_rgba(*col, 0.7 * a); ctx.set_line_width(3); ctx.stroke()


def hbar(ctx, x0, y, wmax, frac, col, a, label, val, h=54):
    if a <= 0: return
    text(ctx, label, x0, y - 14, F_MONO, 24, WH, a, bold=True)
    rrect(ctx, x0, y, wmax, h, 12); ctx.set_source_rgba(*col, 0.08 * a); ctx.fill()
    if frac > 0.01:
        rrect(ctx, x0, y, wmax * frac, h, 12); ctx.set_source_rgba(*col, 0.85 * a); ctx.fill()
    if val:
        text(ctx, val, x0 + wmax * frac + 16, y + h * 0.72, F_MONO, 28, col, a, bold=True)


def check(ctx, x, y, a, col=OK, r=30):
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 13, y + 2); ctx.line_to(x - 3, y + 13); ctx.line_to(x + 15, y - 11); ctx.stroke()


def scale_icon(ctx, cx, cy, tilt, a):
    """balanza: tilt 0 = equilibrio"""
    if a <= 0: return
    ctx.move_to(cx, cy); ctx.line_to(cx, cy + 260); ctx.set_source_rgba(*WH, 0.8 * a); ctx.set_line_width(6); ctx.stroke()
    ctx.move_to(cx - 90, cy + 260); ctx.line_to(cx + 90, cy + 260); ctx.stroke()
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(tilt)
    ctx.move_to(-260, 0); ctx.line_to(260, 0); ctx.set_source_rgba(*AM, a); ctx.set_line_width(7); ctx.stroke()
    ctx.restore()
    ctx.new_path(); ctx.arc(cx, cy, 12, 0, 6.283); ctx.set_source_rgba(*AM, a); ctx.fill()
    pts = []
    for sg in (-1, 1):
        px = cx + sg * 260 * math.cos(tilt); py = cy + sg * 260 * math.sin(tilt)
        ctx.move_to(px, py); ctx.line_to(px - 60, py + 110); ctx.move_to(px, py); ctx.line_to(px + 60, py + 110)
        ctx.set_source_rgba(*WH, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
        ctx.new_path(); ctx.arc(px, py + 110, 70, 0.05 * math.pi, 0.95 * math.pi)
        ctx.set_source_rgba(*AM, 0.15 * a); ctx.fill_preserve(); ctx.set_source_rgba(*AM, a); ctx.set_line_width(4); ctx.stroke()
        pts.append((px, py + 110))
    return pts


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        st = 0.5 + 0.5 * math.sin(t * 2.6)
        kb = ease((u - 0.1) / 0.5)
        band(ctx, 300, 1000, 300, 600 - 140 * st * kb, 70 * (1 - st), BD, kb, 18)
        kd = ease((u - 0.6) / 0.5)
        dumbbell(ctx, 760, 760 - 60 * abs(math.sin(t * 2.2)), 1.1, PW, kd)
        kv = easeb((u - 1.2) / 0.5)
        big(ctx, "VS", 545, 800, 120, AM, kv, 200)
        text(ctx, "BANDA", 300, 1060 - 20, F_MONO, 30, BD, kb, align="center", bold=True)
        text(ctx, "PESAS", 760, 920, F_MONO, 30, PW, kd, align="center", bold=True)
    elif i == 1:
        kk = ease((u - 0.1) / 0.5)
        for j in range(8):
            kj = easeb((u - 0.3 - j * 0.22) / 0.4)
            doc(ctx, 230 + (j % 4) * 207, 560 + (j // 4) * 130, AM, kj)
        kc = ease((u - lt(1) - 1.8) / 0.5)
        band(ctx, 160, 930, 420, 930, 40 * (0.5 + 0.5 * math.sin(t * 3)), BD, kc, 14)
        text(ctx, "BANDAS", 290, 1010, F_MONO, 28, BD, kc, align="center", bold=True)
        big(ctx, "VS", 540, 950, 70, WH, kc, 120)
        dumbbell(ctx, 770, 920, 0.8, PW, kc)
        text(ctx, "MÁQUINAS Y MANCUERNAS", 760, 1010, F_MONO, 22, PW, kc, align="center", bold=True)
    elif i == 2:
        ks = ease((u - 0.1) / 0.5)
        tilt = 0.18 * math.sin(t * 3) * (1 - ease(clamp((u - 0.6) / 1.6)))
        pts = scale_icon(ctx, 540, 520, tilt, ks)
        if pts:
            band(ctx, pts[0][0] - 50, pts[0][1] - 16, pts[0][0] + 50, pts[0][1] - 16, 18, BD, ks, 10)
            dumbbell(ctx, pts[1][0], pts[1][1] - 24, 0.45, PW, ks)
        ke = easeb((u - lt(2) - 2.6) / 0.5)
        if ke > 0:
            ctx.save(); ctx.translate(540, 960); ctx.scale(ke, ke)
            text(ctx, "EMPATE", 0, 0, F_BIG, 110, AM, 1, align="center"); ctx.restore()
    elif i == 3:
        kk = ease((u - 0.1) / 0.5)
        g = ease(clamp((u - lt(3) - 3.0) / 2.0))
        hbar(ctx, 200, 600, 520, 0.30 + 0.45 * g * kk, PW, kk, "PRESS DE BANCA", "")
        hbar(ctx, 200, 740, 520, 0.30 + 0.44 * g * kk, BD, kk, "FLEXIONES CON BANDA", "")
        kt = ease((u - lt(3) - 0.6) / 0.5)
        big(ctx, "5 SEMANAS", 540, 920, 80, WH, kt, 600)
        kp = easeb((u - lt(3) - 5.4) / 0.5)
        if kp > 0:
            ctx.save(); ctx.translate(540, 1010); ctx.scale(kp, kp)
            text(ctx, "FUERZA: CASI IGUAL", 0, 0, F_BIG, 64, AM, 1, align="center"); ctx.restore()
    elif i == 4:
        kv = clamp((u - lt(4) - 2.4) / 1.6)
        items = [("MÁQUINAS\n1,34", 1.34 / 1.4, PW), ("PESO LIBRE\n1,15", 1.15 / 1.4, PW),
                 ("BANDAS\n0,93", 0.93 / 1.4, BD), ("CUERPO\n0,71", 0.71 / 1.4, MU)]
        vbars(ctx, items, 185, 960, 150, 40, 400, kv, 1.0, 22)
    elif i == 5:
        kc = ease((u - 0.1) / 0.5)
        up = clamp((u - lt(5) - 0.8) / 3.2)
        line_chart(ctx, 200, 520, 680, 380,
                   [(lambda x: 0.55, PW, up, False), (lambda x: 0.08 + 0.85 * x ** 1.15, BD, up, True)],
                   [(0.0, "INICIO"), (1.0, "FINAL")], "RECORRIDO", "RESISTENCIA", kc)
        kl = ease((u - lt(5) - 1.2) / 0.5)
        text(ctx, "PESAS: PAREJO", 380, 666, F_MONO, 26, PW, kl, align="center", bold=True)
        kb = ease((u - lt(5) - 3.4) / 0.5)
        text(ctx, "BANDA", 820, 520, F_MONO, 28, BD, kb, align="right", bold=True)
        ka = ease((u - lt(5) - 1.8) / 0.5)
        text(ctx, "CASI NADA", 225, 785, F_MONO, 24, BD, ka, align="left", bold=True)
    elif i == 6:
        kk = ease((u - 0.1) / 0.5)
        leg(ctx, 260, 470, 0.75, kk, PW, 0.10, 1.2)
        leg(ctx, 820, 470, 0.75, kk, BD, 0.04, 1.2)
        text(ctx, "BARRA", 260, 950, F_MONO, 28, PW, kk, align="center", bold=True)
        text(ctx, "BANDA", 820, 950, F_MONO, 28, BD, kk, align="center", bold=True)
        g = ease(clamp((u - lt(6) - 2.2) / 1.6))
        fiber_bundle(ctx, 430, 560, 220, 150, 9, 0.95 * g, t, kk, col_on=PW, col_off=MU)
        fiber_bundle(ctx, 430, 760, 220, 150, 9, 0.45 * g, t, kk, col_on=BD, col_off=MU)
        kq = ease((u - lt(6) - 1.2) / 0.5)
        text(ctx, "CUÁDRICEPS", 540, 530, F_MONO, 24, WH, kq, align="center", bold=True)
    elif i == 7:
        kk = ease((u - 0.1) / 0.5)
        st = 0.5 + 0.5 * math.sin(t * 2.8)
        band(ctx, 540, 860, 540, 520 - 60 * st, 50 * (1 - st), BD, kk, 18)
        for j, s in enumerate(("CERCA DEL FALLO", "TE SOBRAN REPS: BANDA MÁS DURA", "O ACÓRTALA")):
            kj = ease((u - lt(7) - 0.6 - j * 1.4) / 0.5)
            check(ctx, 200, 950 + j * 62, kj, r=22)
            text(ctx, s, 240, 960 + j * 62, F_MONO, 27, WH, kj, bold=True)
    elif i == 8:
        st = 0.5 + 0.5 * math.sin(t * 2.6)
        band(ctx, 340, 860, 340, 560 - 80 * st, 50 * (1 - st), BD, k, 16)
        dumbbell(ctx, 740, 700, 1.0, PW, k)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 100, AM, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "EN CASA VS. GIMNASIO", W / 2, 214, BD, k, 30)
        title(ctx, "¿BANDAS O PESAS?", WH, 380, 100, k)
        note(ctx, "¿CUÁL TE HACE MÁS FUERTE?", k, 1120)
    elif i == 1:
        pill(ctx, "METAANÁLISIS", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "8 ESTUDIOS FRENTE A FRENTE", WH, 380, 86, k)
        src(ctx, "Lopes et al., SAGE Open Med 2019 · doi:10.1177/2050312119831116", k, 1110)
    elif i == 2:
        pill(ctx, "EL RESULTADO", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "PIERNAS Y BRAZOS: SIN GANADOR", WH, 380, 80, k)
        note(ctx, "FUERZA MÁXIMA · SIN DIFERENCIAS SIGNIFICATIVAS ENTRE MÉTODOS", k, 1072)
        src(ctx, "Lopes et al., SAGE Open Med 2019 (corrección 2020)", k, 1110)
    elif i == 3:
        pill(ctx, "ESTUDIO EXPLICADO", W / 2, 214, BD, k, 30, filled=True)
        title(ctx, "FLEXIONES CON BANDA VS. PRESS", WH, 380, 80, k)
        note(ctx, "ESQUEMA · 30 ESTUDIANTES · 6RM · AMBOS GRUPOS MEJORARON ENTRE 14 Y 22 %", k, 1072)
        src(ctx, "Calatayud et al., J Strength Cond Res 2015 · doi:10.1519/JSC.0000000000000589", k, 1110)
    elif i == 4:
        pill(ctx, "PERSONAS MAYORES", W / 2, 214, PW, k, 30, filled=True)
        title(ctx, "102 ENSAYOS · 4.754 PERSONAS", WH, 380, 82, k)
        note(ctx, "EFECTO EN FUERZA VS. NO ENTRENAR (SMD) · TODOS MEJORARON", k, 1072)
        src(ctx, "Wiedenmann et al., Gerontology 2025 · doi:10.1159/000546346", k, 1110)
    elif i == 5:
        pill(ctx, "LA TRAMPA", W / 2, 214, NO, k, 32, filled=True)
        title(ctx, "LA BANDA NO PESA PAREJO", WH, 380, 90, k)
        note(ctx, "ESQUEMA · LA TENSIÓN SUBE A MEDIDA QUE LA BANDA SE ESTIRA", k, 1072)
    elif i == 6:
        pill(ctx, "SENTADILLA", W / 2, 214, PW, k, 30, filled=True)
        title(ctx, "MENOS TRABAJO EN EL MUSLO", WH, 380, 86, k)
        note(ctx, "ESQUEMA · 29 PERSONAS · ACTIVACIÓN MUSCULAR (EMG) BANDA VS. BARRA", k, 1072)
        src(ctx, "Iversen et al., Eur J Sport Sci 2017 · doi:10.1080/17461391.2017.1337229", k, 1110)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, OK, k, 30, filled=True)
        title(ctx, "CÓMO SACARLE FUERZA A TU BANDA", WH, 380, 80, k)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 68 · BANDAS VS. PESAS")
