"""v079 · ¿Flexiones o press de banca: cuál te da más pecho? (comparación práctica · serie CASA VS. GYM)
Fuentes verificadas en PubMed:
- Kikuchi & Nakazato 2017, J Exerc Sci Fit 15(1):37-42 (doi:10.1016/j.jesf.2017.06.003): 18 hombres, 8 semanas, 2 veces/semana,
  3 series al fallo; press de banca al 40 % 1RM vs. flexiones ajustadas (p. ej., de rodillas) a la misma carga. Grosor del pectoral
  y del tríceps aumentó en ambos grupos; 1RM en press: +5 kg (press) vs. +3,1 kg (flexiones). "Comparably effective".
- Calatayud et al. 2015, J Strength Cond Res 29(1):246-253 (doi:10.1519/JSC.0000000000000589): 30 universitarios con experiencia
  avanzada; 5 semanas; press 6RM vs. flexiones con banda elástica 6RM (EMG similar) → ganancias de fuerza similares (1RM y 6RM).
- Ebben et al. 2011, J Strength Cond Res 25(10):2891-2894 (doi:10.1519/JSC.0b013e31820c8587): fuerza de reacción como % del peso:
  manos elevadas 61 cm 41 %, rodillas 49 %, manos 30 cm 55 %, normal 64 %, pies 30 cm 70 %, pies 61 cm 74 %.
- Kotarsky et al. 2018, J Strength Cond Res 32(3):651-659 (doi:10.1519/JSC.0000000000002345): flexiones progresivas 4 semanas
  mejoraron el 1RM en press igual que el press; las flexiones mejoraron más en flexiones (especificidad).
Serie CASA VS. GYM · paleta vino noche + turquesa (HUD) + lima (flexiones) + lavanda (press) + ámbar
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.35, 0.95, 0.88)   # turquesa (HUD)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.088, 0.030, 0.050], [0.018, 0.006, 0.014])
from engine_ext import *
CY = ACC
FX = (0.72, 1.0, 0.36)    # lima: flexiones
PR = (0.74, 0.64, 1.0)    # lavanda: press de banca


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1130):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1092, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def pop(ctx, s, x, y, size, col, k, sub=None, subcol=WH):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    text(ctx, s, 0, 0, F_BIG, size, col, 1, align="center")
    if sub: text(ctx, sub, 0, 56, F_MONO, 30, subcol, 1, align="center", bold=True)
    ctx.restore()


# ------------------------------------------------------------------ módulos del episodio
def _elbow(S, Hd, l, prefer):
    dx, dy = Hd[0] - S[0], Hd[1] - S[1]; d = math.hypot(dx, dy)
    d = min(d, 2 * l - 0.5)
    mx, my = (S[0] + Hd[0]) / 2, (S[1] + Hd[1]) / 2
    h = math.sqrt(max(l * l - (d / 2) ** 2, 0))
    nx, ny = -dy / max(d, 1e-6), dx / max(d, 1e-6)
    if prefer(nx, ny) < prefer(-nx, -ny): nx, ny = -nx, -ny
    return (mx + nx * h, my + ny * h)


def _limb(ctx, pts, col, a, w=9):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*col, 0.16 * a); ctx.set_line_width(w * 3.4); ctx.stroke_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(w); ctx.stroke()


def _head(ctx, x, y, r, col, a):
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283)
    ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()


def chest_glow(ctx, x, y, col, a, r=46):
    if a <= 0: return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, 0.75 * a); g.add_color_stop_rgba(1, *col, 0)
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source(g); ctx.fill()


def pushup(ctx, cx, ground, s, ph, col, a, mode="normal", band=False, glow=0.0):
    """flexión de perfil. ph 0 = arriba, 1 = abajo. mode: normal | knees | feet (pies en alto)"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, ground); ctx.scale(s, s)
    ctx.move_to(-300, 0); ctx.line_to(220, 0); ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    hand = (130, 0)
    sy = -150 + 92 * ph
    S = (128, sy)
    if mode == "feet":
        ctx.rectangle(-290, -70, 90, 70); ctx.set_source_rgba(*AM, 0.12 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*AM, 0.9 * a); ctx.set_line_width(4); ctx.stroke()
        foot = (-250, -78)
    else:
        foot = (-250, -8)
    if mode == "knees":
        knee = (-110, -10)
        hip = (S[0] + (knee[0] - S[0]) * 0.5, S[1] + (knee[1] - S[1]) * 0.5 + 4)
        _limb(ctx, [S, hip, knee], col, a, 14)
        _limb(ctx, [knee, (-200, -62)], col, a, 9)
    else:
        hip = (S[0] + (foot[0] - S[0]) * 0.47, S[1] + (foot[1] - S[1]) * 0.47)
        _limb(ctx, [S, hip], col, a, 14)
        _limb(ctx, [hip, foot], col, a, 10)
    E = _elbow(S, hand, 80, lambda nx, ny: -nx)
    _limb(ctx, [S, E, hand], col, a, 9)
    bx, by = foot[0] - S[0], foot[1] - S[1]; bl = math.hypot(bx, by)
    _head(ctx, S[0] - bx / bl * 52, S[1] - by / bl * 52 - 10, 27, col, a)
    chest_glow(ctx, S[0] - 18, S[1] + 18, AM, glow)
    if band:
        bp = (S[0] + (hip[0] - S[0]) * 0.42, S[1] + (hip[1] - S[1]) * 0.42 - 16)
        ctx.move_to(hand[0] - 4, -2); ctx.curve_to(hand[0] - 4, S[1] - 70, bp[0] + 70, bp[1] - 50, bp[0], bp[1])
        ctx.set_source_rgba(*AM, 0.2 * a); ctx.set_line_width(20); ctx.stroke_preserve()
        ctx.set_source_rgba(*AM, a); ctx.set_line_width(7); ctx.stroke()
    ctx.restore()


