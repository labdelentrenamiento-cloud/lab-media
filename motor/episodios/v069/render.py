"""v069 · ¿Calentar antes de las pesas o ir directo? (series de 10RM con y sin calentamiento, cargas altas,
temperatura muscular, calentamiento demasiado ligero y cómo calentar) · serie CALENTAMIENTO · paleta noche
ciruela + naranja calor + cian frío + ámbar
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.52, 0.22)   # naranja calor


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.105, 0.045, 0.080], [0.020, 0.010, 0.030])
from engine_ext import *
CY = ACC
HOT = (1.0, 0.52, 0.22)   # calor
CLD = (0.40, 0.86, 1.0)   # frío
OK = (0.42, 1.0, 0.66)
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


def thermo(ctx, cx, top, h, lvl, a, col=None):
    """termómetro: lvl 0..1; color pasa de frío a caliente"""
    if a <= 0: return
    c = col or tuple(CLD[j] * (1 - lvl) + HOT[j] * lvl for j in range(3))
    r = 46; tw = 44
    rrect(ctx, cx - tw / 2, top, tw, h, tw / 2)
    ctx.set_source_rgba(*WH, 0.06 * a); ctx.fill_preserve(); ctx.set_source_rgba(*WH, 0.85 * a); ctx.set_line_width(4); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, top + h + r - 10, r, 0, 6.283)
    ctx.set_source_rgba(*c, 0.9 * a); ctx.fill_preserve(); ctx.set_source_rgba(*WH, 0.85 * a); ctx.stroke()
    fh = (h - 20) * clamp(lvl)
    rrect(ctx, cx - 11, top + h - fh, 22, fh + 30, 11); ctx.set_source_rgba(*c, a); ctx.fill()
    for j in range(6):
        y = top + 30 + j * (h - 50) / 5
        ctx.move_to(cx + tw / 2 + 8, y); ctx.line_to(cx + tw / 2 + 30, y)
        ctx.set_source_rgba(*WH, 0.55 * a); ctx.set_line_width(3); ctx.stroke()


def barbell(ctx, cx, cy, s, plates, col, a):
    """barra vista de frente con 'plates' discos por lado"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.move_to(-330, 0); ctx.line_to(330, 0); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(12); ctx.stroke()
    for sg in (-1, 1):
        for k in range(plates):
            hh = 190 - k * 22; ww = 30
            x = sg * (170 + k * 36)
            rrect(ctx, x - ww / 2, -hh / 2, ww, hh, 8)
            ctx.set_source_rgba(*col, 0.20 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def person(ctx, x, y, s, col, a):
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y - 22 * s, 11 * s, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.fill()
    ctx.new_path(); ctx.arc(x, y + 14 * s, 19 * s, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()


def flame(ctx, x, y, s, t, a, col=HOT):
    if a <= 0: return
    f = 1 + 0.08 * math.sin(t * 9)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s * f)
    ctx.move_to(0, -70); ctx.curve_to(40, -30, 46, 10, 30, 36); ctx.curve_to(18, 56, -18, 56, -30, 36)
    ctx.curve_to(-46, 10, -20, -20, -8, -36); ctx.curve_to(-4, -14, 8, -10, 0, -70); ctx.close_path()
    ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5 / s); ctx.stroke()
    ctx.restore()


def bolt(ctx, x, y, s, a, col=AM):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(10, -60); ctx.line_to(-30, 6); ctx.line_to(-2, 6); ctx.line_to(-12, 60); ctx.line_to(30, -8); ctx.line_to(2, -8); ctx.close_path()
    ctx.set_source_rgba(*col, 0.3 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def cross(ctx, x, y, r, a, col=NO):
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    d = r * 0.42
    ctx.move_to(x - d, y - d); ctx.line_to(x + d, y + d); ctx.move_to(x + d, y - d); ctx.line_to(x - d, y + d); ctx.stroke()


def check(ctx, x, y, a, col=OK, r=30):
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 13, y + 2); ctx.line_to(x - 3, y + 13); ctx.line_to(x + 15, y - 11); ctx.stroke()


