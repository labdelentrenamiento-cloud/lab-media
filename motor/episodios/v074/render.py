"""v074 · ¿Tríceps con la polea hacia abajo o por encima de la cabeza? (Maeo et al. 2023, Eur J Sport Sci:
21 adultos sin entrenamiento, extensión de codo en polea, un brazo por encima de la cabeza y el otro en posición
neutra (codo junto al cuerpo), 70 % 1RM, 5×10, 2/sem, 12 semanas; volumen por resonancia: tríceps completo
+19,9 % vs +13,9 % (1,4×), cabeza larga +28,5 % vs +19,6 % (1,5×), vasto lateral+medial +14,6 % vs +10,5 %;
cargas absolutas 34–39 % menores con el brazo arriba; matiz: metaanálisis Varovic et al. 2025 (12 estudios):
longitud muscular larga vs corta → hipertrofia regional parecida) · serie BRAZOS ·
paleta índigo noche + naranja (arriba) + celeste (abajo) + magenta (cabeza larga) + lavanda
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.72, 0.56, 1.0)   # lavanda


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.075, 0.040, 0.115], [0.014, 0.008, 0.028])
from engine_ext import *
CY = ACC
UPC = (1.0, 0.60, 0.22)    # naranja: brazo arriba
DWC = (0.40, 0.80, 1.0)    # celeste: brazo abajo
LH = (1.0, 0.38, 0.72)     # magenta: cabeza larga
CE = (0.85, 0.88, 1.0)     # huesos / estructura
NO = (1.0, 0.36, 0.42)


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
def rot(v, a):
    c, s_ = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c)


def belly(ctx, p0, p1, n, bulge, peak=0.5):
    """músculo fusiforme de p0 a p1 abultado hacia el vector unitario n"""
    out, inn = [], []
    for j in range(25):
        f = j / 24
        if f <= peak: w = math.sin(math.pi / 2 * f / peak)
        else: w = math.cos(math.pi / 2 * (f - peak) / (1 - peak))
        w = bulge * max(0.0, w) ** 0.8
        x = p0[0] + (p1[0] - p0[0]) * f; y = p0[1] + (p1[1] - p0[1]) * f
        out.append((x + n[0] * w, y + n[1] * w)); inn.append((x - n[0] * w * 0.15, y - n[1] * w * 0.15))
    ctx.move_to(*out[0])
    for p in out[1:]: ctx.line_to(*p)
    for p in reversed(inn): ctx.line_to(*p)
    ctx.close_path()


def wave(t, speed=1.0):
    return 0.5 - 0.5 * math.cos(t * 2.5 * speed)


def figure(ctx, sx, sy, s, mode, ext, a, t=0.0, col=DWC, lh=0.7, heads=0.6, cable=True, label_len=False):
    """persona de perfil (mira a la derecha) haciendo extensión de tríceps en polea.
    mode 'down' = codo pegado al cuerpo (pushdown); 'up' = brazo sobre la cabeza.
    ext 0 = codo flexionado, 1 = codo estirado. lh/heads = brillo de la cabeza larga / cabezas lateral+medial.
    Devuelve el largo de la cabeza larga (px sin escala)."""
    if a <= 0: return 0
    ctx.save(); ctx.translate(sx, sy); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    L1, L2 = 200, 180
    # cuerpo (holograma tenue)
    rrect(ctx, -62, -12, 118, 350, 46); ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.35 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.move_to(4, -12); ctx.line_to(8, -40); ctx.set_source_rgba(*CE, 0.35 * a); ctx.set_line_width(14); ctx.stroke()
    # escápula (origen de la cabeza larga)
    O = (-30, 36)
    ctx.move_to(-46, 8); ctx.line_to(-18, 14); ctx.line_to(-34, 96); ctx.close_path()
    ctx.set_source_rgba(*CE, 0.10 * a); ctx.fill_preserve(); ctx.set_source_rgba(*CE, 0.45 * a); ctx.set_line_width(2.5); ctx.stroke()
    if mode == "down":
        d = (0.0, 1.0); flex_max = math.radians(95)
    else:
        d = (0.16, -0.987); flex_max = math.radians(135)
    flex = flex_max * (1 - ext)
    E = (d[0] * L1, d[1] * L1)
    fd = rot(d, -flex)
    Hd = (E[0] + fd[0] * L2, E[1] + fd[1] * L2)
    n = rot(d, math.pi / 2)            # cara posterior del brazo
    # polea / cable
    if cable:
        P = (150, -170) if mode == "down" else (-230, 60)
        ctx.new_path(); ctx.arc(P[0], P[1], 18, 0, 6.283); ctx.set_source_rgba(*MU, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
        ctx.move_to(*P); ctx.line_to(*Hd); ctx.set_source_rgba(*WH, 0.45 * a); ctx.set_line_width(2.5); ctx.stroke()
    # cabezas lateral + medial (monoarticulares, nacen en el húmero)
    p0 = (d[0] * L1 * 0.28 + n[0] * 12, d[1] * L1 * 0.28 + n[1] * 12)
    p1 = (E[0] + n[0] * 12 - d[0] * 8, E[1] + n[1] * 12 - d[1] * 8)
    belly(ctx, p0, p1, n, 30 + 10 * (1 - ext), 0.55)
    ctx.set_source_rgba(*col, (0.08 + 0.30 * heads) * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, (0.35 + 0.6 * heads) * a); ctx.set_line_width(3.5); ctx.stroke()
    # cabeza larga (biarticular: cruza el hombro)
    q1 = (E[0] + n[0] * 22 - d[0] * 14, E[1] + n[1] * 22 - d[1] * 14)
    Ll = math.hypot(q1[0] - O[0], q1[1] - O[1])
    vx, vy = (q1[0] - O[0]) / Ll, (q1[1] - O[1]) / Ll
    nl = (-vy, vx)
    if nl[0] * n[0] + nl[1] * n[1] < 0: nl = (vy, -vx)
    bul = 44 * (190 / Ll) ** 1.2
    belly(ctx, O, q1, nl, bul, 0.45)
    ctx.set_source_rgba(*LH, (0.08 + 0.34 * lh) * a); ctx.fill_preserve()
    ctx.set_source_rgba(*LH, (0.35 + 0.6 * lh) * a); ctx.set_line_width(4); ctx.stroke()
    if lh > 0.6:   # fibras activas
        for j in range(3):
            f = (t * 0.9 + j / 3) % 1
            x = O[0] + (q1[0] - O[0]) * (0.15 + 0.7 * f) + nl[0] * bul * 0.4
            y = O[1] + (q1[1] - O[1]) * (0.15 + 0.7 * f) + nl[1] * bul * 0.4
            ctx.new_path(); ctx.arc(x, y, 5, 0, 6.283); ctx.set_source_rgba(*WH, 0.75 * lh * a * math.sin(math.pi * f)); ctx.fill()
    # huesos
    ctx.move_to(0, 0); ctx.line_to(*E); ctx.set_source_rgba(*CE, 0.92 * a); ctx.set_line_width(15); ctx.stroke()
    ctx.move_to(*E); ctx.line_to(*Hd); ctx.set_line_width(13); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 0, 22, 0, 6.283); ctx.set_source_rgba(*CE, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, a); ctx.set_line_width(4); ctx.stroke()
    ctx.new_path(); ctx.arc(*E, 15, 0, 6.283); ctx.set_source_rgba(*WH, 0.85 * a); ctx.fill()
    # agarre (cuerda)
    pd = rot(fd, math.pi / 2)
    ctx.move_to(Hd[0] - pd[0] * 26, Hd[1] - pd[1] * 26); ctx.line_to(Hd[0] + pd[0] * 26, Hd[1] + pd[1] * 26)
    ctx.set_source_rgba(*AM, a); ctx.set_line_width(12); ctx.stroke()
    # cabeza (se dibuja al final para que no la tape el brazo)
    ctx.new_path(); ctx.arc(14, -88, 46, 0, 6.283); ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(3.5); ctx.stroke()
    ctx.new_path(); ctx.arc(40, -92, 5, 0, 6.283); ctx.set_source_rgba(*CE, 0.9 * a); ctx.fill()
    if label_len:
        text(ctx, f"{Ll / 1.9:.0f}", (O[0] + q1[0]) / 2 + nl[0] * 90, (O[1] + q1[1]) / 2 + nl[1] * 90, F_MONO, 30, LH, a, align="center", bold=True)
    ctx.restore()
    return Ll


def card(ctx, x, y, w, h, col, k, head, sub):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 58, w - 40)
    text(ctx, head, x + w / 2, y + 74, F_BIG, sz, WH, k, align="center")
    sz2 = fit_size(ctx, sub, F_MONO, 24, w - 30, True)
    text(ctx, sub, x + w / 2, y + 122, F_MONO, sz2, col, k, align="center", bold=True)


def bar(ctx, x, base, w, maxh, v, vmax, col, k, val, lab):
    hh = maxh * v / vmax * k
    rrect(ctx, x, base - max(hh, 6), w, max(hh, 6), 10); ctx.set_source_rgba(*col, 0.3 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    text(ctx, val, x + w / 2, base - max(hh, 6) - 18, F_MONO, 38, WH, k, align="center", bold=True)
    text(ctx, lab, x + w / 2, base + 42, F_MONO, 24, col, k, align="center", bold=True)


def mri(ctx, cx, cy, r, t, a, lk=1.0, hk=1.0):
    """corte transversal del brazo (esquema): húmero, bíceps adelante, tríceps atrás (cabeza larga + lateral/medial)"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.set_source_rgba(*CE, 0.06 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.7 * a); ctx.set_line_width(4); ctx.stroke()
    # bíceps (arriba = adelante)
    ctx.save(); ctx.translate(0, -r * 0.52); ctx.scale(0.62, 0.36); ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*MU, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    # tríceps lateral + medial (abajo-derecha) y cabeza larga (abajo-izquierda)
    ctx.save(); ctx.translate(r * 0.30, r * 0.46); ctx.scale(0.44, 0.38); ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*DWC, 0.30 * hk * a); ctx.fill_preserve(); ctx.set_source_rgba(*DWC, 0.95 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.save(); ctx.translate(-r * 0.34, r * 0.42); ctx.scale(0.42, 0.40); ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*LH, 0.30 * lk * a); ctx.fill_preserve(); ctx.set_source_rgba(*LH, 0.95 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.new_path(); ctx.arc(0, -r * 0.02, r * 0.16, 0, 6.283); ctx.set_source_rgba(*WH, 0.55 * a); ctx.fill()
    sy = -r + (t * 120) % (2 * r)
    hw = math.sqrt(max(0, r * r - sy * sy))
    ctx.move_to(-hw, sy); ctx.line_to(hw, sy); ctx.set_source_rgba(*WH, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


def stack(ctx, x, base, n, nmax, col, a, lab, w=190):
    """columna de placas (esquema de carga)"""
    if a <= 0: return
    ph, gap = 34, 8
    for j in range(nmax):
        y = base - (j + 1) * (ph + gap)
        rrect(ctx, x, y, w, ph, 6)
        if j < n:
            ctx.set_source_rgba(*col, 0.30 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.95 * a)
        else:
            ctx.set_source_rgba(*MU, 0.35 * a)
        ctx.set_line_width(3); ctx.stroke()
    ctx.move_to(x + w / 2, base - nmax * (ph + gap) - 10); ctx.line_to(x + w / 2, base - nmax * (ph + gap) - 40)
    ctx.set_source_rgba(*WH, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
    text(ctx, lab, x + w / 2, base + 46, F_MONO, 26, col, a, align="center", bold=True)


def meter(ctx, x, y, w, v, col, a, lab):
    if a <= 0: return
    rrect(ctx, x, y, w, 26, 13); ctx.set_source_rgba(*col, 0.10 * a); ctx.fill()
    rrect(ctx, x, y, max(26, w * v), 26, 13); ctx.set_source_rgba(*col, 0.45 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(3); ctx.stroke()
    text(ctx, lab, x + w / 2, y - 16, F_MONO, 24, col, a, align="center", bold=True)


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    w = wave(t)
    if i == 0:
        figure(ctx, 300, 680, 0.86, "down", w, k, t, DWC, lh=0.3 + 0.4 * w, heads=0.3 + 0.6 * w)
        figure(ctx, 760, 760, 0.78, "up", w, k, t, UPC, lh=0.4 + 0.6 * (1 - w), heads=0.3 + 0.6 * w)
        text(ctx, "ABAJO", 300, 1050, F_MONO, 36, DWC, k, align="center", bold=True)
        text(ctx, "ARRIBA", 760, 1050, F_MONO, 36, UPC, k, align="center", bold=True)
        pop(ctx, "VS", 530, 780, 84, AM, easeb((u - lt(0) - 1.2) / 0.5))
    elif i == 1:
        n = int(21 * clamp((u - 0.1) / 1.4))
        for j in range(n):
            x = 540 + (j - 10) * 40
            ctx.new_path(); ctx.arc(x, 470, 10, 0, 6.283); ctx.set_source_rgba(*CE, 0.9 * k); ctx.fill()
            ctx.move_to(x, 484); ctx.line_to(x, 506); ctx.set_source_rgba(*CE, 0.9 * k); ctx.set_line_width(5); ctx.stroke()
        k1 = ease((u - lt(1) - 3.4) / 0.5); k2 = ease((u - lt(1) - 5.6) / 0.5)
        figure(ctx, 300, 660, 0.74, "down", w, k1, t, DWC, lh=0.3 + 0.4 * w, heads=0.3 + 0.6 * w)
        figure(ctx, 760, 780, 0.68, "up", w, k2, t, UPC, lh=0.4 + 0.6 * (1 - w), heads=0.3 + 0.6 * w)
        text(ctx, "BRAZO 1 · CODO PEGADO", 300, 1040, F_MONO, 26, DWC, k1, align="center", bold=True)
        text(ctx, "BRAZO 2 · SOBRE LA CABEZA", 760, 1040, F_MONO, 26, UPC, k2, align="center", bold=True)
    elif i == 2:
        km = ease((u - 0.1) / 0.5)
        mri(ctx, 540, 540, 95, t, km)
        text(ctx, "RESONANCIA", 660, 548, F_MONO, 24, CE, km, align="left", bold=True)
        kb = ease((u - lt(2) - 2.2) / 1.0); ks = ease((u - lt(2) - 4.6) / 1.0)
        base = 1010
        bar(ctx, 250, base, 220, 270, 19.9, 19.9, UPC, kb, "+19,9 %", "ARRIBA")
        bar(ctx, 610, base, 220, 270, 13.9, 19.9, DWC, ks, "+13,9 %", "ABAJO")
        pop(ctx, "×1,4", 540, 900, 56, AM, easeb((u - lt(2) - 5.8) / 0.5))
    elif i == 3:
        kl = ease((u - 0.1) / 0.5)
        figure(ctx, 250, 800, 0.68, "up", 0.5 + 0.5 * w, kl, t, UPC, lh=1.0, heads=0.15, cable=False)
        kc = ease((u - lt(3) - 1.0) / 0.5)
        text(ctx, "CRUZA EL HOMBRO", 250, 1040, F_MONO, 26, LH, kc, align="center", bold=True)
        kb = ease((u - lt(3) - 2.6) / 1.0)
        base = 1000
        bar(ctx, 500, base, 180, 380, 28.5, 28.5, UPC, kb, "+28,5 %", "ARRIBA")
        bar(ctx, 740, base, 180, 380, 19.6, 28.5, DWC, kb, "+19,6 %", "ABAJO")
        pop(ctx, "×1,5", 710, 520, 64, AM, easeb((u - lt(3) - 3.8) / 0.5))
    elif i == 4:
        kd = ease((u - 0.1) / 0.6); ku = ease((u - lt(4) - 1.6) / 0.6)
        stack(ctx, 230, 960, 10, 10, DWC, kd, "ABAJO")
        stack(ctx, 660, 960, 6, 10, UPC, ku, "ARRIBA")
        pop(ctx, "−34 A −39 %", 755, 470, 50, NO, easeb((u - lt(4) - 2.4) / 0.5))
        kk = ease((u - lt(4) - 3.0) / 0.5)
        text(ctx, "MENOS PESO", 755, 1050, F_MONO, 26, WH, kk, align="center", bold=True)
    elif i == 5:
        kl = ease((u - 0.1) / 0.5); kr = ease((u - lt(5) - 1.2) / 0.5)
        figure(ctx, 280, 640, 0.80, "down", 0.15, kl, t, DWC, lh=0.25, heads=0.4, cable=False)
        figure(ctx, 770, 780, 0.74, "up", 0.15, kr, t, UPC, lh=1.0, heads=0.4, cable=False)
        km = ease((u - lt(5) - 2.4) / 0.6)
        meter(ctx, 140, 1010, 300, 0.55 * km, DWC, kl, "CABEZA LARGA: MÁS CORTA")
        meter(ctx, 600, 1010, 340, 0.95 * km, LH, kr, "CABEZA LARGA: ESTIRADA")
    elif i == 6:
        kw = easeb((u - 0.1) / 0.5)
        if kw > 0:
            ctx.save(); ctx.translate(540, 590); ctx.scale(kw, kw)
            ctx.move_to(0, -120); ctx.line_to(130, 100); ctx.line_to(-130, 100); ctx.close_path()
            ctx.set_source_rgba(*AM, 0.15); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 1); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "!", 0, 76, F_BIG, 150, AM, 1, align="center")
            ctx.restore()
        items = [("21 PRINCIPIANTES · 1 ESTUDIO", 0.9), ("METAANÁLISIS DE 12 ESTUDIOS:", 2.6),
                 ("MÚSCULO ESTIRADO VS. CORTO", 3.4), ("→ DIFERENCIAS PEQUEÑAS", 4.4)]
        for j, (s_, dt) in enumerate(items):
            kk = ease((u - lt(6) - dt) / 0.4)
            text(ctx, s_, 540, 790 + j * 56, F_MONO, 34, WH if j != 3 else AM, kk, align="center", bold=True)
    elif i == 7:
        c1 = ease((u - lt(7) - 0.6) / 0.5); c2 = ease((u - lt(7) - 2.4) / 0.5)
        figure(ctx, 290, 600, 0.62, "down", w, c1, t, DWC, lh=0.3 + 0.4 * w, heads=0.3 + 0.6 * w)
        figure(ctx, 770, 700, 0.58, "up", w, c2, t, UPC, lh=0.4 + 0.6 * (1 - w), heads=0.3 + 0.6 * w)
        card(ctx, 120, 880, 380, 150, DWC, c1, "MANTÉN LA POLEA", "CODO PEGADO AL CUERPO")
        card(ctx, 580, 880, 380, 150, UPC, c2, "+ SOBRE LA CABEZA", "EXTENSIÓN POR ENCIMA")
    elif i == 8:
        figure(ctx, 520, 720, 0.62, "up", w, k, t, UPC, lh=0.4 + 0.6 * (1 - w), heads=0.3 + 0.6 * w)
        pop(ctx, "SÍGUEME", 540, 1000, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "POLEA ABAJO VS. SOBRE LA CABEZA", W / 2, 214, UPC, k, 30)
        title(ctx, "¿CÓMO CRECE MÁS TU TRÍCEPS?", WH, 380, 86, k)
    elif i == 1:
        pill(ctx, "EL ESTUDIO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "UN BRAZO DE CADA FORMA", WH, 380, 88, k)
        note(ctx, "21 ADULTOS SIN EXPERIENCIA · 70 % 1RM · 5×10 · 2 VECES/SEM · 12 SEMANAS", k, 1092)
        src(ctx, "Maeo et al., Eur J Sport Sci 2023 · doi:10.1080/17461391.2022.2100279", k, 1130)
    elif i == 2:
        pill(ctx, "RESULTADO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "TRÍCEPS COMPLETO", WH, 380, 90, k)
        note(ctx, "ESQUEMA · VOLUMEN MUSCULAR MEDIDO CON RESONANCIA MAGNÉTICA ANTES Y DESPUÉS", k, 1092)
        src(ctx, "Maeo et al., Eur J Sport Sci 2023 · doi:10.1080/17461391.2022.2100279", k, 1130)
    elif i == 3:
        pill(ctx, "CABEZA LARGA", W / 2, 214, LH, k, 30, filled=True)
        title(ctx, "LA QUE MÁS CAMBIÓ", WH, 380, 90, k)
        note(ctx, "ESQUEMA · LA CABEZA LARGA NACE EN LA ESCÁPULA Y CRUZA EL HOMBRO", k, 1092)
        src(ctx, "Maeo et al., Eur J Sport Sci 2023", k, 1130)
    elif i == 4:
        pill(ctx, "Y CON MENOS PESO", W / 2, 214, NO, k, 30, filled=True)
        title(ctx, "ARRIBA SE LEVANTA MENOS", WH, 380, 88, k)
        note(ctx, "ESQUEMA · CARGAS ABSOLUTAS 34–39 % MENORES CON EL BRAZO ARRIBA, Y AUN ASÍ CRECIÓ MÁS", k, 1092)
        src(ctx, "Maeo et al., Eur J Sport Sci 2023", k, 1130)
    elif i == 5:
        pill(ctx, "POR QUÉ", W / 2, 214, LH, k, 30, filled=True)
        title(ctx, "TRABAJA MÁS ESTIRADA", WH, 380, 90, k)
        note(ctx, "ESQUEMA · CON EL BRAZO ARRIBA, LA CABEZA LARGA SE ALARGA (EXPLICACIÓN PROBABLE)", k, 1092)
        src(ctx, "Maeo et al., Eur J Sport Sci 2023", k, 1130)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "NO ES MAGIA", WH, 380, 90, k)
        src(ctx, "Varovic et al., Int J Sports Med 2025 · doi:10.1055/a-2615-4935", k, 1130)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, UPC, k, 30, filled=True)
        title(ctx, "TU RUTINA DE TRÍCEPS", WH, 380, 90, k)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 74 · TRÍCEPS")
