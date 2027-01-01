"""v084 · Mismo ejercicio, distinta mitad: ¿cuál hizo crecer más tu pantorrilla? (serie MEDIA REPETICIÓN · PANTORRILLA)
Fuentes verificadas (PubMed):
- Kassiano et al. 2023, J Strength Cond Res 37(9):1746-1753 (doi:10.1519/JSC.0000000000004460, PMID 37015016):
  42 mujeres jóvenes, 8 semanas, 3 días/semana, elevación de talones en prensa horizontal, 3 series de 15–20RM.
  COMPLETO (tobillo −25° a +25°), INICIAL (−25° a 0°, gemelo estirado), FINAL (0° a +25°). Grosor por ecografía.
  Gemelo medial: INICIAL +15,2 % vs COMPLETO +6,7 % y FINAL +3,4 % (p ≤ 0,009).
  Gemelo lateral: INICIAL +14,9 % vs FINAL +6,2 % (p < 0,024); vs COMPLETO +7,3 % (p = 0,060, no significativo).
- Pedrosa et al. 2022, Eur J Sport Sci 22(8):1250-1260 (doi:10.1080/17461391.2021.1927199): extensión de rodilla,
  45 mujeres sin entrenar; la mitad inicial (100°–65°, músculo estirado) creció más que la final y que la completa en
  el 50–70 % del muslo; la mitad final se pareció al control en el 60 % y 70 %.
- Pedrosa et al. 2023, Sports 11(2):39 (doi:10.3390/sports11020039): curl predicador, 19 mujeres, un brazo por mitad;
  la mitad inicial creció más en el 70 % del bíceps; en el 50 % y en la suma, similar.
- Matiz: Wolf et al. 2023, Int J Strength Cond 3(1) (ROM parcial vs completo: diferencias triviales a pequeñas;
  ventaja de parciales largas con IC que cruza el cero) y Varovic et al. 2025, Int J Sports Med 46(14):1027-1036
  (doi:10.1055/a-2615-4935; 12 estudios: longitud muscular larga o corta, efectos parecidos).
Paleta: noche índigo + ámbar (HUD) + rosa (mitad de abajo, estirada) + celeste (mitad de arriba) + lima (completa)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.64, 0.26)   # ámbar-naranja (HUD)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.040, 0.036, 0.100], [0.008, 0.008, 0.028])
from engine_ext import *
CY = ACC
LO = (1.0, 0.42, 0.70)    # rosa: mitad de abajo (gemelo estirado)
HI = (0.42, 0.82, 1.0)    # celeste: mitad de arriba (en puntas)
FU = (0.70, 1.0, 0.40)    # lima: recorrido completo
CE = (0.86, 0.90, 1.0)    # huesos / estructura
LF = 150                  # largo del pie (de la bola al talón)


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
    sz = fit_size(ctx, s, F_BIG, size, W - 260)
    text(ctx, s, 0, 0, F_BIG, sz, col, 1, align="center")
    if sub:
        s2 = fit_size(ctx, sub, F_MONO, 28, W - 300, True)
        text(ctx, sub, 0, 56, F_MONO, s2, subcol, 1, align="center", bold=True)
    ctx.restore()


def wave(t, speed=1.0):
    return 0.5 - 0.5 * math.cos(t * speed * 2.6)


def chip(ctx, cx, y, s, col, k, size=30):
    if k <= 0: return
    font(ctx, F_MONO, size, True); tw = ctx.text_extents(s).x_advance
    rrect(ctx, cx - tw / 2 - 26, y, tw + 52, 62, 31); ctx.set_source_rgba(*col, 0.12 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(3); ctx.stroke()
    text(ctx, s, cx, y + 42, F_MONO, size, WH, k, align="center", bold=True)


def card(ctx, x, y, w, h, col, k, head, sub, sub2=None):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 54, w - 40)
    text(ctx, head, x + w / 2, y + 70, F_BIG, sz, WH, k, align="center")
    sz2 = fit_size(ctx, sub, F_MONO, 24, w - 30, True)
    text(ctx, sub, x + w / 2, y + 114, F_MONO, sz2, col, k, align="center", bold=True)
    if sub2:
        sz3 = fit_size(ctx, sub2, F_MONO, 22, w - 30, True)
        text(ctx, sub2, x + w / 2, y + 150, F_MONO, sz3, WH, k, align="center", bold=True)


def bar(ctx, x, base, w, maxh, v, vmax, col, k, val, lab, lab2=None, hl=False):
    if k <= 0: return
    hh = maxh * v / vmax * k
    rrect(ctx, x, base - max(hh, 6), w, max(hh, 6), 12)
    ctx.set_source_rgba(*col, (0.45 if hl else 0.25) * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(5 if hl else 3.5); ctx.stroke()
    text(ctx, val, x + w / 2, base - max(hh, 6) - 22, F_BIG, 58 if hl else 48, WH, k, align="center")
    text(ctx, lab, x + w / 2, base + 42, F_MONO, 26, col, k, align="center", bold=True)
    if lab2: text(ctx, lab2, x + w / 2, base + 76, F_MONO, 22, MU, k, align="center", bold=True)


# ------------------------------------------------------------------ módulo: tobillo en un escalón (ESQUEMA)
def _belly(ctx, p0, p1, bulge, peak=0.42):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    outs, ins = [], []
    for j in range(21):
        f = j / 20
        if f <= peak: w = math.sin(math.pi / 2 * f / peak)
        else: w = math.cos(math.pi / 2 * (f - peak) / (1 - peak))
        w = bulge * max(0.0, w)
        x = p0[0] + dx * f; y = p0[1] + dy * f
        outs.append((x + nx * w, y + ny * w)); ins.append((x - nx * w * 0.25, y - ny * w * 0.25))
    ctx.move_to(*outs[0])
    for p in outs[1:]: ctx.line_to(*p)
    for p in reversed(ins): ctx.line_to(*p)
    ctx.close_path()


def ankle_fig(ctx, cx, cy, s, ang, a, t=0.0, gcol=LO, glow=0.5, zones=None, marker=True, step=True):
    """Pierna de perfil sobre un escalón (mira a la derecha), pivote = bola del pie en (cx,cy).
    ang en grados: −25 = talón abajo (gemelo estirado), 0 = pie plano, +25 = en puntas.
    zones: lista de (a0, a1, color) para el arco de recorrido alrededor del talón."""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    r = math.radians(ang)
    d = (-math.cos(r), -math.sin(r)); n = (math.sin(r), -math.cos(r))
    heel = (d[0] * LF, d[1] * LF)
    ank = (d[0] * LF * 0.66 + n[0] * 48, d[1] * LF * 0.66 + n[1] * 48)
    knee = (ank[0] + 6, ank[1] - 300)
    hip = (knee[0] - 10, knee[1] - 250)
    # escalón
    if step:
        rrect(ctx, -26, 8, 230, 46, 8); ctx.set_source_rgba(*MU, 0.22 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*MU, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
    # arco del recorrido (posiciones del talón)
    if zones:
        for (a0, a1, col) in zones:
            ctx.new_path(); ctx.arc(0, 0, LF + 46, math.pi + math.radians(a0), math.pi + math.radians(a1))
            ctx.set_source_rgba(*col, 0.22 * a); ctx.set_line_width(34); ctx.stroke_preserve()
            ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(8); ctx.stroke()
        if marker:
            mx, my = math.cos(math.pi + r) * (LF + 46), math.sin(math.pi + r) * (LF + 46)
            ctx.new_path(); ctx.arc(mx, my, 13, 0, 6.283); ctx.set_source_rgba(*WH, a); ctx.fill()
    # muslo y huesos
    ctx.move_to(*hip); ctx.line_to(*knee); ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(13); ctx.stroke()
    for sg in (-1, 1):
        ctx.move_to(hip[0] + sg * 58, hip[1]); ctx.line_to(knee[0] + sg * 46, knee[1] - 10)
    ctx.set_source_rgba(*CE, 0.35 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.move_to(*knee); ctx.line_to(*ank); ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(12); ctx.stroke()
    ctx.new_path(); ctx.arc(knee[0], knee[1], 20, 0, 6.283); ctx.set_source_rgba(*CE, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, a); ctx.set_line_width(4); ctx.stroke()
    # pie
    toe = (46, 4)
    ctx.move_to(*heel); ctx.line_to(*ank); ctx.line_to(0, 0); ctx.line_to(*toe)
    ctx.set_source_rgba(*CE, 0.9 * a); ctx.set_line_width(12); ctx.stroke()
    ctx.move_to(*heel); ctx.line_to(0, 0); ctx.set_source_rgba(*CE, 0.5 * a); ctx.set_line_width(5); ctx.stroke()
    # gemelo (parte posterior = izquierda): más largo y fino con el talón abajo
    o = (knee[0] - 34, knee[1] - 30)
    ins = (ank[0] - 40, ank[1] - 118)
    bul = 54 * (1 + 0.012 * ang)
    _belly(ctx, o, ins, bul)
    ctx.set_source_rgba(*gcol, (0.10 + 0.35 * glow) * a); ctx.fill_preserve()
    ctx.set_source_rgba(*gcol, (0.35 + 0.6 * glow) * a); ctx.set_line_width(4); ctx.stroke()
    if glow > 0.5:
        for j in range(3):
            f = (t * 0.8 + j / 3) % 1
            x = o[0] + (ins[0] - o[0]) * (0.2 + 0.6 * f) - 24; y = o[1] + (ins[1] - o[1]) * (0.2 + 0.6 * f)
            ctx.new_path(); ctx.arc(x, y, 5, 0, 6.283); ctx.set_source_rgba(*WH, 0.7 * glow * a * math.sin(math.pi * f)); ctx.fill()
    # tendón de Aquiles
    ctx.move_to(*ins); ctx.curve_to(ins[0] - 2, ins[1] + 50, heel[0] + 4, heel[1] - 50, heel[0] + 2, heel[1] - 8)
    ctx.set_source_rgba(*WH, 0.8 * a); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()


def osc(t, a0, a1, speed=1.0):
    return a0 + (a1 - a0) * wave(t, speed)


def joint_glyph(ctx, cx, cy, s, base_ang, a0, a1, amid, ph, col_lo, col_hi, a, lab):
    """Icono de articulación (ESQUEMA): segmento fijo + segmento que gira; arco con la mitad inicial (músculo
    estirado) y la final. Ángulos en grados, pantalla (0 = derecha, positivo = horario)."""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    bx, by = math.cos(math.radians(base_ang)) * 170, math.sin(math.radians(base_ang)) * 170
    ctx.move_to(bx, by); ctx.line_to(0, 0); ctx.set_source_rgba(*CE, 0.9 * a); ctx.set_line_width(16); ctx.stroke()
    for (p0, p1, col) in ((a0, amid, col_lo), (amid, a1, col_hi)):
        lo, hi = sorted((math.radians(p0), math.radians(p1)))
        ctx.new_path(); ctx.arc(0, 0, 150, lo, hi)
        ctx.set_source_rgba(*col, 0.22 * a); ctx.set_line_width(30); ctx.stroke_preserve()
        ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(7); ctx.stroke()
    cur = math.radians(a0 + (amid - a0) * ph)
    ctx.move_to(0, 0); ctx.line_to(math.cos(cur) * 160, math.sin(cur) * 160)
    ctx.set_source_rgba(*col_lo, a); ctx.set_line_width(14); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 0, 18, 0, 6.283); ctx.set_source_rgba(*WH, a); ctx.fill()
    ctx.restore()
    text(ctx, lab, cx, cy + 250 * s, F_BIG, 52, WH, a, align="center")


def people(ctx, n, cx, y0, k, cols=7, col=LO):
    shown = int(n * clamp(k))
    for j in range(shown):
        r_, c_ = divmod(j, cols)
        x = cx + (c_ - (cols - 1) / 2) * 64; y = y0 + r_ * 74
        ctx.new_path(); ctx.arc(x, y, 12, 0, 6.283); ctx.set_source_rgba(*col, 0.95); ctx.fill()
        ctx.move_to(x, y + 18); ctx.line_to(x, y + 46); ctx.set_source_rgba(*col, 0.95); ctx.set_line_width(8); ctx.stroke()


Z_LO = [(-25, 0, LO)]
Z_HI = [(0, 25, HI)]
Z_FU = [(-25, 25, FU)]


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        ankle_fig(ctx, 300, 900, 0.78, osc(t, -25, 0), k, t, LO, 0.9, Z_LO)
        ankle_fig(ctx, 800, 900, 0.78, osc(t, 0, 25), k, t, HI, 0.5, Z_HI)
        text(ctx, "MITAD DE ABAJO", 300, 1000, F_BIG, 56, LO, k, align="center")
        text(ctx, "MITAD DE ARRIBA", 790, 1000, F_BIG, 56, HI, k, align="center")
        pop(ctx, "VS", 545, 640, 96, AM, easeb((u - 0.25) / 0.45))
    elif i == 1:
        k1 = ease((u - 0.1) / 1.6)
        people(ctx, 42, 540, 500, k1)
        ks = [ease((u - lt(1) - x) / 0.5) for x in (0.6, 2.6, 3.6)]
        chip(ctx, 250, 1000, "42 MUJERES", LO, ks[0]); chip(ctx, 540, 1000, "8 SEMANAS", CY, ks[1])
        chip(ctx, 830, 1000, "3× SEMANA", CY, ks[2])
    elif i == 2:
        k1 = ease((u - 0.1) / 0.5); k2 = ease((u - lt(2) - 2.0) / 0.5); k3 = ease((u - lt(2) - 4.6) / 0.5)
        ankle_fig(ctx, 235, 840, 0.50, osc(t, -25, 25), k1, t, FU, 0.6, Z_FU)
        ankle_fig(ctx, 555, 840, 0.50, osc(t, -25, 0), k2, t, LO, 0.9, Z_LO)
        ankle_fig(ctx, 875, 840, 0.50, osc(t, 0, 25), k3, t, HI, 0.5, Z_HI)
        text(ctx, "COMPLETA", 215, 930, F_BIG, 50, FU, k1, align="center")
        text(ctx, "ABAJO", 540, 930, F_BIG, 50, LO, k2, align="center")
        text(ctx, "ARRIBA", 860, 930, F_BIG, 50, HI, k3, align="center")
        text(ctx, "−25° A +25°", 215, 975, F_MONO, 24, MU, k1, align="center", bold=True)
        text(ctx, "ESTIRADO", 540, 975, F_MONO, 24, MU, k2, align="center", bold=True)
        text(ctx, "EN PUNTAS", 860, 975, F_MONO, 24, MU, k3, align="center", bold=True)
    elif i == 3:
        kb = [ease((u - lt(3) - x) / 0.9) for x in (0.3, 3.4, 4.6)]
        base = 960
        bar(ctx, 150, base, 220, 420, 15.2, 15.2, LO, kb[0], "+15,2 %", "ABAJO", "ESTIRADO", hl=True)
        bar(ctx, 430, base, 220, 420, 6.7, 15.2, FU, kb[1], "+6,7 %", "COMPLETA")
        bar(ctx, 710, base, 220, 420, 3.4, 15.2, HI, kb[2], "+3,4 %", "ARRIBA", "EN PUNTAS")
    elif i == 4:
        kb = [ease((u - lt(4) - x) / 0.9) for x in (0.6, 0.9, 2.6)]
        base = 960
        bar(ctx, 150, base, 220, 420, 14.9, 14.9, LO, kb[0], "+14,9 %", "ABAJO", "ESTIRADO", hl=True)
        bar(ctx, 430, base, 220, 420, 7.3, 14.9, FU, kb[1] * 0.55, "+7,3 %", "COMPLETA")
        bar(ctx, 710, base, 220, 420, 6.2, 14.9, HI, kb[2], "+6,2 %", "ARRIBA", "EN PUNTAS", hl=True)
    elif i == 5:
        k1 = ease((u - 0.1) / 0.5); k2 = ease((u - lt(5) - 1.4) / 0.5)
        ph = wave(t)
        joint_glyph(ctx, 300, 640, 0.95, 180, 100, 30, 65, ph, LO, HI, k1, "CUÁDRICEPS")
        joint_glyph(ctx, 800, 640, 0.95, 225, 45, -90, -23, ph, LO, HI, k2, "BÍCEPS")
        text(ctx, "45 MUJERES · EXTENSIÓN", 300, 940, F_MONO, 22, LO, k1, align="center", bold=True)
        text(ctx, "19 MUJERES · CURL", 800, 940, F_MONO, 22, LO, k2, align="center", bold=True)
        text(ctx, "ESTIRADO > FINAL", 300, 980, F_MONO, 26, WH, k1, align="center", bold=True)
        text(ctx, "ESTIRADO > FINAL", 800, 980, F_MONO, 26, WH, k2, align="center", bold=True)
    elif i == 6:
        kw = easeb((u - 0.1) / 0.5)
        if kw > 0:
            ctx.save(); ctx.translate(540, 590); ctx.scale(kw, kw)
            ctx.move_to(0, -120); ctx.line_to(130, 100); ctx.line_to(-130, 100); ctx.close_path()
            ctx.set_source_rgba(*AM, 0.15); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 1); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "!", 0, 76, F_BIG, 150, AM, 1, align="center")
            ctx.restore()
        items = [("ESTUDIOS DE 19 A 45 PERSONAS", 0.5, WH), ("METAANÁLISIS: DIFERENCIAS", 2.6, AM), ("TRIVIALES A PEQUEÑAS", 2.6, AM)]
        for j, (s_, dt, col) in enumerate(items):
            kk = ease((u - lt(6) - dt) / 0.4)
            text(ctx, s_, 540, 800 + j * 56, F_MONO, 34, col, kk, align="center", bold=True)
    elif i == 7:
        c1 = ease((u - lt(7) - 0.5) / 0.5); c2 = ease((u - lt(7) - 2.2) / 0.5)
        ankle_fig(ctx, 560, 770, 0.50, osc(t, -25, 25, 0.9), k, t, FU, 0.7, [(-25, 0, LO), (0, 25, FU)])
        card(ctx, 140, 830, 380, 170, FU, c1, "BAJA EL TALÓN", "EN CADA REPETICIÓN", "RECORRIDO COMPLETO")
        card(ctx, 560, 830, 380, 170, LO, c2, "¿PARCIALES?", "QUE SEAN ABAJO", "CON EL GEMELO ESTIRADO")
    elif i == 8:
        ankle_fig(ctx, 790, 900, 0.60, osc(t, -25, 0), k, t, LO, 0.9, Z_LO)
        pop(ctx, "SÍGUEME", 330, 760, 92, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    S1 = "Kassiano et al., J Strength Cond Res 2023 · doi:10.1519/JSC.0000000000004460"
    if i == 0:
        pill(ctx, "MEDIA REPETICIÓN · PANTORRILLA", W / 2, 214, LO, k, 30)
        title(ctx, "¿QUÉ MITAD CRECE MÁS?", WH, 380, 96, k)
        note(ctx, "ESQUEMA DE LA ELEVACIÓN DE TALONES", k, 1092)
    elif i == 1:
        pill(ctx, "ENSAYO ALEATORIZADO · BRASIL", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "ELEVACIÓN DE TALONES", WH, 380, 92, k)
        note(ctx, "MUJERES JÓVENES · PRENSA HORIZONTAL · 3 SERIES DE 15–20 REPETICIONES", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 2:
        pill(ctx, "3 GRUPOS · MISMO EJERCICIO", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "DISTINTA MITAD", WH, 380, 96, k)
        note(ctx, "ESQUEMA · 0° = PIE A 90° DE LA PIERNA · EN EL ESTUDIO SE USÓ UNA PRENSA", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 3:
        pill(ctx, "GROSOR POR ECOGRAFÍA · 8 SEMANAS", W / 2, 214, LO, k, 30, filled=True)
        title(ctx, "GEMELO INTERNO", WH, 380, 96, k)
        note(ctx, "GASTROCNEMIO MEDIAL · ABAJO > COMPLETA Y > ARRIBA (p ≤ 0,009)", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 4:
        pill(ctx, "GROSOR POR ECOGRAFÍA · 8 SEMANAS", W / 2, 214, HI, k, 30, filled=True)
        title(ctx, "GEMELO EXTERNO", WH, 380, 96, k)
        note(ctx, "ABAJO > ARRIBA (p < 0,024) · ABAJO VS. COMPLETA: SIN DIFERENCIA CLARA (p = 0,06)", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 5:
        pill(ctx, "OTROS MÚSCULOS", W / 2, 214, LO, k, 30, filled=True)
        title(ctx, "EL MISMO PATRÓN", WH, 380, 96, k)
        note(ctx, "ESQUEMA · MÁS CRECIMIENTO EN ALGUNAS ZONAS DEL MÚSCULO, NO EN TODAS", k, 1092)
        src(ctx, "Pedrosa et al., Eur J Sport Sci 2022 · Sports 2023 · doi:10.1080/17461391.2021.1927199", k, 1130)
    elif i == 6:
        pill(ctx, "OJO CON EL TAMAÑO", W / 2, 214, RD, k, 30, filled=True)
        title(ctx, "FALTA CONFIRMARLO", WH, 380, 92, k)
        note(ctx, "12 ESTUDIOS: MÚSCULO LARGO O CORTO DIO GANANCIAS PARECIDAS (VAROVIC 2025)", k, 1092)
        src(ctx, "Wolf et al., Int J Strength Cond 2023 · Varovic et al., Int J Sports Med 2025 · doi:10.1055/a-2615-4935", k, 1130)
    elif i == 7:
        pill(ctx, "EN TU RUTINA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "TU PRÓXIMA PANTORRILLA", WH, 380, 90, k)
        src(ctx, "Kassiano 2023 · Pedrosa 2022 y 2023 · Wolf 2023 · Varovic 2025", k, 1130)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 84 · MEDIA REPETICIÓN")