def stairs(ctx, x0, base, n, sw, sh, k, col, a, labels=None):
    for j in range(n):
        kj = ease((k - j * 0.18) / 0.4)
        if kj <= 0: continue
        x = x0 + j * sw; h = sh * (j + 1) * kj
        rrect(ctx, x + 4, base - h, sw - 8, h, 10)
        cc = tuple(CLD[m] * (1 - j / max(1, n - 1)) + col[m] * (j / max(1, n - 1)) for m in range(3))
        ctx.set_source_rgba(*cc, 0.22 * a); ctx.fill_preserve(); ctx.set_source_rgba(*cc, 0.95 * a); ctx.set_line_width(3); ctx.stroke()
        if labels:
            text(ctx, labels[j], x + sw / 2, base + 40, F_MONO, 23, cc, a * kj, align="center", bold=True)


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        lvl = 0.25 + 0.55 * ease(clamp((u - 0.4) / 2.0))
        thermo(ctx, 270, 520, 360, lvl, k)
        kb = ease((u - 0.5) / 0.5)
        barbell(ctx, 700, 720 - 40 * abs(math.sin(t * 2.0)) * kb, 0.62, 3, HOT, kb)
        kq = easeb((u - 1.2) / 0.5)
        big(ctx, "¿O DIRECTO?", 700, 960, 76, AM, kq, 460)
    elif i == 1:
        for j in range(29):
            kj = easeb((u - 0.2 - j * 0.05) / 0.4)
            person(ctx, 210 + (j % 10) * 73, 540 + (j // 10) * 100, 1.15, CLD if j % 2 else HOT, kj * 0.9)
        kt = ease((u - lt(1) - 2.4) / 0.5)
        big(ctx, "4 SERIES × 10RM", 540, 900, 78, WH, kt, 640)
        kf = ease((u - lt(1) - 3.6) / 0.5)
        text(ctx, "PRESS (SMITH) Y PRENSA 45°", 540, 975, F_MONO, 28, AM, kf, align="center", bold=True)
    elif i == 2:
        kv = clamp((u - lt(2) - 0.2) / 1.4)
        items = [("SIN\nCALENTAR", 0.82, CLD), ("1 SERIE\nLIGERA", 0.84, AM), ("2 SERIES\nLIGERAS", 0.83, HOT)]
        vbars(ctx, items, 205, 790, 180, 50, 300, kv, 1.0, 24)
        ke = easeb((u - lt(2) - 2.0) / 0.5)
        if ke > 0:
            ctx.save(); ctx.translate(540, 1010); ctx.scale(ke, ke)
            text(ctx, "CASI IGUAL", 0, 0, F_BIG, 84, AM, 1, align="center"); ctx.restore()
    elif i == 3:
        g = ease(clamp((u - lt(3) - 0.4) / 2.0))
        plates = 1 + int(round(3 * g))
        barbell(ctx, 540, 600 - 30 * abs(math.sin(t * 1.6)), 0.85, plates, HOT, k)
        kg = ease((u - lt(3) - 3.2) / 0.5)
        gauge(ctx, 540, 880, 110, 0.15 + 0.7 * ease(clamp((u - lt(3) - 3.4) / 2.5)), kg, HOT)
        kl = ease((u - lt(3) - 6.0) / 0.5)
        text(ctx, "FUERZA", 330, 900, F_MONO, 28, WH, kl, align="center", bold=True)
        text(ctx, "POTENCIA", 760, 900, F_MONO, 28, WH, kl, align="center", bold=True)
    elif i == 4:
        lvl = 0.2 + 0.7 * ease(clamp((u - lt(4) - 0.4) / 3.0))
        thermo(ctx, 300, 500, 380, lvl, k)
        flame(ctx, 300, 455, 0.7, t, ease((u - lt(4) - 1.6) / 0.5))
        kb = ease((u - lt(4) - 2.0) / 0.5)
        for j in range(3):
            bolt(ctx, 620 + j * 110, 640 + (j % 2) * 40, 1.0 + 0.12 * math.sin(t * 6 + j), kb * (0.7 + 0.3 * math.sin(t * 8 + j)))
        kp = easeb((u - lt(4) - 3.6) / 0.5)
        if kp > 0:
            ctx.save(); ctx.translate(730, 860); ctx.scale(kp, kp)
            text(ctx, "≈ +4 %", 0, 0, F_BIG, 120, AM, 1, align="center")
            text(ctx, "POR CADA °C", 0, 62, F_MONO, 30, WH, 1, align="center", bold=True); ctx.restore()
    elif i == 5:
        kk = ease((u - 0.1) / 0.5)
        barbell(ctx, 330, 650, 0.42, 1, CLD, kk)
        text(ctx, "POCAS REPS", 330, 780, F_MONO, 26, CLD, kk, align="center", bold=True)
        text(ctx, "MUY POCO PESO", 330, 818, F_MONO, 26, CLD, kk, align="center", bold=True)
        kx = easeb((u - lt(5) - 2.6) / 0.5)
        cross(ctx, 330, 900, 40, kx)
        kh = ease((u - lt(5) - 3.4) / 0.5)
        barbell(ctx, 760, 650, 0.42, 3, HOT, kh)
        text(ctx, "SENTADILLA", 760, 780, F_MONO, 26, HOT, kh, align="center", bold=True)
        text(ctx, "Y PRESS", 760, 818, F_MONO, 26, HOT, kh, align="center", bold=True)
        ka = ease((u - lt(5) - 3.8) / 0.5)
        text(ctx, "NO ALCANZÓ", 330, 990, F_MONO, 28, NO, ka, align="center", bold=True)
    elif i == 6:
        kk = ease((u - 0.1) / 0.5)
        kc = ease((u - lt(6) - 0.4) / 0.5)
        rrect(ctx, 150, 500, 780, 120, 24)
        ctx.set_source_rgba(*CLD, 0.10 * kc); ctx.fill_preserve(); ctx.set_source_rgba(*CLD, 0.9 * kc); ctx.set_line_width(3); ctx.stroke()
        text(ctx, "≈10 REPS", 190, 572, F_BIG, 54, CLD, kc)
        text(ctx, "→ 1 SERIE LIGERA", 430, 570, F_MONO, 30, WH, kc, bold=True)
        ks = clamp((u - lt(6) - 3.6) / 2.2)
        stairs(ctx, 230, 980, 4, 155, 70, ks, HOT, kk, ["LIGERO", "MEDIO", "ALTO", "TU CARGA"])
        kp = ease((u - lt(6) - 3.2) / 0.5)
        text(ctx, "PESADO → POR ESCALONES", 540, 690, F_MONO, 30, HOT, kp, align="center", bold=True)
    elif i == 7:
        thermo(ctx, 300, 520, 300, 0.8, k)
        barbell(ctx, 700, 700, 0.55, 3, HOT, k)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 100, AM, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "CALENTAMIENTO", W / 2, 214, HOT, k, 30)
        title(ctx, "¿CALENTAR ANTES DE LAS PESAS?", WH, 380, 90, k)
    elif i == 1:
        pill(ctx, "ESTUDIO EXPLICADO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "29 PERSONAS ENTRENADAS", WH, 380, 90, k)
        note(ctx, "CRUZADO · SIN CALENTAR VS. 1 O 2 SERIES DE APROXIMACIÓN · HASTA EL FALLO", k, 1072)
        src(ctx, "Enes et al., Sports Med Health Sci 2026 · doi:10.1016/j.smhs.2025.08.002", k, 1110)
    elif i == 2:
        pill(ctx, "EL RESULTADO", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "REPETICIONES TOTALES", WH, 380, 90, k)
        note(ctx, "ESQUEMA · DIFERENCIAS DESPRECIABLES A PEQUEÑAS ENTRE LAS 3 CONDICIONES", k, 1072)
        src(ctx, "Enes et al., Sports Med Health Sci 2026", k, 1110)
    elif i == 3:
        pill(ctx, "REVISIÓN SISTEMÁTICA", W / 2, 214, HOT, k, 30, filled=True)
        title(ctx, "SI VAS PESADO, CAMBIA", WH, 380, 90, k)
        note(ctx, "31 ENSAYOS (TREN SUPERIOR) · EVIDENCIA FUERTE PARA CALENTAR CON CARGAS ALTAS", k, 1072)
        src(ctx, "McCrary et al., Br J Sports Med 2015 · doi:10.1136/bjsports-2014-094228", k, 1110)
    elif i == 4:
        pill(ctx, "METAANÁLISIS", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "MÚSCULO CALIENTE = MÁS EXPLOSIVO", WH, 380, 80, k)
        note(ctx, "33 ESTUDIOS · ≈3,7 %/°C EN POTENCIA Y RAPIDEZ DE FUERZA · NO EN FUERZA MÁXIMA", k, 1072)
        src(ctx, "Wilson et al., J Sport Health Sci 2025 · doi:10.1016/j.jshs.2025.101024", k, 1110)
    elif i == 5:
        pill(ctx, "OJO", W / 2, 214, NO, k, 32, filled=True)
        title(ctx, "CALENTAR DE MENTIRA NO SIRVE", WH, 380, 84, k)
        note(ctx, "40 HOMBRES ENTRENADOS · 6 REPS AL 40 % DE LA CARGA NO OPTIMIZÓ EL RENDIMIENTO", k, 1072)
        src(ctx, "Ribeiro et al., Int J Environ Res Public Health 2020 · doi:10.3390/ijerph17186882", k, 1110)
    elif i == 6:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, OK, k, 30, filled=True)
        title(ctx, "CÓMO CALENTAR SIN PERDER TIEMPO", WH, 380, 80, k)
        note(ctx, "ESQUEMA · AJÚSTALO A TU EJERCICIO Y A CÓMO TE SIENTES", k, 1072)
    elif i == 7:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 69 · CALENTAMIENTO")
