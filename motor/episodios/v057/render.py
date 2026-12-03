"""v057 · ¿Una pierna + la otra = las dos juntas? Déficit bilateral (APUESTA ANTES DE LA RESPUESTA,
serie TU CUERPO TE SORPRENDE / LADOS DEL CUERPO · paleta verde azulado + coral izquierda + cian derecha + ámbar suma)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.30, 0.95, 0.88)   # verde azulado


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.03, 0.12, 0.15], [0.006, 0.025, 0.035])
from engine_ext import *
CY = ACC
LF = (1.0, 0.50, 0.42)    # pierna izquierda (coral)
RT = (0.35, 0.80, 1.0)    # pierna derecha (celeste)
SUM = AM                  # suma (ámbar)
BR = (0.78, 0.60, 1.0)    # cerebro (violeta)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072):
    text(ctx, s, W / 2, y, F_MONO, 21, AM, k, align="center", bold=True)


def legpair(ctx, cx, top, s, a, col_l=LF, col_r=RT, gap=70):
    leg(ctx, cx - gap * s / 0.6, top, s, a, col_l, 0.10)
    leg(ctx, cx + gap * s / 0.6, top, s, a, col_r, 0.10)


def bar(ctx, x, base, w, h, col, a, lab=None, val=None, lab_size=26):
    if a <= 0: return
    rrect(ctx, x - w / 2, base - h, w, max(h, 1), 14); ctx.set_source_rgba(*col, 0.22 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(3); ctx.stroke()
    if lab:
        sz = fit_size(ctx, lab, F_MONO, lab_size, w + 140, True)
        text(ctx, lab, x, base + 40, F_MONO, sz, col, a, align="center", bold=True)
    if val: text(ctx, val, x, base - h - 22, F_BIG, 54, col, a, align="center")


def stack(ctx, x, base, w, h1, h2, a, lab=None):
    """barra apilada: izquierda (coral) + derecha (celeste) = suma"""
    if a <= 0: return
    rrect(ctx, x - w / 2, base - h1, w, max(h1, 1), 10); ctx.set_source_rgba(*LF, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*LF, a); ctx.set_line_width(3); ctx.stroke()
    if h2 > 0:
        rrect(ctx, x - w / 2, base - h1 - h2, w, h2, 10); ctx.set_source_rgba(*RT, 0.25 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*RT, a); ctx.set_line_width(3); ctx.stroke()
    if lab:
        text(ctx, lab, x, base + 40, F_MONO, 26, SUM, a, align="center", bold=True)


def person(ctx, x, y, s, col, a, lit):
    al = a * (1.0 if lit else 0.35)
    ctx.new_path(); ctx.arc(x, y - 30 * s, 13 * s, 0, 6.283); ctx.set_source_rgba(*col, al); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 18 * s, y + 22 * s); ctx.curve_to(x - 18 * s, y - 14 * s, x + 18 * s, y - 14 * s, x + 18 * s, y + 22 * s)
    ctx.set_source_rgba(*col, al); ctx.set_line_width(4); ctx.stroke()


def brain_top(ctx, cx, cy, s, t, a, brake=0.0):
    """cerebro visto desde arriba: dos hemisferios"""
    if a <= 0: return
    for sx, col in ((-1, LF), (1, RT)):
        ctx.save(); ctx.translate(cx + sx * 78 * s, cy); ctx.scale(70 * s, 120 * s)
        ctx.new_path(); ctx.arc(0, 0, 1, 0, 6.283); ctx.restore()
        ctx.set_source_rgba(*BR, 0.12 * a); ctx.fill_preserve(); ctx.set_source_rgba(*BR, 0.95 * a); ctx.set_line_width(5); ctx.stroke()
        for j in range(5):
            yy = cy - 85 * s + j * 42 * s
            ctx.new_path(); ctx.arc(cx + sx * 78 * s, yy, 34 * s, 0.4 if sx > 0 else 2.4, 2.7 if sx > 0 else 4.7 + 0.3)
            ctx.set_source_rgba(*BR, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
    if brake > 0:
        # señales de freno cruzadas entre hemisferios
        for j in range(3):
            ph = (t * 1.3 + j / 3) % 1
            x = cx - 60 * s + 120 * s * ph
            y = cy - 40 * s + j * 40 * s
            ctx.new_path(); ctx.arc(x, y, 7 * s, 0, 6.283); ctx.set_source_rgba(*RD, brake * a * (0.4 + 0.6 * math.sin(ph * math.pi))); ctx.fill()
            x2 = cx + 60 * s - 120 * s * ph
            ctx.new_path(); ctx.arc(x2, y + 20 * s, 7 * s, 0, 6.283); ctx.set_source_rgba(*RD, brake * a * (0.4 + 0.6 * math.sin(ph * math.pi))); ctx.fill()


def arrow(ctx, x, y0, y1, col, a, w=8):
    if a <= 0: return
    ctx.move_to(x, y0); ctx.line_to(x, y1); ctx.set_source_rgba(*col, a); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    d = 1 if y1 > y0 else -1
    ctx.move_to(x - 26, y1 - d * 26); ctx.line_to(x, y1); ctx.line_to(x + 26, y1 - d * 26); ctx.stroke()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        leg(ctx, 200, 560, 0.55, k, LF, 0.10)
        text(ctx, "+", 330, 760, F_BIG, 90, WH, ease((u - 0.4) / 0.3), align="center")
        leg(ctx, 450, 560, 0.55, ease((u - 0.5) / 0.4), RT, 0.10)
        kq = ease((u - lt(0) - 2.4) / 0.4)
        text(ctx, "=", 590, 760, F_BIG, 90, WH, kq, align="center")
        legpair(ctx, 790, 560, 0.55, kq, gap=55)
        for x, lab, col, kk in ((200, "SOLA", LF, k), (450, "SOLA", RT, ease((u - 0.5) / 0.4)), (790, "JUNTAS", SUM, kq)):
            text(ctx, lab, x, 940, F_MONO, 28, col, kk, align="center", bold=True)
        kz = easeb((u - lt(0) - 3.6) / 0.5)
        if kz > 0:
            ctx.save(); ctx.translate(540, 1060); ctx.scale(kz, kz)
            text(ctx, "¿LO MISMO?", 0, 0, F_BIG, 96, SUM, 1, align="center"); ctx.restore()
    elif i == 1:
        for j, (lab, col, x) in enumerate((("SÍ", GR, 330), ("NO", LF, 750))):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 740); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 150, 0, 6.283); ctx.set_source_rgba(*col, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            text(ctx, lab, 0, 55, F_BIG, 150, col, 1, align="center"); ctx.restore()
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL FINAL" + cur, 540, 990, F_MONO, 34, AM, ease((u - 0.8) / 0.4), align="center", bold=True)
    elif i == 2:
        kv = ease((u - 0.3) / 1.4)
        stack(ctx, 330, 990, 210, 190 * kv, 190 * ease((u - 0.9) / 1.2), k, "SUMA")
        kj = ease((u - lt(2) - 1.2) / 1.2)
        bar(ctx, 640, 990, 210, 320 * kj, GR, ease((u - lt(2) - 1.0) / 0.3), "JUNTAS")
        kg = ease((kj - 0.9) / 0.1)
        if kg > 0:
            yy0, yy1 = 990 - 380, 990 - 320
            ctx.set_dash([10, 8]); ctx.move_to(220, yy0); ctx.line_to(750, yy0); ctx.set_source_rgba(*SUM, 0.8 * kg); ctx.set_line_width(3); ctx.stroke(); ctx.set_dash([])
            rrect(ctx, 760, yy0 - 4, 110, yy1 - yy0 + 8, 10); ctx.set_source_rgba(*RD, 0.25 * kg); ctx.fill_preserve(); ctx.set_source_rgba(*RD, kg); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "−", 815, yy1 - 14, F_BIG, 56, RD, kg, align="center")
    elif i == 3:
        gauge(ctx, 540, 650, 150, 0.81 * ease((u - 0.3) / 2.0), k, col=SUM)
        kn = ease((u - 1.2) / 0.6)
        n_on = int(clamp((u - 0.6) / 1.6) * 10)
        for j in range(14):
            x = 540 + (j - 6.5) * 60
            person(ctx, x, 1020, 1.0, SUM if j < n_on else MU, k, j < n_on)
        kv = easeb((u - lt(3) - 3.4) / 0.5)
        if kv > 0:
            ctx.save(); ctx.translate(540, 925); ctx.scale(kv, kv)
            text(ctx, "≈81 %", 0, 0, F_BIG, 104, WH, 1, align="center"); ctx.restore()
    elif i == 4:
        n = int(clamp((u - 0.2) / 2.4) * 63)
        for j in range(63):
            r, c = divmod(j, 9)
            x = 540 + (c - 4) * 56; y = 540 + r * 56
            if j >= n: col, al = MU, 0.25
            elif j < 50: col, al = GR, 0.95
            else: col, al = LF, 0.75
            rrect(ctx, x - 21, y - 21, 42, 42, 8); ctx.set_source_rgba(*col, al * 0.22 * k); ctx.fill_preserve()
            ctx.set_source_rgba(*col, al * k); ctx.set_line_width(2.5); ctx.stroke()
        kb = easeb((u - lt(4) - 3.6) / 0.5)
        if kb > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(kb, kb)
            text(ctx, "50 DE 63", 0, 0, F_BIG, 96, GR, 1, align="center"); ctx.restore()
    elif i == 5:
        brain_top(ctx, 540, 640, 1.15, t, k, brake=ease((u - 1.4) / 0.6))
        for sx, col in ((-1, LF), (1, RT)):
            nerve(ctx, [(540 + sx * 90, 780), (540 + sx * 170, 880), (540 + sx * 250, 960)], t, k, col, 1.0)
            kk = easeb((u - lt(5) - 2.4) / 0.5)
            if kk > 0:
                ctx.save(); ctx.translate(540 + sx * 290, 1000); ctx.scale(kk, kk)
                ctx.new_path(); ctx.arc(0, 0, 42, 0, 6.283); ctx.set_source_rgba(*RD, 0.18); ctx.fill_preserve(); ctx.set_source_rgba(*RD, 1); ctx.set_line_width(5); ctx.stroke()
                ctx.move_to(-20, 0); ctx.line_to(20, 0); ctx.set_line_width(8); ctx.stroke(); ctx.restore()
        kf = ease((u - lt(5) - 2.8) / 0.4)
        text(ctx, "FRENO", 540, 1015, F_MONO, 34, RD, kf, align="center", bold=True)
    elif i == 6:
        legpair(ctx, 310, 520, 0.42, k, gap=45)
        leg(ctx, 770, 520, 0.42, k, RT, 0.10)
        text(ctx, "DOS PIERNAS", 310, 830, F_MONO, 28, GR, k, align="center", bold=True)
        text(ctx, "UNA PIERNA", 770, 830, F_MONO, 28, LF, k, align="center", bold=True)
        ka = ease((u - lt(6) - 2.2) / 0.6)
        arrow(ctx, 310, 880, 880 + 110 * ka, GR, ka)
        text(ctx, "DÉFICIT", 310, 1060, F_MONO, 28, GR, ease((ka - 0.7) / 0.3), align="center", bold=True)
        kb = ease((u - lt(6) - 3.4) / 0.6)
        arrow(ctx, 770, 1000, 1000 - 110 * kb, LF, kb)
        text(ctx, "DÉFICIT", 770, 1060, F_MONO, 28, LF, ease((kb - 0.7) / 0.3), align="center", bold=True)
    elif i == 7:
        ctx.save(); ctx.translate(540, 530); ctx.scale(0.55, 0.55); barbell_icon(ctx, 0, 0, t, k); ctx.restore()
        kv = ease((u - 0.5) / 1.4)
        stack(ctx, 380, 1010, 190, 120 * kv, 120 * kv, k, "SUMA")
        kj = ease((u - lt(7) - 1.6) / 1.0)
        bar(ctx, 700, 1010, 190, 300 * kj, GR, ease((u - lt(7) - 1.4) / 0.3), "JUNTAS")
        kp = easeb((kj - 0.85) / 0.15)
        if kp > 0:
            text(ctx, "+", 830, 1010 - 270, F_BIG, 80, GR, kp, align="center")
    elif i == 8:
        legpair(ctx, 540, 470, 0.5, k, gap=60)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1010); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 120, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "TU CUERPO · FUERZA", W / 2, 214, SUM, k, 30)
        title(ctx, "¿1 + 1 = 2?", WH, 380, 110, k)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿SUMAN LO MISMO?", WH, 380, 100, k)
    elif i == 2:
        pill(ctx, "LA RESPUESTA", W / 2, 214, GR, k, 30, filled=True)
        title(ctx, "DÉFICIT BILATERAL", WH, 380, 100, k)
        note(ctx, "ESQUEMA · ALTURAS ILUSTRATIVAS", k, 1090)
    elif i == 3:
        pill(ctx, "PRENSA DE PIERNAS · 14 ADULTOS", W / 2, 214, SUM, k, 28, filled=True)
        title(ctx, "10 DE 14 LO MOSTRARON", WH, 380, 92, k)
        src(ctx, "Whitcomb et al., BMC Sports Sci Med Rehabil 2021", k, 1110)
    elif i == 4:
        pill(ctx, "REVISIÓN · 2026", W / 2, 214, GR, k, 30, filled=True)
        title(ctx, "ESTUDIOS CON MOVIMIENTO", WH, 380, 90, k)
        src(ctx, "Uysal, Bereket Yücel, Stone y Carroll · J Strength Cond Res 2026", k, 1110)
    elif i == 5:
        pill(ctx, "HIPÓTESIS PRINCIPAL", W / 2, 214, BR, k, 30, filled=True)
        title(ctx, "TU CEREBRO FRENA", WH, 380, 100, k)
        src(ctx, "Inhibición entre hemisferios · Uysal et al. 2026; Škarabot et al. 2016", k, 1110)
    elif i == 6:
        pill(ctx, "EL GIRO", W / 2, 214, SUM, k, 32, filled=True)
        title(ctx, "SE ENTRENA", WH, 380, 110, k)
        src(ctx, "10 de 11 estudios de entrenamiento · Uysal et al., JSCR 2026", k, 1110)
    elif i == 7:
        pill(ctx, "LEVANTADORES DE PESAS", W / 2, 214, GR, k, 30, filled=True)
        title(ctx, "JUNTAS SUMARON MÁS", WH, 380, 96, k)
        note(ctx, "ESQUEMA", k, 1080)
        src(ctx, "Howard y Enoka, J Appl Physiol 1991 · doi:10.1152/jappl.1991.70.1.306", k, 1110)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 57 · DOS PIERNAS")