def bench(ctx, cx, ground, s, ph, col, a, glow=0.0):
    """press de banca de perfil. ph 0 = barra arriba, 1 = abajo"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, ground); ctx.scale(s, s)
    ctx.move_to(-280, 0); ctx.line_to(220, 0); ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    rrect(ctx, -170, -126, 300, 26, 10); ctx.set_source_rgba(*MU, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*MU, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
    for x in (-140, 100):
        ctx.move_to(x, -100); ctx.line_to(x, 0); ctx.set_source_rgba(*MU, 0.9 * a); ctx.set_line_width(5); ctx.stroke()
    S = (55, -150); hip = (-125, -146)
    _limb(ctx, [S, hip], col, a, 14)
    knee = (-215, -178); foot = (-235, -6)
    _limb(ctx, [hip, knee, foot], col, a, 10)
    _head(ctx, 142, -158, 27, col, a)
    hy = -150 - (70 + 105 * (1 - ph))
    hand = (55, hy)
    E = _elbow(S, hand, 80, lambda nx, ny: ny - 0.3 * nx)
    _limb(ctx, [S, E, hand], col, a, 9)
    ctx.new_path(); ctx.arc(hand[0], hand[1], 50, 0, 6.283); ctx.set_source_rgba(*col, 0.12 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()
    ctx.new_path(); ctx.arc(hand[0], hand[1], 12, 0, 6.283); ctx.set_source_rgba(*WH, a); ctx.fill()
    chest_glow(ctx, S[0] - 20, S[1] - 14, AM, glow)
    ctx.restore()


def rep(t, speed=1.0):
    """fase de repetición suave 0→1→0"""
    return 0.5 - 0.5 * math.cos(t * speed * 2.4)


def hbar(ctx, y, frac, col, k, lab, val):
    x0 = 170; wmax = 740
    ww = wmax * frac * k
    rrect(ctx, x0, y, max(ww, 10), 64, 32); ctx.set_source_rgba(*col, 0.25 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    text(ctx, lab, x0, y - 18, F_MONO, 26, col, k, bold=True)
    if k > 0.6: text(ctx, val, x0 + ww - 24, y + 45, F_MONO, 28, WH, k, align="right", bold=True)


def check(ctx, x, y, col, a, r=18):
    if a <= 0: return
    ctx.move_to(x - r, y); ctx.line_to(x - r * 0.3, y + r * 0.7); ctx.line_to(x + r, y - r * 0.8)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def equal_row(ctx, y, lab, k):
    if k <= 0: return
    text(ctx, lab, 300, y, F_BIG, 60, WH, k, align="center")
    check(ctx, 560, y - 22, FX, k); text(ctx, "FLEX.", 560, y + 30, F_MONO, 24, FX, k, align="center", bold=True)
    text(ctx, "≈", 690, y, F_BIG, 70, AM, k, align="center")
    check(ctx, 820, y - 22, PR, k); text(ctx, "PRESS", 820, y + 30, F_MONO, 24, PR, k, align="center", bold=True)


def card(ctx, x, y, w, h, col, k, head, sub):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 56, w - 40)
    text(ctx, head, x + w / 2, y + 72, F_BIG, sz, WH, k, align="center")
    sz2 = fit_size(ctx, sub, F_MONO, 24, w - 30, True)
    text(ctx, sub, x + w / 2, y + 118, F_MONO, sz2, col, k, align="center", bold=True)


def box(ctx, x, y, w, h, col, k):
    rrect(ctx, x, y, w, h, 26); ctx.set_source_rgba(*col, 0.07 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.85 * k); ctx.set_line_width(4); ctx.stroke()


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        pushup(ctx, 290, 720, 0.78, rep(t), FX, k, glow=0.5 * k)
        bench(ctx, 790, 720, 0.78, rep(t + 0.6), PR, ease((u - 0.3) / 0.4), glow=0.5 * k)
        pop(ctx, "VS", 540, 610, 90, AM, easeb((u - 0.5) / 0.5))
        pop(ctx, "¿MÁS PECHO?", 540, 960, 80, AM, easeb((u - lt(0) - 2.6) / 0.5))
    elif i == 1:
        pushup(ctx, 560, 660, 0.95, rep(t), FX, k, glow=0.4)
        k1 = ease((u - lt(1) - 0.6) / 0.9); k2 = ease((u - lt(1) - 3.6) / 0.9)
        hbar(ctx, 780, 0.64, FX, k1, "FLEXIÓN NORMAL", "64 %")
        hbar(ctx, 930, 0.49, CY, k2, "DE RODILLAS", "49 %")
    elif i == 2:
        k1 = ease((u - lt(2) - 1.6) / 0.6); k2 = ease((u - lt(2) - 2.6) / 0.6)
        box(ctx, 150, 470, 380, 400, FX, k1); box(ctx, 550, 470, 380, 400, PR, k2)
        pushup(ctx, 345, 700, 0.6, rep(t), FX, k1, mode="knees")
        bench(ctx, 750, 700, 0.6, rep(t + 0.6), PR, k2)
        text(ctx, "FLEXIONES", 340, 800, F_BIG, 50, FX, k1, align="center")
        text(ctx, "PRESS 40 % 1RM", 740, 800, F_BIG, 50, PR, k2, align="center")
        k3 = ease((u - lt(2) - 4.6) / 0.5)
        text(ctx, "3 SERIES AL FALLO · 2 DÍAS/SEMANA", 540, 960, F_MONO, 30, AM, k3, align="center", bold=True)
    elif i == 3:
        equal_row(ctx, 560, "PECHO", ease((u - lt(3) - 0.3) / 0.5))
        equal_row(ctx, 720, "TRÍCEPS", ease((u - lt(3) - 1.5) / 0.5))
        equal_row(ctx, 880, "FUERZA", ease((u - lt(3) - 3.6) / 0.5))
    elif i == 4:
        pushup(ctx, 560, 720, 1.0, rep(t, 0.9), FX, k, band=True, glow=0.4)
        k2 = ease((u - lt(4) - 1.6) / 0.5)
        text(ctx, "BANDA ELÁSTICA", 760, 520, F_MONO, 30, AM, k2, align="center", bold=True)
        k3 = easeb((u - lt(4) - 4.8) / 0.5)
        pop(ctx, "FUERZA SIMILAR", 540, 950, 80, AM, k3, sub="QUE CON EL PRESS DE BANCA")
    elif i == 5:
        kv = clamp((u - lt(5) - 0.6) / 2.2)
        gauge(ctx, 540, 740, 200, 0.9 * ease(kv), k, AM)
        text(ctx, "ESFUERZO", 540, 860, F_MONO, 32, AM, k, align="center", bold=True)
        pop(ctx, "CERCA DEL FALLO", 540, 1000, 76, WH, easeb((u - lt(5) - 3.0) / 0.5))
    elif i == 6:
        kk = clamp((u - lt(6) - 0.3) / 2.6)
        items = [("MANOS\nEN ALTO", 0.41, CY), ("RODI-\nLLAS", 0.49, CY), ("NOR-\nMAL", 0.64, FX), ("PIES\n30 CM", 0.70, FX), ("PIES\n61 CM", 0.74, AM)]
        x0 = 140; bw = 140; gp = 30; base = 960; mh = 560
        vbars(ctx, items, x0, base, bw, gp, mh, kk, 1.0, 22)
        for j, (lab, v, col) in enumerate(items):
            kj = ease((kk - j * 0.15) / 0.7)
            if kj > 0.6:
                text(ctx, f"{round(v * 100)} %", x0 + j * (bw + gp) + bw / 2, base - mh * v - 20, F_MONO, 30, WH, kj, align="center", bold=True)
    elif i == 7:
        c1 = ease((u - lt(7) - 0.9) / 0.5); c2 = ease((u - lt(7) - 2.9) / 0.5); c3 = ease((u - lt(7) - 4.4) / 0.5)
        card(ctx, 140, 470, 800, 150, FX, c1, "EN CASA: FLEXIONES", "CON PROGRESIÓN: BANDA O PIES EN ALTO")
        card(ctx, 140, 650, 800, 150, PR, c2, "¿MÁS KILOS EN EL PRESS?", "PRACTICA EL PRESS")
        card(ctx, 140, 830, 800, 150, AM, c3, "CADA SERIE, CERCA DEL FALLO", "LA CLAVE EN LOS DOS")
    elif i == 8:
        pushup(ctx, 560, 820, 1.0, rep(t), FX, k, glow=0.4)
        pop(ctx, "SÍGUEME", 540, 1010, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "FLEXIONES VS. PRESS DE BANCA", W / 2, 214, FX, k, 30)
        title(ctx, "¿CUÁL TE DA MÁS PECHO?", WH, 380, 86, k)
    elif i == 1:
        pill(ctx, "CUÁNTO PESO MUEVES", W / 2, 214, FX, k, 30, filled=True)
        title(ctx, "TU PESO EN CADA FLEXIÓN", WH, 380, 84, k)
        note(ctx, "% DEL PESO CORPORAL QUE SOPORTAN LAS MANOS", k, 1092)
        src(ctx, "Ebben et al., J Strength Cond Res 2011 · doi:10.1519/JSC.0b013e31820c8587", k, 1130)
    elif i == 2:
        pill(ctx, "ENSAYO · 18 HOMBRES · 8 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "FLEXIONES VS. PRESS", WH, 380, 90, k)
        note(ctx, "FLEXIÓN AJUSTADA (P. EJ., DE RODILLAS) A LA MISMA CARGA", k, 1092)
        src(ctx, "Kikuchi y Nakazato, J Exerc Sci Fit 2017 · doi:10.1016/j.jesf.2017.06.003", k, 1130)
    elif i == 3:
        pill(ctx, "RESULTADO A LAS 8 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "CRECIERON PARECIDO", WH, 380, 90, k)
        note(ctx, "GROSOR MUSCULAR POR ECOGRAFÍA · FUERZA = 1RM EN PRESS", k, 1092)
        src(ctx, "Kikuchi y Nakazato, J Exerc Sci Fit 2017 · doi:10.1016/j.jesf.2017.06.003", k, 1130)
    elif i == 4:
        pill(ctx, "ENSAYO · PERSONAS ENTRENADAS · 5 SEMANAS", W / 2, 214, CY, k, 28, filled=True)
        title(ctx, "FLEXIONES CON BANDA", WH, 380, 90, k)
        note(ctx, "MISMA CARGA RELATIVA (6RM) Y ACTIVACIÓN MUSCULAR SIMILAR", k, 1092)
        src(ctx, "Calatayud et al., J Strength Cond Res 2015 · doi:10.1519/JSC.0000000000000589", k, 1130)
    elif i == 5:
        pill(ctx, "LA CLAVE", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "EL ESFUERZO, NO LA HERRAMIENTA", WH, 380, 80, k)
        note(ctx, "MEDIDOR: ESQUEMA", k, 1092)
        src(ctx, "Kikuchi y Nakazato 2017 · Calatayud et al. 2015", k, 1130)
    elif i == 6:
        pill(ctx, "SUBE LA DIFICULTAD", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "PIES EN ALTO = MÁS CARGA", WH, 380, 84, k)
        note(ctx, "% DEL PESO CORPORAL · CAJÓN DE 30 O 61 CM", k, 1092)
        src(ctx, "Ebben et al., J Strength Cond Res 2011 · doi:10.1519/JSC.0b013e31820c8587", k, 1130)
    elif i == 7:
        pill(ctx, "EN TU RUTINA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "QUÉ ELEGIR", WH, 380, 90, k)
        note(ctx, "ESTUDIOS CORTOS Y PEQUEÑOS: TÓMALO COMO GUÍA", k, 1062)
        src(ctx, "Kotarsky et al., J Strength Cond Res 2018 · doi:10.1519/JSC.0000000000002345", k, 1110)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 79 · FLEXIONES VS. PRESS")
