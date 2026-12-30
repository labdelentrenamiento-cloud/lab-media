"""v082 · Si solo pudieras hacer uno: ¿sentadilla o extensión de cuádriceps? (serie SI SOLO PUDIERAS UNO · CUÁDRICEPS)
Fuentes verificadas en PubMed:
- Kassiano et al. 2026, J Strength Cond Res 40(4):367-376 (doi:10.1519/JSC.0000000000005338): 63 mujeres jóvenes sin
  entrenamiento; sentadilla en máquina Smith (n = 30) vs. extensión de rodilla (n = 33); 3 × 8–12 RM, 2 días/sem, 8 semanas;
  grosor por ecografía. Recto femoral con extensión vs. sentadilla: proximal +11,4 % vs +2,0 %; medio +12,3 % vs +5,7 %;
  distal +17,5 % vs +7,9 %. Vasto lateral distal: sentadilla +18,2 % vs +11,2 %. 3RM sentadilla +46,7 % vs +21,3 %;
  3RM extensión sin diferencia (+19,8 % vs +23,4 %).
- Monte et al. 2026, Eur J Appl Physiol 126(11):6065-6077 (doi:10.1007/s00421-026-06391-7): 24 participantes sin
  entrenamiento, 10 semanas, sentadilla vs. extensión con volumen igualado; grosor (vasto lateral, recto femoral, vasto
  medial) aumentó más con sentadilla (≈15 % vs ≈4 %, P = 0,031); torque máximo +14 % vs +10 %.
- Zabaleta-Korta et al. 2021, J Sports Sci 39(20):2298-2304 (doi:10.1080/02640414.2021.1929736): sentadilla Smith vs.
  extensión, volumen e intensidad iguales; el recto femoral creció en sus 3 zonas solo con la extensión; el vasto
  lateral creció (zona central) solo con la sentadilla.
Paleta: noche violeta + naranja (HUD) + celeste (sentadilla) + rosa (extensión) + ámbar (recto femoral) + violeta (vastos)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.58, 0.32)   # naranja (HUD)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.050, 0.038, 0.110], [0.010, 0.007, 0.028])
from engine_ext import *
CY = ACC
SQ = (0.36, 0.86, 1.0)    # celeste: sentadilla
LE = (1.0, 0.44, 0.72)    # rosa: extensión
RF = (1.0, 0.78, 0.28)    # ámbar: recto femoral
VL = (0.68, 0.56, 1.0)    # violeta: vasto lateral
VX = (0.50, 0.62, 0.95)   # otros vastos
CE = (0.88, 0.90, 1.0)    # huesos / estructura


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
    if sub: text(ctx, sub, 0, 56, F_MONO, 30, subcol, 1, align="center", bold=True)
    ctx.restore()


# ------------------------------------------------------------------ geometría
def rot(v, a):
    c, s_ = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c)


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
    return (dx / l, dy / l)


def add(p, v, s=1.0): return (p[0] + v[0] * s, p[1] + v[1] * s)


def belly(ctx, p0, p1, n, bulge, peak=0.5):
    out, inn = [], []
    for j in range(25):
        f = j / 24
        w = math.sin(math.pi / 2 * f / peak) if f <= peak else math.cos(math.pi / 2 * (f - peak) / (1 - peak))
        w = bulge * max(0.0, w) ** 0.8
        x = p0[0] + (p1[0] - p0[0]) * f; y = p0[1] + (p1[1] - p0[1]) * f
        out.append((x + n[0] * w, y + n[1] * w)); inn.append((x - n[0] * w * 0.15, y - n[1] * w * 0.15))
    ctx.move_to(*out[0])
    for p in out[1:]: ctx.line_to(*p)
    for p in reversed(inn): ctx.line_to(*p)
    ctx.close_path()


def muscle(ctx, p0, p1, n, bulge, col, lvl, a, peak=0.5, lw=3.5):
    belly(ctx, p0, p1, n, bulge, peak)
    ctx.set_source_rgba(*col, (0.06 + 0.34 * lvl) * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, (0.30 + 0.65 * lvl) * a); ctx.set_line_width(lw); ctx.stroke()


def wave(t, speed=1.0):
    return 0.5 - 0.5 * math.cos(t * 2.4 * speed)


def sparks(ctx, p0, p1, n, off, t, a):
    for j in range(3):
        f = (t * 0.9 + j / 3) % 1
        c = add(add(p0, (p1[0] - p0[0], p1[1] - p0[1]), 0.15 + 0.7 * f), n, off)
        ctx.new_path(); ctx.arc(c[0], c[1], 5, 0, 6.283); ctx.set_source_rgba(*WH, 0.75 * a * math.sin(math.pi * f)); ctx.fill()


def body(ctx, S, H, K, A, toe, head, a, rf=0.5, vl=0.5, t=0.0):
    """tronco/muslo/pierna de perfil (mira a la derecha) con vasto lateral y recto femoral (esquema)"""
    ut = unit(H, S); uk = unit(H, K)
    front_t = rot(ut, math.pi / 2)          # frente del tronco
    ant = rot(uk, -math.pi / 2)             # cara anterior del muslo
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*S); ctx.line_to(*H); ctx.set_source_rgba(*CE, 0.26 * a); ctx.set_line_width(54); ctx.stroke()
    ctx.move_to(*S); ctx.line_to(*H); ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(11); ctx.stroke()
    # vasto lateral (nace en el fémur, bajo la cadera)
    v0 = add(add(H, uk, 34), ant, 4); v1 = add(add(K, uk, -12), ant, 6)
    muscle(ctx, v0, v1, ant, 40, VL, vl, a, 0.62)
    # recto femoral (nace en la pelvis, por encima de la cadera)
    r0 = add(add(H, ut, 46), front_t, 16); r1 = add(add(K, uk, -4), ant, 16)
    muscle(ctx, r0, r1, unit((0, 0), (ant[0] + front_t[0] * 0.3, ant[1] + front_t[1] * 0.3)), 26, RF, rf, a, 0.42, 3.5)
    if rf > 0.65: sparks(ctx, r0, r1, ant, 22, t, a)
    if vl > 0.65: sparks(ctx, v0, v1, ant, 30, t + 0.4, a)
    # huesos
    ctx.move_to(*H); ctx.line_to(*K); ctx.set_source_rgba(*CE, 0.92 * a); ctx.set_line_width(14); ctx.stroke()
    ctx.move_to(*K); ctx.line_to(*A); ctx.set_line_width(12); ctx.stroke()
    ctx.move_to(*A); ctx.line_to(*toe); ctx.set_line_width(10); ctx.stroke()
    for P, r in ((H, 17), (K, 13)):
        ctx.new_path(); ctx.arc(P[0], P[1], r, 0, 6.283); ctx.set_source_rgba(*WH, 0.85 * a); ctx.fill()
    ctx.new_path(); ctx.arc(head[0], head[1], 42, 0, 6.283); ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(3.5); ctx.stroke()
    return H, K


def bar_end(ctx, P, a, col=AM, r=44):
    ctx.new_path(); ctx.arc(P[0], P[1], r, 0, 6.283); ctx.set_source_rgba(*col, 0.12 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.arc(P[0], P[1], 9, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.fill()


def squat_fig(ctx, x, y, s, depth, a, t=0.0, rf=0.4, vl=0.8, col=SQ):
    """sentadilla con barra en máquina Smith, de perfil. (x,y) = tobillo en el suelo"""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    A = (0, 0); toe = (70, 6)
    a_s = math.radians(38 * depth); a_t = math.radians(92 * depth); a_tr = math.radians(12 + 33 * depth)
    K = add(A, (math.sin(a_s), -math.cos(a_s)), 175)
    H = add(K, (-math.sin(a_t), -math.cos(a_t)), 185)
    S = add(H, (math.sin(a_tr), -math.cos(a_tr)), 205)
    head = add(S, (math.sin(a_tr), -math.cos(a_tr)), 62)
    bp = add(S, (-math.cos(a_tr), -math.sin(a_tr)), 30)
    # guía de la máquina Smith
    for gx in (bp[0] - 120, bp[0] + 120):
        ctx.move_to(gx, -620); ctx.line_to(gx, 8); ctx.set_source_rgba(*col, 0.55 * a); ctx.set_line_width(6); ctx.stroke()
    ctx.move_to(bp[0] - 150, bp[1]); ctx.line_to(bp[0] + 150, bp[1]); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(9); ctx.stroke()
    ctx.move_to(-160, 8); ctx.line_to(190, 8); ctx.set_source_rgba(*MU, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
    body(ctx, S, H, K, A, toe, head, a, rf, vl, t)
    bar_end(ctx, bp, a)
    ctx.restore()


def legext_fig(ctx, x, y, s, ph, a, t=0.0, rf=0.9, vl=0.6, col=LE):
    """extensión de rodilla sentado, de perfil. (x,y) = cadera. ph 0 = rodilla doblada, 1 = estirada"""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    H = (0, 0); ut = (-0.17, -0.985)
    S = add(H, ut, 205); head = add(S, ut, 62)
    K = (185, 0)
    th = math.radians(8 + 80 * ph)
    sh = (math.sin(th), math.cos(th)); ft = (math.cos(th), -math.sin(th))
    A = add(K, sh, 175); toe = add(A, ft, 62)
    # asiento, respaldo y patas
    ctx.move_to(-40, 40); ctx.line_to(200, 40); ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(22); ctx.stroke()
    b0 = add(add(H, ut, 10), (-1, 0), 52); b1 = add(add(H, ut, 220), (-1, 0), 52)
    ctx.move_to(*b0); ctx.line_to(*b1); ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(22); ctx.stroke()
    ctx.move_to(*b0); ctx.line_to(*b1); ctx.set_source_rgba(*col, 0.12 * a); ctx.set_line_width(42); ctx.stroke()
    ctx.move_to(10, 52); ctx.line_to(-10, 260); ctx.move_to(170, 52); ctx.line_to(190, 260)
    ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(6); ctx.stroke()
    ctx.move_to(-60, 262); ctx.line_to(330, 262); ctx.set_source_rgba(*MU, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
    # palanca de la máquina (eje en la rodilla) y rodillo en el tobillo
    pad = add(add(A, sh, -24), ft, 34)
    ctx.move_to(*K); ctx.line_to(*pad); ctx.set_source_rgba(*col, 0.6 * a); ctx.set_line_width(7); ctx.stroke()
    body(ctx, S, H, K, A, toe, head, a, rf, vl, t)
    ctx.new_path(); ctx.arc(pad[0], pad[1], 24, 0, 6.283); ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.arc(K[0], K[1], 24, 0, 6.283); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def xsec(ctx, cx, cy, r, t, a, rk=0.3, vk=0.3, ok=0.15):
    """corte transversal del muslo (ESQUEMA): recto femoral adelante, vasto lateral afuera, medial adentro, intermedio profundo"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.7 * a); ctx.set_line_width(4); ctx.stroke()

    def blob(x, y, sx, sy, col, k, rotn=0.0):
        ctx.save(); ctx.translate(x, y); ctx.rotate(rotn); ctx.scale(sx, sy); ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.restore()
        ctx.set_source_rgba(*col, (0.07 + 0.33 * k) * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, (0.35 + 0.6 * k) * a); ctx.set_line_width(3); ctx.stroke()
    blob(0, r * 0.62, 0.70, 0.30, MU, 0.05)                   # isquiotibiales (atrás, tenue)
    blob(0, -r * 0.18, 0.42, 0.26, VX, ok)                    # vasto intermedio (profundo)
    blob(-r * 0.50, -r * 0.18, 0.32, 0.40, VX, ok, -0.4)      # vasto medial
    blob(r * 0.52, -r * 0.08, 0.38, 0.52, VL, vk, 0.35)       # vasto lateral
    blob(0, -r * 0.60, 0.30, 0.26, RF, rk)                    # recto femoral (adelante)
    ctx.new_path(); ctx.arc(0, r * 0.12, r * 0.14, 0, 6.283); ctx.set_source_rgba(*WH, 0.6 * a); ctx.fill()
    sy = -r + (t * 120) % (2 * r)
    hw = math.sqrt(max(0, r * r - sy * sy))
    ctx.move_to(-hw, sy); ctx.line_to(hw, sy); ctx.set_source_rgba(*WH, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


def hbar(ctx, y, frac, col, k, lab, val):
    x0 = 170; wmax = 740
    ww = wmax * frac * k
    rrect(ctx, x0, y, max(ww, 10), 64, 32); ctx.set_source_rgba(*col, 0.25 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    text(ctx, lab, x0, y - 18, F_MONO, 26, col, k, bold=True)
    if k > 0.6: text(ctx, val, x0 + ww - 24, y + 45, F_MONO, 30, WH, k, align="right", bold=True)


def bar(ctx, x, base, w, maxh, v, vmax, col, k, val, lab=None, vs=40):
    hh = maxh * v / vmax * k
    rrect(ctx, x, base - max(hh, 6), w, max(hh, 6), 10); ctx.set_source_rgba(*col, 0.3 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    if k > 0.05 and val: text(ctx, val, x + w / 2, base - max(hh, 6) - 16, F_BIG, vs, WH, k, align="center")
    if lab: text(ctx, lab, x + w / 2, base + 44, F_MONO, 26, col, k, align="center", bold=True)


def card(ctx, x, y, w, h, col, k, head, sub):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 56, w - 40)
    text(ctx, head, x + w / 2, y + 72, F_BIG, sz, WH, k, align="center")
    sz2 = fit_size(ctx, sub, F_MONO, 24, w - 30, True)
    text(ctx, sub, x + w / 2, y + 118, F_MONO, sz2, col, k, align="center", bold=True)


def chip(ctx, cx, y, s, col, k, size=30):
    if k <= 0: return
    font(ctx, F_MONO, size, True); tw = ctx.text_extents(s).x_advance
    rrect(ctx, cx - tw / 2 - 26, y, tw + 52, 62, 31); ctx.set_source_rgba(*col, 0.12 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(3); ctx.stroke()
    text(ctx, s, cx, y + 42, F_MONO, size, WH, k, align="center", bold=True)


def tag(ctx, x, y, tx, ty, s, col, k):
    """etiqueta con línea guía desde (x,y) hasta el texto en (tx,ty)"""
    if k <= 0: return
    ctx.move_to(x, y); ctx.line_to(tx, ty); ctx.set_source_rgba(*col, 0.8 * k); ctx.set_line_width(2.5); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y, 7, 0, 6.283); ctx.set_source_rgba(*col, k); ctx.fill()
    al = "left" if tx >= x else "right"
    text(ctx, s, tx + (10 if al == "left" else -10), ty + 9, F_MONO, 26, col, k, align=al, bold=True)


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    w = wave(t)
    if i == 0:
        squat_fig(ctx, 260, 960, 0.70, w, k, t, rf=0.3, vl=0.4 + 0.5 * w)
        legext_fig(ctx, 660, 700, 0.70, 1 - w, k, t, rf=0.4 + 0.55 * (1 - w), vl=0.5)
        text(ctx, "SENTADILLA", 270, 1050, F_BIG, 62, SQ, k, align="center")
        text(ctx, "EXTENSIÓN", 810, 1050, F_BIG, 62, LE, k, align="center")
        pop(ctx, "VS", 540, 1040, 84, AM, easeb((u - 0.25) / 0.45))
    elif i == 1:
        # pierna de pie, de perfil, con el recto femoral resaltado
        ctx.save(); ctx.translate(300, 1010); ctx.scale(0.86, 0.86)
        A = (0, 0); K = (6, -175); H = (0, -360); S = (-8, -565); head = (-10, -627); toe = (70, 6)
        body(ctx, S, H, K, A, toe, head, k, rf=0.95, vl=0.25, t=t)
        ctx.restore()
        kc = ease((u - lt(1) - 3.6) / 0.5); kk = ease((u - lt(1) - 4.6) / 0.5)
        Hs = (300, 1010 - 360 * 0.86); Ks = (305, 1010 - 175 * 0.86)
        tag(ctx, Hs[0] + 20, Hs[1] - 10, 400, Hs[1] + 60, "CRUZA LA CADERA", RF, kc)
        tag(ctx, Ks[0] + 30, Ks[1], 400, Ks[1] + 60, "Y LA RODILLA", RF, kk)
        xsec(ctx, 820, 560, 120, t, k, 0.95, 0.2, 0.2)
        text(ctx, "4 MÚSCULOS", 820, 420, F_MONO, 28, WH, k, align="center", bold=True)
        text(ctx, "RECTO FEMORAL", 820, 730, F_MONO, 24, RF, k, align="center", bold=True)
        text(ctx, "+ 3 VASTOS", 820, 766, F_MONO, 24, VX, k, align="center", bold=True)
    elif i == 2:
        squat_fig(ctx, 270, 800, 0.50, w, k, t, rf=0.3, vl=0.6)
        legext_fig(ctx, 640, 610, 0.50, 1 - w, k, t, rf=0.7, vl=0.5)
        text(ctx, "GRUPO 1", 280, 870, F_MONO, 30, SQ, k, align="center", bold=True)
        text(ctx, "GRUPO 2", 760, 870, F_MONO, 30, LE, k, align="center", bold=True)
        ks = [ease((u - lt(2) - x) / 0.5) for x in (0.9, 2.4, 3.6, 5.2)]
        chip(ctx, 280, 920, "63 MUJERES", CY, ks[0]); chip(ctx, 560, 920, "8 SEMANAS", CY, ks[1])
        chip(ctx, 830, 920, "3 × 8–12", AM, ks[2])
        text(ctx, "SIN EXPERIENCIA · 2 DÍAS POR SEMANA", 540, 1036, F_MONO, 28, AM, ks[3], align="center", bold=True)
    elif i == 3:
        xsec(ctx, 230, 600, 110, t, k, 1.0, 0.15, 0.15)
        text(ctx, "RECTO FEMORAL", 230, 760, F_MONO, 24, RF, k, align="center", bold=True)
        # barras agrupadas por zona: extensión vs sentadilla
        data = [("ARRIBA", 11.4, 2.0), ("MEDIO", 12.3, 5.7), ("ABAJO", 17.5, 7.9)]
        base = 900; x0 = 410
        for j, (lab, le, sq) in enumerate(data):
            k1 = ease((u - lt(3) - 1.4 - 0.25 * j) / 0.9); k2 = ease((u - lt(3) - 5.0 - 0.25 * j) / 0.9)
            xx = x0 + j * 200
            bar(ctx, xx, base, 78, 380, le, 18, LE, k1, f"+{le:.1f}".replace(".", ",") if k1 > 0.6 else "", None, 30)
            bar(ctx, xx + 88, base, 78, 380, sq, 18, SQ, k2, f"+{sq:.1f}".replace(".", ",") if k2 > 0.6 else "", None, 30)
            text(ctx, lab, xx + 83, base + 42, F_MONO, 24, WH, k, align="center", bold=True)
        ctx.new_path(); ctx.arc(430, 1010, 10, 0, 6.283); ctx.set_source_rgba(*LE, k); ctx.fill()
        text(ctx, "EXTENSIÓN", 450, 1019, F_MONO, 26, LE, k, bold=True)
        ctx.new_path(); ctx.arc(700, 1010, 10, 0, 6.283); ctx.set_source_rgba(*SQ, k); ctx.fill()
        text(ctx, "SENTADILLA", 720, 1019, F_MONO, 26, SQ, k, bold=True)
    elif i == 4:
        xsec(ctx, 540, 600, 150, t, k, 0.15, 1.0, 0.15)
        text(ctx, "VASTO LATERAL", 735, 470, F_MONO, 28, VL, k, bold=True)
        kv1 = ease((u - lt(4) - 3.4) / 1.0); kv2 = ease((u - lt(4) - 4.6) / 1.0)
        hbar(ctx, 850, 18.2 / 20, SQ, kv1, "SENTADILLA", "+18 %")
        hbar(ctx, 985, 11.2 / 20, LE, kv2, "EXTENSIÓN", "+11 %")
    elif i == 5:
        kv1 = ease((u - lt(5) - 4.4) / 1.1); kv2 = ease((u - lt(5) - 4.9) / 1.1)
        chip(ctx, 300, 470, "24 ADULTOS", CY, k); chip(ctx, 560, 470, "10 SEMANAS", CY, k)
        chip(ctx, 820, 470, "= VOLUMEN", AM, ease((u - lt(5) - 2.6) / 0.5))
        bar(ctx, 250, 960, 220, 340, 15 * kv1, 16, SQ, k, f"+{15 * kv1:.0f} %" if kv1 > 0.1 else "", "SENTADILLA", 76)
        bar(ctx, 610, 960, 220, 340, 4 * kv2, 16, LE, k, f"+{4 * kv2:.0f} %" if kv2 > 0.1 else "", "EXTENSIÓN", 76)
    elif i == 6:
        c1 = ease((u - lt(6) - 0.6) / 0.5); c2 = ease((u - lt(6) - 3.6) / 0.5)
        card(ctx, 140, 480, 800, 150, SQ, c1, "SOLO UNO: SENTADILLA", "MÁS CUÁDRICEPS EN CONJUNTO · MÁS FUERZA EN SENTADILLA")
        card(ctx, 140, 660, 800, 150, LE, c2, "+ EXTENSIÓN", "MÁS RECTO FEMORAL (EL QUE CRUZA LA CADERA)")
        legext_fig(ctx, 480, 945, 0.34, 1 - w, c2, t, rf=0.9, vl=0.4)
    elif i == 7:
        squat_fig(ctx, 270, 960, 0.66, w, k, t, rf=0.4, vl=0.8)
        legext_fig(ctx, 640, 710, 0.66, 1 - w, k, t, rf=0.9, vl=0.5)
        pop(ctx, "SÍGUEME", 540, 1080, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    S1 = "Kassiano et al., J Strength Cond Res 2026 · doi:10.1519/JSC.0000000000005338"
    if i == 0:
        pill(ctx, "SI SOLO PUDIERAS HACER UNO", W / 2, 214, CY, k, 30)
        title(ctx, "¿SENTADILLA O EXTENSIÓN?", WH, 380, 86, k)
    elif i == 1:
        pill(ctx, "ANATOMÍA DEL CUÁDRICEPS", W / 2, 214, RF, k, 30, filled=True)
        title(ctx, "EL RECTO FEMORAL", RF, 380, 90, k)
        note(ctx, "ESQUEMA: PIERNA DE PERFIL Y CORTE DEL MUSLO", k, 1092)
    elif i == 2:
        pill(ctx, "ENSAYO ALEATORIZADO · BRASIL", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "SMITH VS. EXTENSIÓN", WH, 380, 90, k)
        src(ctx, S1, k, 1130)
    elif i == 3:
        pill(ctx, "GROSOR POR ECOGRAFÍA · 8 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "RECTO FEMORAL (%)", RF, 380, 88, k)
        note(ctx, "3 ZONAS DEL MÚSCULO · CORTE EN ESQUEMA", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 4:
        pill(ctx, "LA PARTE DE AFUERA DEL MUSLO", W / 2, 214, VL, k, 30, filled=True)
        title(ctx, "VASTO LATERAL", VL, 380, 92, k)
        note(ctx, "ZONA CERCA DE LA RODILLA · CORTE EN ESQUEMA", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 5:
        pill(ctx, "OTRO ESTUDIO · 2026", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "EL CUÁDRICEPS EN CONJUNTO", WH, 380, 84, k)
        note(ctx, "PROMEDIO: VASTO LATERAL, RECTO FEMORAL Y VASTO MEDIAL · SIN EXPERIENCIA PREVIA", k, 1092)
        src(ctx, "Monte et al., Eur J Appl Physiol 2026 · doi:10.1007/s00421-026-06391-7", k, 1130)
    elif i == 6:
        pill(ctx, "EN TU RUTINA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "SI SOLO ELIGES UNO", WH, 380, 90, k)
        note(ctx, "ZABALETA-KORTA 2021: EL RECTO FEMORAL CRECIÓ SOLO CON LA EXTENSIÓN", k, 1092)
        src(ctx, "doi:10.1080/02640414.2021.1929736 · doi:10.1519/JSC.0000000000005338", k, 1130)
    elif i == 7:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 82 · SENTADILLA VS. EXTENSIÓN")
