"""v078 · ¿Drop sets o series normales: cuál da más músculo? (comparación práctica · serie MÉTODOS)
Fuentes verificadas en PubMed:
- Sødal et al. 2023, Sports Med Open 9(1):66 (doi:10.1186/s40798-023-00620-5): revisión y metaanálisis, 6 estudios (142 personas);
  sin diferencia en hipertrofia entre drop sets y series tradicionales; algunas modalidades tomaron de la mitad a un tercio del tiempo.
- Havers et al. 2026, Sports Med Open 12(1) (doi:10.1186/s40798-026-01012-1): metaanálisis de 12 estudios (274 personas); sin diferencia
  en hipertrofia (SMD 0,04) ni fuerza (SMD −0,04); más esfuerzo percibido (SMD 1,62) y lactato (SMD 0,67) con drop sets.
- Angleri et al. 2017, Eur J Appl Physiol 117(2):359-369 (doi:10.1007/s00421-016-3529-1): 32 personas, una pierna por método, 12 semanas,
  volumen igualado; área del cuádriceps +7,8 % (drop set) vs +7,6 % (tradicional).
- Ozaki et al. 2018, J Sports Sci 36(6):691-696 (doi:10.1080/02640414.2017.1331042): 9 hombres sin experiencia, curl con mancuerna 8 semanas;
  1 serie al 80 % con descensos hasta el 30 % hizo crecer el área de los flexores del codo igual que 3 series, con menos tiempo por sesión.
- Tsartsapakis et al. 2026, J Funct Morphol Kinesiol 11(1):80 (doi:10.3390/jfmk11010080): 23 estudios; drop sets con adaptaciones
  comparables a las series tradicionales cuando se iguala volumen y esfuerzo.
Serie DROP SETS · paleta petróleo noche + menta (HUD) + naranja (drop set) + azul cielo (series normales)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.42, 1.0, 0.82)   # menta (HUD)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.020, 0.075, 0.085], [0.004, 0.014, 0.022])
from engine_ext import *
CY = ACC
DS = (1.0, 0.56, 0.20)    # naranja: drop set
TR = (0.42, 0.70, 1.0)    # azul cielo: series normales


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
def dumbbell(ctx, cx, cy, s, plates, col, a, bob=0.0):
    """mancuerna horizontal; plates = cuántos discos por lado (puede ser fraccionario al animar)"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy + bob); ctx.scale(s, s)
    ctx.move_to(-150, 0); ctx.line_to(150, 0); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(14)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    n = int(math.ceil(plates))
    for sg in (-1, 1):
        for j in range(n):
            fa = clamp(plates - j)
            h = 150 - j * 22; w = 26
            x = sg * (62 + j * 32)
            rrect(ctx, x - w / 2, -h / 2, w, h, 7)
            ctx.set_source_rgba(*col, 0.18 * a * fa); ctx.fill_preserve()
            ctx.set_source_rgba(*col, a * fa); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def xmark(ctx, x, y, col, a, r=16):
    ctx.move_to(x - r, y - r); ctx.line_to(x + r, y + r); ctx.move_to(x + r, y - r); ctx.line_to(x - r, y + r)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()


