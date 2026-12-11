"""v065 · ¿Por qué tiemblas al final de una serie? (TU CUERPO TE SORPRENDE + APUESTA "¿el otro brazo también tiembla?",
serie TU CUERPO TE SORPRENDE · paleta púrpura noche + lima estable + naranja temblor + celeste señal + ámbar)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.35, 0.85, 1.0)   # celeste señal


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.10, 0.045, 0.16], [0.018, 0.008, 0.032])
from engine_ext import *
CY = ACC
TR = (1.0, 0.55, 0.22)    # temblor (naranja)
ST = (0.72, 1.0, 0.36)    # estable (lima)
SG = (0.35, 0.85, 1.0)    # señal (celeste)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def wobble(t, seed=0.0):
    """temblor pseudo-aleatorio ~8–12 Hz, -1..1"""
    return (0.55 * math.sin(t * 2 * math.pi * 9.3 + seed) + 0.3 * math.sin(t * 2 * math.pi * 11.7 + 1.3 + seed)
            + 0.15 * math.sin(t * 2 * math.pi * 6.1 + 2.1 + seed))


def scope(ctx, x0, y0, w, h, amp, t, col, a, seed=0.0, label=None, irregular=0.0):
    """osciloscopio: traza de temblor; amp 0..1 de la media altura"""
    if a <= 0: return
    rrect(ctx, x0, y0, w, h, 18); ctx.set_source_rgba(*col, 0.06 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.45 * a); ctx.set_line_width(2); ctx.stroke()
    for j in range(1, 6):
        ctx.move_to(x0 + j * w / 6, y0 + 8); ctx.line_to(x0 + j * w / 6, y0 + h - 8)
    ctx.move_to(x0 + 8, y0 + h / 2); ctx.line_to(x0 + w - 8, y0 + h / 2)
    ctx.set_source_rgba(*col, 0.12 * a); ctx.set_line_width(1.5); ctx.stroke()
    n = 160; span = 0.9  # segundos visibles
    ctx.new_path()
    for i in range(n + 1):
        f = i / n; tt = t - span * (1 - f)
        v = wobble(tt, seed) + irregular * 0.6 * math.sin(tt * 2 * math.pi * 3.3 + seed * 2) * math.sin(tt * 2 * math.pi * 17.9)
        x = x0 + 14 + f * (w - 28); y = y0 + h / 2 - v * amp * (h / 2 - 14)
        ctx.line_to(x, y) if i else ctx.move_to(x, y)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    if label:
        text(ctx, label, x0 + 18, y0 + 34, F_MONO, 22, col, a, bold=True)


def arm(ctx, cx, cy, s, col, a, t, shake=0.0, seed=0.0, dumbbell=True):
    """antebrazo vertical sosteniendo una mancuerna; shake = amplitud del temblor en px"""
    if a <= 0: return
    dx = shake * wobble(t, seed); dy = shake * 0.4 * wobble(t, seed + 2)
    ex, ey = cx, cy + 170 * s          # codo
    hx, hy = cx + dx, cy - 70 * s + dy  # mano
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(ex - 120 * s, ey + 10 * s); ctx.line_to(ex, ey)      # brazo
    ctx.set_source_rgba(*col, 0.55 * a); ctx.set_line_width(44 * s); ctx.stroke()
    ctx.move_to(ex, ey); ctx.line_to(hx, hy)                         # antebrazo
    ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(40 * s); ctx.stroke()
    ctx.move_to(ex, ey); ctx.line_to(hx, hy); ctx.set_source_rgba(0.03, 0.02, 0.06, a); ctx.set_line_width(28 * s); ctx.stroke()
    ctx.new_path(); ctx.arc(hx, hy, 30 * s, 0, 6.283); ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    if dumbbell:
        ctx.move_to(hx - 90 * s, hy); ctx.line_to(hx + 90 * s, hy); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(9 * s); ctx.stroke()
        for sg in (-1, 1):
            rrect(ctx, hx + sg * 90 * s - 16 * s, hy - 46 * s, 32 * s, 92 * s, 8 * s)
            ctx.set_source_rgba(*AM, 0.25 * a); ctx.fill_preserve(); ctx.set_source_rgba(*AM, a); ctx.set_line_width(4); ctx.stroke()
    if shake > 3:   # líneas de vibración
        for sg in (-1, 1):
            for j in range(3):
                xx = hx + sg * (120 + j * 16) * s
                ctx.move_to(xx, hy - 30 * s + j * 6); ctx.line_to(xx, hy + 30 * s - j * 6)
                ctx.set_source_rgba(*TR, (0.8 - j * 0.22) * a * min(1, shake / 14)); ctx.set_line_width(4); ctx.stroke()


def spikes(ctx, x0, y, w, rate, t, col, a, jitter=0.0, seed=0, h=46):
    """tren de pulsos de una unidad motora"""
    if a <= 0: return
    ctx.move_to(x0, y); ctx.line_to(x0 + w, y); ctx.set_source_rgba(*col, 0.25 * a); ctx.set_line_width(2); ctx.stroke()
    period = 1.0 / rate; span = 1.2
    k0 = math.floor((t - span) / period) - 1
    for k in range(k0, k0 + int(span / period) + 3):
        r = math.sin(k * 12.9898 + seed * 78.233) * 43758.5453; r = r - math.floor(r) - 0.5
        ts = k * period + jitter * period * r
        f = 1 - (t - ts) / span
        if 0 <= f <= 1:
            x = x0 + f * w
            ctx.move_to(x, y); ctx.line_to(x, y - h); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()


def check(ctx, x, y, ok, a, r=30, col=None):
    if a <= 0: return
    col = col or (ST if ok else TR)
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ok:
        ctx.move_to(x - 13, y + 2); ctx.line_to(x - 3, y + 13); ctx.line_to(x + 15, y - 11)
    else:
        ctx.move_to(x, y - 14); ctx.line_to(x, y + 4); ctx.stroke()
        ctx.new_path(); ctx.arc(x, y + 14, 3.5, 0, 6.283); ctx.fill(); return
    ctx.stroke()


def battery(ctx, cx, cy, lvl, col, a):
    if a <= 0: return
    rrect(ctx, cx - 50, cy - 24, 92, 48, 8); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    ctx.rectangle(cx + 44, cy - 10, 8, 20); ctx.fill()
    rrect(ctx, cx - 44, cy - 18, 80 * lvl, 36, 5); ctx.set_source_rgba(*col, 0.8 * a); ctx.fill()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        sh = 2 + 16 * clamp((u - 0.4) / 2.5)
        arm(ctx, 540, 640, 1.25, CY, k, t, shake=sh)
        ks = ease((u - 1.0) / 0.5)
        scope(ctx, 250, 900, 580, 130, 0.12 + 0.75 * clamp((u - 0.4) / 2.5), t, TR, ks, label="TEMBLOR")
    elif i == 1:
        for j, (x, col, tired) in enumerate(((330, TR, True), (750, CY, False))):
            kk = easeb((u - 0.2 - j * 0.35) / 0.5)
            if kk <= 0: continue
            arm(ctx, x, 620, 0.9, col, kk, t, shake=10 if tired else 0, seed=j * 3)
            text(ctx, "CANSADO" if tired else "DESCANSADO", x, 860, F_MONO, 28, col, kk, align="center", bold=True)
            if tired: battery(ctx, x, 920, 0.15, TR, kk)
            else: big(ctx, "?", x, 950, 90, AM, kk, 200)
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA SÍ O NO" + cur, 540, 1040, F_MONO, 34, AM, ease((u - 1.0) / 0.4), align="center", bold=True)
    elif i == 2:
        arm(ctx, 540, 560, 0.95, CY, k, t, shake=1.5)
        ks = ease((u - lt(2) - 0.8) / 0.5)
        scope(ctx, 200, 790, 680, 150, 0.22, t, ST, ks, label="SIEMPRE ESTÁ AHÍ")
        kb = ease((u - lt(2) - 3.0) / 0.5)
        big(ctx, "≈10 POR SEGUNDO", 540, 1030, 64, AM, kb)
    elif i == 3:
        kf = ease((u - 0.1) / 0.6)
        text(ctx, "UNIDADES MOTORAS", 540, 520, F_MONO, 28, WH, kf, align="center", bold=True)
        for j in range(6):
            kk = ease((u - 0.3 - j * 0.15) / 0.5)
            spikes(ctx, 230, 600 + j * 72, 620, 9 + j * 0.9, t, (ST if j % 2 == 0 else SG), kk, jitter=0.08, seed=j)
        kn = ease((u - lt(3) - 2.6) / 0.5)
        text(ctx, "SE ENCIENDEN Y SE APAGAN", 540, 1040, F_MONO, 30, AM, kn, align="center", bold=True)
    elif i == 4:
        kb = ease((u - 0.1) / 0.5)
        brain(ctx, 230, 620, 0.62, t, kb, col=SG, fire=0.6 + 0.4 * clamp((u - lt(4)) / 2))
        kn = ease((u - lt(4) - 0.5) / 0.5)
        nerve(ctx, [(320, 640), (420, 640), (520, 640), (610, 640)], t, kn, col=SG, rate=1.0 + 2.0 * clamp((u - lt(4)) / 2), n=6)
        text(ctx, "MÁS SEÑAL", 465, 600, F_MONO, 26, SG, kn, align="center", bold=True)
        for j in range(4):
            kk = ease((u - lt(4) - 2.0 - j * 0.12) / 0.5)
            spikes(ctx, 640, 560 + j * 60, 300, 10 + j, t, TR, kk, jitter=0.7, seed=j + 10, h=40)
        ks = ease((u - lt(4) - 2.6) / 0.5)
        scope(ctx, 250, 820, 580, 170, 0.6, t, TR, ks, label="FUERZA MENOS ESTABLE", irregular=0.5)
    elif i == 5:
        kk = ease((u - 0.1) / 0.6)
        big(ctx, "28", 300, 700, 210, CY, kk, 300)
        text(ctx, "ESTUDIOS", 300, 760, F_MONO, 30, WH, kk, align="center", bold=True)
        kr = clamp((u - lt(5) - 2.4) / 1.4)
        # anillo 68 %
        cx, cy, r = 760, 640, 140
        ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283); ctx.set_source_rgba(*MU, 0.25 * kk); ctx.set_line_width(30); ctx.stroke()
        if kr > 0:
            ctx.new_path(); ctx.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.68 * ease(kr)); ctx.set_source_rgba(*TR, kk); ctx.set_line_width(30); ctx.stroke()
        big(ctx, f"{int(round(68 * ease(kr)))} %", cx, cy + 34, 92, AM, ease(kr * 3), 240)
        text(ctx, "MÁS TEMBLOR", cx, cy + r + 70, F_MONO, 28, TR, ease(kr * 3), align="center", bold=True)
        text(ctx, "TRAS EL ESFUERZO", cx, cy + r + 106, F_MONO, 24, WH, ease(kr * 3), align="center", bold=True)
    elif i == 6:
        for j, (x, col, tired) in enumerate(((310, TR, True), (770, ST, False))):
            kk = ease((u - 0.1) / 0.5)
            extra = 10 * clamp((u - lt(6) - 2.2) / 1.2) if not tired else 12
            arm(ctx, x, 600, 0.85, col if tired else (TR if extra > 5 else col), kk, t, shake=extra, seed=j * 3)
            text(ctx, "CANSADO" if tired else "NO ENTRENADO", x, 830, F_MONO, 26, col, kk, align="center", bold=True)
        ka = easeb((u - lt(6) - 0.6) / 0.5)
        if ka > 0:
            ctx.save(); ctx.translate(540, 980); ctx.scale(ka, ka)
            text(ctx, "SÍ", 0, 0, F_BIG, 150, AM, 1, align="center"); ctx.restore()
    elif i == 7:
        kk = ease((u - 0.2) / 0.5)
        rrect(ctx, 180, 520, 720, 170, 26); ctx.set_source_rgba(*ST, 0.1 * kk); ctx.fill_preserve(); ctx.set_source_rgba(*ST, kk); ctx.set_line_width(4); ctx.stroke()
        check(ctx, 270, 605, True, kk, 38)
        text(ctx, "FINAL DE UNA SERIE DURA", 340, 590, F_MONO, 28, WH, kk, bold=True)
        text(ctx, "→ NORMAL", 340, 640, F_MONO, 30, ST, kk, bold=True)
        k2 = ease((u - lt(7) - 2.8) / 0.5)
        rrect(ctx, 180, 740, 720, 170, 26); ctx.set_source_rgba(*AM, 0.1 * k2); ctx.fill_preserve(); ctx.set_source_rgba(*AM, k2); ctx.set_line_width(4); ctx.stroke()
        check(ctx, 270, 825, False, k2, 38, col=AM)
        text(ctx, "SIN ESFUERZO O NO SE PASA", 340, 810, F_MONO, 28, WH, k2, bold=True)
        text(ctx, "→ CONSULTA", 340, 860, F_MONO, 30, AM, k2, bold=True)
    elif i == 8:
        arm(ctx, 540, 600, 1.0, ST, k, t, shake=0.8)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1010); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 110, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "TU CUERPO TE SORPRENDE", W / 2, 214, TR, k, 30)
        title(ctx, "¿POR QUÉ TIEMBLAS?", WH, 380, 100, k)
        note(ctx, "ESQUEMA · ÚLTIMA REPETICIÓN", k, 1120)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿EL OTRO BRAZO TAMBIÉN?", WH, 380, 88, k)
    elif i == 2:
        pill(ctx, "TEMBLOR FISIOLÓGICO", W / 2, 214, ST, k, 30, filled=True)
        title(ctx, "TODOS TEMBLAMOS", WH, 380, 100, k)
        note(ctx, "≈8–12 HZ · NORMALMENTE CASI INVISIBLE", k, 1072)
        src(ctx, "Manual Merck: Tremor (2026) · Singh et al., Graefes Arch 2022 · doi:10.1007/s00417-022-05718-2", k, 1110)
    elif i == 3:
        pill(ctx, "CÓMO TIRA EL MÚSCULO", W / 2, 214, SG, k, 30, filled=True)
        title(ctx, "NO TIRA PAREJO: TIRA A PULSOS", WH, 380, 80, k)
        note(ctx, "ESQUEMA · CADA LÍNEA = UNA UNIDAD MOTORA", k, 1120)
    elif i == 4:
        pill(ctx, "CON FATIGA", W / 2, 214, TR, k, 30, filled=True)
        title(ctx, "MÁS SEÑAL, MENOS ORDEN", WH, 380, 90, k)
        note(ctx, "ESQUEMA · MÁS ACTIVIDAD Y PULSOS MÁS VARIABLES", k, 1072)
        src(ctx, "Semmler et al., J Appl Physiol 2007 · Chen et al., J NeuroEng Rehabil 2026", k, 1110)
    elif i == 5:
        pill(ctx, "REVISIÓN SISTEMÁTICA", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "EL TEMBLOR SUBE CON FATIGA", WH, 380, 84, k)
        note(ctx, "19 DE 28 ESTUDIOS (68 %) · ADULTOS SANOS", k, 1072)
        src(ctx, "Kuliś et al., Br Med Bull 2025 · doi:10.1093/bmb/ldaf022", k, 1110)
    elif i == 6:
        pill(ctx, "LA RESPUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "TAMBIÉN TIEMBLA EL OTRO", WH, 380, 90, k)
        note(ctx, "7 PERSONAS · DEDO ÍNDICE · BRAZOS EXTENDIDOS · REPETIDO EN 2010", k, 1120)
        src(ctx, "Morrison et al., Exp Brain Res 2005 · doi:10.1007/s00221-005-0050-x", k, 1158)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, ST, k, 30, filled=True)
        title(ctx, "NORMAL... CON ESFUERZO", WH, 380, 92, k)
        src(ctx, "Manual Merck: Tremor (2026) · fatiga, ejercicio, poco sueño y cafeína lo aumentan", k, 1072)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 65 · TEMBLOR")