def steps(ctx, x0, base, w, hmax, k, mode, col, a=1.0, labels=True):
    """diagrama carga-tiempo. mode 'drop': 3 bloques seguidos que bajan (fallo en cada uno).
       mode 'trad': 3 bloques iguales separados por descanso."""
    if a <= 0: return
    ctx.move_to(x0, base - hmax - 30); ctx.line_to(x0, base); ctx.line_to(x0 + w, base)
    ctx.set_source_rgba(*MU, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
    text(ctx, "CARGA", x0 + 8, base - hmax - 42, F_MONO, 20, MU, a, bold=True)
    if labels: text(ctx, "TIEMPO →", x0 + w, base + 34, F_MONO, 20, MU, a, align="right", bold=True)
    if mode == "drop":
        hs = [1.0, 0.72, 0.48]; bw = w / 3 - 6; xs = [x0 + 6 + j * (bw) for j in range(3)]
    else:
        hs = [0.8, 0.8, 0.8]; bw = w / 5.4; xs = [x0 + 10 + j * (bw * 2.1) for j in range(3)]
    for j in range(3):
        kk = ease((k - j * 0.28) / 0.35)
        if kk <= 0: continue
        h = hmax * hs[j]; ww = bw * kk
        rrect(ctx, xs[j], base - h, ww, h, 8)
        ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
        if labels and kk > 0.95:
            xmark(ctx, xs[j] + bw - 4, base - h - 26, RD, a, 12)
        if mode == "trad" and j < 2 and kk > 0.95 and labels:
            text(ctx, "zZ", xs[j] + bw * 1.55, base - 30, F_MONO, 24, MU, a, align="center", bold=True)
    if mode == "drop" and labels:
        for j in range(2):
            kk = ease((k - (j + 1) * 0.28) / 0.3)
            if kk <= 0: continue
            xa = xs[j + 1] + 12; ya = base - hmax * hs[j] + 22
            ctx.move_to(xa - 4, ya); ctx.line_to(xa + 24, ya + 30)
            ctx.set_source_rgba(*AM, a * kk); ctx.set_line_width(4); ctx.stroke()


def leg_bar(ctx, cx, top, col, k, val, lab):
    leg(ctx, cx, top, 0.62, k, col, 0.10, 1.0 + 0.10 * k)
    pop(ctx, val, cx, top + 470, 80, WH, k)
    text(ctx, lab, cx, top + 530, F_MONO, 28, col, k, align="center", bold=True)


def tiles(ctx, cx, cy, n, k, t):
    """n cuadros (estudios) que aparecen en grilla"""
    cols = 6; sz = 62; gap = 18
    tw = cols * sz + (cols - 1) * gap; x0 = cx - tw / 2
    for j in range(n):
        kk = ease((k * n - j) / 1.5)
        if kk <= 0: continue
        r, c = divmod(j, cols)
        x = x0 + c * (sz + gap); y = cy + r * (sz + gap)
        rrect(ctx, x, y, sz, sz, 10)
        ctx.set_source_rgba(*CY, 0.14 * kk); ctx.fill_preserve(); ctx.set_source_rgba(*CY, 0.9 * kk); ctx.set_line_width(3); ctx.stroke()
        # mini barras gemelas dentro del cuadro (= iguales)
        for q, col in enumerate((DS, TR)):
            hh = 30 + 4 * math.sin(j * 1.7)
            ctx.rectangle(x + 14 + q * 20, y + sz - 10 - hh * kk, 14, hh * kk); ctx.set_source_rgba(*col, 0.9 * kk); ctx.fill()


def equal_row(ctx, y, lab, k):
    if k <= 0: return
    text(ctx, lab, 330, y, F_BIG, 64, WH, k, align="center")
    text(ctx, "DROP", 600, y - 6, F_MONO, 30, DS, k, align="center", bold=True)
    text(ctx, "=", 710, y, F_BIG, 70, AM, k, align="center")
    text(ctx, "NORMAL", 830, y - 6, F_MONO, 30, TR, k, align="center", bold=True)


def tbar(ctx, y, frac, col, k, lab, val):
    x0 = 170; wmax = 740
    ww = wmax * frac * k
    rrect(ctx, x0, y, max(ww, 10), 64, 32); ctx.set_source_rgba(*col, 0.25 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    text(ctx, lab, x0, y - 18, F_MONO, 26, col, k, bold=True)
    if k > 0.6: text(ctx, val, x0 + ww - 24, y + 45, F_MONO, 28, WH, k, align="right", bold=True)


def arm(ctx, cx, cy, s, col, a, pump=0.0):
    """brazo flexionado de perfil con bíceps"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    b = 1 + 0.25 * pump
    ctx.move_to(-120, 60)
    ctx.curve_to(-120, -10, -60, -40 - 50 * b, 10, -30 - 30 * b)   # bíceps
    ctx.curve_to(50, -40, 70, -120, 80, -170)                    # antebrazo arriba
    ctx.line_to(130, -175); ctx.curve_to(120, -100, 110, 20, 40, 60)
    ctx.close_path()
    ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.arc(105, -200, 34, 0, 6.283); ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()


def card(ctx, x, y, w, h, col, k, head, sub):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 58, w - 40)
    text(ctx, head, x + w / 2, y + 74, F_BIG, sz, WH, k, align="center")
    sz2 = fit_size(ctx, sub, F_MONO, 24, w - 30, True)
    text(ctx, sub, x + w / 2, y + 122, F_MONO, sz2, col, k, align="center", bold=True)


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        pl = 3 - 2 * clamp(((u - 0.6) % 3.0) / 2.2)
        dumbbell(ctx, 540, 600, 1.35, pl, DS, k, bob=-abs(math.sin(t * 3.0)) * 24)
        for j in range(3):
            ya = 760 + j * 46 + ((t * 80) % 46)
            ctx.move_to(540 - 22, ya); ctx.line_to(540, ya + 22); ctx.line_to(540 + 22, ya)
            ctx.set_source_rgba(*AM, 0.7 * k); ctx.set_line_width(5); ctx.stroke()
        pop(ctx, "¿MÁS MÚSCULO?", 540, 1010, 76, AM, easeb((u - lt(0) - 2.0) / 0.5))
    elif i == 1:
        kk = clamp((u - lt(1) - 0.3) / 3.6)
        steps(ctx, 190, 950, 700, 420, kk, "drop", DS, k)
        text(ctx, "SIN DESCANSO ENTRE BAJADAS", 540, 1010, F_MONO, 26, AM, ease((u - lt(1) - 3.0) / 0.5), align="center", bold=True)
    elif i == 2:
        k1 = ease((u - lt(2) - 0.4) / 0.8); k2 = ease((u - lt(2) - 1.2) / 0.8)
        leg_bar(ctx, 330, 440, DS, k1, "+7,8 %", "DROP SET")
        leg_bar(ctx, 750, 440, TR, k2, "+7,6 %", "NORMAL")
    elif i == 3:
        tiles(ctx, 540, 470, 12, clamp((u - lt(3) - 0.2) / 2.0), t)
        equal_row(ctx, 830, "MÚSCULO", ease((u - lt(3) - 3.0) / 0.5))
        equal_row(ctx, 940, "FUERZA", ease((u - lt(3) - 4.0) / 0.5))
    elif i == 4:
        k1 = ease((u - lt(4) - 0.3) / 0.9); k2 = ease((u - lt(4) - 2.6) / 0.9)
        tbar(ctx, 560, 1.0, TR, k1, "SERIES NORMALES", "100 %")
        tbar(ctx, 760, 0.42, DS, k2, "ALGUNOS DROP SETS", "½ – ⅓")
        pop(ctx, "MENOS TIEMPO", 540, 1000, 70, AM, easeb((u - lt(4) - 3.8) / 0.5))
    elif i == 5:
        k1 = ease((u - lt(5) - 0.3) / 0.6); k2 = ease((u - lt(5) - 1.6) / 0.6)
        steps(ctx, 130, 700, 360, 210, clamp((u - lt(5) - 0.3) / 1.6), "drop", DS, k1, labels=False)
        text(ctx, "1 SERIE + DESCENSOS", 310, 750, F_MONO, 24, DS, k1, align="center", bold=True)
        steps(ctx, 590, 700, 360, 210, clamp((u - lt(5) - 1.6) / 1.6), "trad", TR, k2, labels=False)
        text(ctx, "3 SERIES", 770, 750, F_MONO, 24, TR, k2, align="center", bold=True)
        k3 = easeb((u - lt(5) - 3.4) / 0.5)
        pop(ctx, "= CRECIÓ IGUAL", 540, 920, 80, AM, k3, sub="ÁREA DEL BÍCEPS (FLEXORES DEL CODO)")
    elif i == 6:
        kw = easeb((u - 0.1) / 0.5)
        if kw > 0:
            ctx.save(); ctx.translate(540, 560); ctx.scale(kw, kw)
            ctx.move_to(0, -110); ctx.line_to(120, 95); ctx.line_to(-120, 95); ctx.close_path()
            ctx.set_source_rgba(*AM, 0.15); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 1); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "!", 0, 72, F_BIG, 140, AM, 1, align="center")
            ctx.restore()
        k1 = ease((u - lt(6) - 0.8) / 0.6); k2 = ease((u - lt(6) - 2.4) / 0.6)
        gauge(ctx, 320, 860, 120, 0.88 * k1, k1, DS)
        text(ctx, "ESFUERZO", 320, 1010, F_MONO, 28, DS, k1, align="center", bold=True)
        gauge(ctx, 760, 860, 120, 0.72 * k2, k2, RD)
        text(ctx, "LACTATO", 760, 1010, F_MONO, 28, RD, k2, align="center", bold=True)
    elif i == 7:
        c1 = ease((u - lt(7) - 1.0) / 0.5); c2 = ease((u - lt(7) - 2.8) / 0.5); c3 = ease((u - lt(7) - 4.6) / 0.5)
        card(ctx, 140, 470, 800, 150, DS, c1, "¿POCO TIEMPO? 1 DROP SET AL FINAL", "EN EL ÚLTIMO EJERCICIO DEL MÚSCULO")
        card(ctx, 140, 660, 800, 150, CY, c2, "MÁQUINA O MANCUERNAS", "CAMBIAS EL PESO EN SEGUNDOS")
        card(ctx, 140, 850, 800, 150, TR, c3, "¿TIENES TIEMPO? SERIES NORMALES", "DAN EL MISMO MÚSCULO")
    elif i == 8:
        dumbbell(ctx, 540, 720, 1.0, 3, DS, k, bob=-abs(math.sin(t * 3.0)) * 18)
        pop(ctx, "SÍGUEME", 540, 1000, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "DROP SETS VS. SERIES NORMALES", W / 2, 214, DS, k, 30)
        title(ctx, "¿CUÁL DA MÁS MÚSCULO?", WH, 380, 86, k)
    elif i == 1:
        pill(ctx, "QUÉ ES UN DROP SET", W / 2, 214, DS, k, 30, filled=True)
        title(ctx, "FALLO → BAJAS → SIGUES", WH, 380, 86, k)
        note(ctx, "ESQUEMA", k, 1092)
    elif i == 2:
        pill(ctx, "ENSAYO · 32 PERSONAS · 12 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "CRECIÓ EL CUÁDRICEPS", WH, 380, 88, k)
        note(ctx, "UNA PIERNA CON CADA MÉTODO · MISMO VOLUMEN TOTAL", k, 1092)
        src(ctx, "Angleri et al., Eur J Appl Physiol 2017 · doi:10.1007/s00421-016-3529-1", k, 1130)
    elif i == 3:
        pill(ctx, "METAANÁLISIS 2026 · 12 ESTUDIOS · 274 PERSONAS", W / 2, 214, CY, k, 28, filled=True)
        title(ctx, "SIN DIFERENCIAS", WH, 380, 90, k)
        src(ctx, "Havers et al., Sports Med Open 2026 · doi:10.1186/s40798-026-01012-1", k, 1130)
    elif i == 4:
        pill(ctx, "LA VENTAJA REAL", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "TIEMPO DE ENTRENAMIENTO", WH, 380, 84, k)
        note(ctx, "SEGÚN LA MODALIDAD · NO TODOS LOS DROP SETS AHORRAN LO MISMO", k, 1092)
        src(ctx, "Sødal et al., Sports Med Open 2023 · doi:10.1186/s40798-023-00620-5", k, 1130)
    elif i == 5:
        pill(ctx, "ENSAYO · CURL CON MANCUERNA · 8 SEMANAS", W / 2, 214, DS, k, 30, filled=True)
        title(ctx, "1 SERIE VS. 3 SERIES", WH, 380, 90, k)
        note(ctx, "9 HOMBRES SIN EXPERIENCIA · DEL 80 % AL 30 % DE 1RM · ESTUDIO PILOTO", k, 1092)
        src(ctx, "Ozaki et al., J Sports Sci 2018 · doi:10.1080/02640414.2017.1331042", k, 1130)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "CUESTAN MÁS", WH, 380, 90, k)
        note(ctx, "MÁS ALTOS QUE EN SERIES NORMALES · MEDIDORES: ESQUEMA", k, 1092)
        src(ctx, "Havers et al., Sports Med Open 2026 · doi:10.1186/s40798-026-01012-1", k, 1130)
    elif i == 7:
        pill(ctx, "EN TU RUTINA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "CUÁNDO USARLOS", WH, 380, 90, k)
        src(ctx, "Tsartsapakis et al., J Funct Morphol Kinesiol 2026 · doi:10.3390/jfmk11010080", k, 1130)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 78 · DROP SETS")
