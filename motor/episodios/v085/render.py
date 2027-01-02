"""v085 · Un brazo de cada lado, parte 2: ¿remo o curl para tu bíceps? (serie UN BRAZO / UNA PIERNA DE CADA LADO)
Fuentes verificadas en PubMed (+ PDF del estudio principal):
- Mannarino et al. 2021, J Strength Cond Res 35(10):2677-2681 (doi:10.1519/JSC.0000000000003234): 10 hombres sin
  entrenamiento; un brazo remo unilateral con mancuerna y el otro curl de bíceps; 8 semanas, 2/sem, 4-6 series de
  8-12 al fallo concéntrico. Grosor de flexores del codo (ecografía): curl +11,06 % vs remo +5,16 % (p = 0,009).
  10RM: cada brazo mejoró más en su propio ejercicio.
- Gentil et al. 2015, Asian J Sports Med 6(2):e24057 (doi:10.5812/asjsm.24057): 29 hombres sin entrenamiento,
  solo jalón al pecho vs solo curl, 10 semanas, 2/sem: grosor +6,10 % vs +5,83 %, sin diferencia.
- Gentil et al. 2013, Appl Physiol Nutr Metab 38(3):341-4 (doi:10.1139/apnm-2012-0176): 29 principiantes,
  jalón + press vs jalón + press + curl + extensión: +6,5 % vs +7,04 %, sin diferencia.
- de França et al. 2015, Appl Physiol Nutr Metab 40(8):822-6 (doi:10.1139/apnm-2015-0109): 20 hombres entrenados,
  8 semanas, MJ vs MJ+SJ: sin diferencias en fuerza ni circunferencia del brazo.
- Schoenfeld et al. 2019, Sports 7(7):177 (doi:10.3390/sports7070177): la evidencia longitudinal MJ vs SJ se limita
  a flexores del codo y es "algo contradictoria".
Paleta: azul petróleo + violeta (HUD) + verde (remo/jalón) + naranja (curl) + rosa (bíceps)
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.66, 0.58, 1.0)   # violeta (HUD)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.018, 0.060, 0.090], [0.003, 0.012, 0.022])
from engine_ext import *
CY = ACC
RO = (0.36, 0.95, 0.58)   # verde: remo / jalón
CU = (1.0, 0.60, 0.24)    # naranja: curl
BI = (1.0, 0.42, 0.64)    # rosa: bíceps
DO = (0.40, 0.80, 1.0)    # celeste: dorsal
CE = (0.86, 0.90, 0.98)   # huesos / estructura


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


def rep(t, speed=1.0):
    return 0.5 - 0.5 * math.cos(t * speed * 2.4)


def dumbbell(ctx, P, axis, a, col=AM):
    q0 = add(P, axis, -34); q1 = add(P, axis, 34)
    ctx.move_to(*q0); ctx.line_to(*q1); ctx.set_source_rgba(*CE, 0.9 * a); ctx.set_line_width(8); ctx.stroke()
    for q in (q0, q1):
        ctx.new_path(); ctx.arc(q[0], q[1], 20, 0, 6.283); ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()


def bar(ctx, x, base, w, maxh, v, vmax, col, k, val, lab=None, vs=40):
    hh = maxh * v / vmax * k
    rrect(ctx, x, base - max(hh, 6), w, max(hh, 6), 12); ctx.set_source_rgba(*col, 0.3 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    if k > 0.05 and val: text(ctx, val, x + w / 2, base - max(hh, 6) - 18, F_BIG, vs, WH, k, align="center")
    if lab: text(ctx, lab, x + w / 2, base + 44, F_MONO, 26, col, k, align="center", bold=True)


def hbar(ctx, y, frac, col, k, lab, val):
    x0 = 170; wmax = 740
    ww = wmax * frac * k
    rrect(ctx, x0, y, max(ww, 10), 64, 32); ctx.set_source_rgba(*col, 0.25 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    text(ctx, lab, x0, y - 18, F_MONO, 26, col, k, bold=True)
    if k > 0.6: text(ctx, val, x0 + ww - 24, y + 45, F_MONO, 30, WH, k, align="right", bold=True)


def card(ctx, x, y, w, h, col, k, head, sub):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 56, w - 40)
    text(ctx, head, x + w / 2, y + 72, F_BIG, sz, WH, k, align="center")
    sz2 = fit_size(ctx, sub, F_MONO, 24, w - 30, True)
    text(ctx, sub, x + w / 2, y + 118, F_MONO, sz2, col, k, align="center", bold=True)


def chip(ctx, cx, y, s, col, k):
    if k <= 0: return
    font(ctx, F_MONO, 30, True); tw = ctx.text_extents(s).x_advance
    rrect(ctx, cx - tw / 2 - 26, y, tw + 52, 62, 31); ctx.set_source_rgba(*col, 0.12 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(3); ctx.stroke()
    text(ctx, s, cx, y + 42, F_MONO, 30, WH, k, align="center", bold=True)


def _head(ctx, head, a, fwd=(1, 0)):
    ctx.new_path(); ctx.arc(head[0], head[1], 46, 0, 6.283); ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(3.5); ctx.stroke()
    ctx.new_path(); ctx.arc(head[0] + 24 * fwd[0], head[1] - 4 + 24 * fwd[1], 5, 0, 6.283); ctx.set_source_rgba(*CE, 0.9 * a); ctx.fill()


def _arm(ctx, S, d, fd, a, bk, t, lu=200, lf=180):
    E = add(S, d, lu); Hd = add(E, fd, lf)
    n = rot(d, -math.pi / 2)
    if n[0] < 0: n = (-n[0], -n[1])       # cara anterior = hacia adelante (derecha)
    b0 = add(add(S, d, 10), n, 10); b1 = add(add(E, fd, 30), n, 4)
    muscle(ctx, b0, b1, n, 30 + 14 * bk, BI, bk, a, 0.55, 3.5)
    if bk > 0.6:
        for j in range(3):
            f = (t * 0.9 + j / 3) % 1
            c = add(add(b0, (b1[0] - b0[0], b1[1] - b0[1]), 0.15 + 0.7 * f), n, 22)
            ctx.new_path(); ctx.arc(c[0], c[1], 5, 0, 6.283); ctx.set_source_rgba(*WH, 0.75 * a * math.sin(math.pi * f)); ctx.fill()
    ctx.move_to(*S); ctx.line_to(*E); ctx.set_source_rgba(*CE, 0.92 * a); ctx.set_line_width(15); ctx.stroke()
    ctx.move_to(*E); ctx.line_to(*Hd); ctx.set_line_width(13); ctx.stroke()
    ctx.new_path(); ctx.arc(S[0], S[1], 22, 0, 6.283); ctx.set_source_rgba(*CE, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, a); ctx.set_line_width(4); ctx.stroke()
    ctx.new_path(); ctx.arc(*E, 14, 0, 6.283); ctx.set_source_rgba(*WH, 0.85 * a); ctx.fill()
    dumbbell(ctx, add(Hd, fd, 10), rot(fd, math.pi / 2), a)


def row_fig(ctx, x, y, s, ph, a, col, bk=0.5, lk=0.8, t=0.0):
    """remo unilateral con mancuerna, de perfil (mira a la derecha). Origen = hombro.
    Tronco casi horizontal, rodilla y mano contrarias apoyadas en el banco (ESQUEMA)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    S = (0, 0); hip = (-290, -30); head = (95, -30)
    # banco
    ctx.move_to(-330, 150); ctx.line_to(60, 150); ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(22); ctx.stroke()
    ctx.move_to(-330, 150); ctx.line_to(60, 150); ctx.set_source_rgba(*col, 0.12 * a); ctx.set_line_width(42); ctx.stroke()
    ctx.move_to(-300, 162); ctx.line_to(-300, 330); ctx.move_to(30, 162); ctx.line_to(30, 330)
    ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(6); ctx.stroke()
    # pierna de apoyo (rodilla en el banco) y pierna de pie
    ctx.move_to(*hip); ctx.line_to(-250, 135); ctx.line_to(-420, 135)
    ctx.move_to(*hip); ctx.line_to(-380, 150); ctx.line_to(-400, 330)
    ctx.set_source_rgba(*CE, 0.45 * a); ctx.set_line_width(10); ctx.stroke()
    # brazo de apoyo (al banco)
    ctx.move_to(-10, 0); ctx.line_to(20, 135); ctx.set_source_rgba(*CE, 0.35 * a); ctx.set_line_width(11); ctx.stroke()
    # dorsal (del tronco al brazo)
    ang = 1.15 * ph
    d = rot((0, 1), ang)
    E = add(S, d, 200)
    ctx.new_path(); ctx.move_to(-230, -10); ctx.curve_to(-170, 40, -60, 50, *add(S, d, 60)); ctx.line_to(-10, -30); ctx.close_path()
    ctx.set_source_rgba(*DO, (0.06 + 0.32 * lk) * a); ctx.fill_preserve(); ctx.set_source_rgba(*DO, (0.3 + 0.65 * lk) * a); ctx.set_line_width(3.5); ctx.stroke()
    # tronco
    ctx.move_to(*S); ctx.line_to(*hip); ctx.set_source_rgba(*CE, 0.22 * a); ctx.set_line_width(60); ctx.stroke()
    ctx.move_to(*S); ctx.line_to(*hip); ctx.set_source_rgba(*CE, 0.80 * a); ctx.set_line_width(11); ctx.stroke()
    _arm(ctx, S, d, (0.05, 1), a, bk, t)
    _head(ctx, head, a)
    ctx.restore()


def curl_stand(ctx, x, y, s, ph, a, col, bk=0.9, t=0.0):
    """curl de bíceps de pie con mancuerna, de perfil (mira a la derecha). Origen = hombro."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    S = (0, 0); hip = (-10, 300); head = (0, -100)
    # piso
    ctx.move_to(-170, 650); ctx.line_to(170, 650); ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(14); ctx.stroke()
    ctx.move_to(-170, 650); ctx.line_to(170, 650); ctx.set_source_rgba(*col, 0.12 * a); ctx.set_line_width(34); ctx.stroke()
    ctx.move_to(*S); ctx.line_to(*hip); ctx.set_source_rgba(*CE, 0.22 * a); ctx.set_line_width(60); ctx.stroke()
    ctx.move_to(*S); ctx.line_to(*hip); ctx.set_source_rgba(*CE, 0.80 * a); ctx.set_line_width(11); ctx.stroke()
    ctx.move_to(*hip); ctx.line_to(5, 470); ctx.line_to(-15, 640); ctx.line_to(45, 640)
    ctx.set_source_rgba(*CE, 0.45 * a); ctx.set_line_width(10); ctx.stroke()
    f = math.radians(130) * ph
    _arm(ctx, S, (0.04, 1), (math.sin(f), math.cos(f)), a, bk, t)
    _head(ctx, head, a)
    ctx.restore()


def pull_fig(ctx, x, y, s, ph, a, col, bk=0.5, t=0.0):
    """jalón al pecho sentado, de frente (ESQUEMA). Origen = centro del pecho."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    by = -330 + 250 * ph                  # altura de la barra
    ctx.move_to(0, -560); ctx.line_to(0, by); ctx.set_source_rgba(*MU, 0.6 * a); ctx.set_line_width(4); ctx.stroke()
    ctx.move_to(-230, by); ctx.line_to(230, by); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(14); ctx.stroke()
    ctx.move_to(-230, by); ctx.line_to(230, by); ctx.set_source_rgba(*col, 0.15 * a); ctx.set_line_width(36); ctx.stroke()
    ctx.move_to(-170, 330); ctx.line_to(170, 330); ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(20); ctx.stroke()
    ctx.move_to(0, -40); ctx.line_to(0, 300); ctx.set_source_rgba(*CE, 0.22 * a); ctx.set_line_width(120); ctx.stroke()
    for sg in (-1, 1):
        Sh = (sg * 95, -40); Hn = (sg * 200, by)
        L = math.hypot(Hn[0] - Sh[0], Hn[1] - Sh[1]); l1 = 170
        mx, my = (Sh[0] + Hn[0]) / 2, (Sh[1] + Hn[1]) / 2
        h = math.sqrt(max(0, l1 * l1 - (L / 2) ** 2))
        ux, uy = (Hn[0] - Sh[0]) / L, (Hn[1] - Sh[1]) / L
        E = (mx + sg * uy * -h * -1, my - sg * ux * -h * -1) if False else (mx + sg * h * abs(uy), my + h * abs(ux) * 0.9)
        # dorsal
        ctx.new_path(); ctx.move_to(sg * 30, 230); ctx.curve_to(sg * 150, 150, sg * 150, 20, sg * 95, -30); ctx.line_to(sg * 30, -20); ctx.close_path()
        ctx.set_source_rgba(*DO, 0.30 * a); ctx.fill_preserve(); ctx.set_source_rgba(*DO, 0.9 * a); ctx.set_line_width(3.5); ctx.stroke()
        ctx.move_to(*Sh); ctx.line_to(*E); ctx.set_source_rgba(*BI, (0.35 + 0.6 * bk) * a); ctx.set_line_width(26); ctx.stroke()
        ctx.move_to(*Sh); ctx.line_to(*E); ctx.line_to(*Hn); ctx.set_source_rgba(*CE, 0.9 * a); ctx.set_line_width(12); ctx.stroke()
        ctx.new_path(); ctx.arc(*E, 12, 0, 6.283); ctx.set_source_rgba(*WH, 0.85 * a); ctx.fill()
    ctx.new_path(); ctx.arc(0, -150, 52, 0, 6.283); ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(3.5); ctx.stroke()
    ctx.restore()


def blocks(ctx, x, y, items, k):
    """fila de bloques 'A + B + C'"""
    cx = x
    for j, (s, col) in enumerate(items):
        font(ctx, F_MONO, 30, True); tw = ctx.text_extents(s).x_advance
        rrect(ctx, cx, y, tw + 40, 62, 16); ctx.set_source_rgba(*col, 0.14 * k); ctx.fill_preserve()
        ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(3); ctx.stroke()
        text(ctx, s, cx + (tw + 40) / 2, y + 42, F_MONO, 30, WH, k, align="center", bold=True)
        cx += tw + 40
        if j < len(items) - 1:
            text(ctx, "+", cx + 22, y + 44, F_BIG, 40, MU, k, align="center"); cx += 44


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        k2 = ease((u - 0.12) / 0.35)
        row_fig(ctx, 330, 600, 0.55, rep(t), k, RO, 0.45, 0.9, t)
        curl_stand(ctx, 800, 500, 0.58, rep(t + 0.9), k2, CU, 0.95, t)
        text(ctx, "REMO", 250, 990, F_BIG, 70, RO, k, align="center")
        text(ctx, "CURL", 800, 990, F_BIG, 70, CU, k2, align="center")
        pop(ctx, "VS", 560, 720, 96, AM, easeb((u - 0.3) / 0.45))
        pop(ctx, "¿CUÁL BÍCEPS CRECIÓ MÁS?", 540, 1085, 64, AM, easeb((u - lt(0) - 3.6) / 0.5))
    elif i == 1:
        row_fig(ctx, 330, 560, 0.45, rep(t), k, RO, 0.45, 0.8, t)
        curl_stand(ctx, 790, 500, 0.46, rep(t + 0.9), k, CU, 0.9, t)
        text(ctx, "BRAZO 1", 250, 840, F_MONO, 30, RO, k, align="center", bold=True)
        text(ctx, "BRAZO 2", 790, 840, F_MONO, 30, CU, k, align="center", bold=True)
        ks = [ease((u - lt(1) - x) / 0.5) for x in (0.9, 2.2, 3.4, 4.3)]
        chip(ctx, 270, 900, "10 HOMBRES", CY, ks[0]); chip(ctx, 540, 900, "8 SEMANAS", CY, ks[1])
        chip(ctx, 810, 900, "2 × SEMANA", CY, ks[2])
        text(ctx, "4–6 SERIES DE 8–12 · HASTA EL FALLO", 540, 1020, F_MONO, 28, AM, ks[3], align="center", bold=True)
    elif i == 2:
        kv1 = ease((u - lt(2) - 2.6) / 1.1); kv2 = ease((u - lt(2) - 4.8) / 1.1)
        bar(ctx, 250, 900, 220, 380, 11.06 * kv1, 12, CU, k, f"+{11.06 * kv1:.0f} %" if kv1 > 0.1 else "", "CURL", 76)
        bar(ctx, 610, 900, 220, 380, 5.16 * kv2, 12, RO, k, f"+{5.16 * kv2:.0f} %" if kv2 > 0.1 else "", "REMO", 76)
        pop(ctx, "CASI EL DOBLE", 540, 1045, 70, AM, easeb((u - lt(2) - 5.4) / 0.5))
    elif i == 3:
        c1 = ease((u - lt(3) - 0.6) / 0.5); c2 = ease((u - lt(3) - 1.4) / 0.5)
        card(ctx, 140, 520, 800, 150, RO, c1, "BRAZO DEL REMO", "MÁS FUERTE EN EL REMO")
        card(ctx, 140, 710, 800, 150, CU, c2, "BRAZO DEL CURL", "MÁS FUERTE EN EL CURL")
        pop(ctx, "ESPECIFICIDAD", 540, 1000, 70, AM, easeb((u - lt(3) - 3.0) / 0.5))
    elif i == 4:
        pull_fig(ctx, 300, 760, 0.50, rep(t), k, RO, 0.5, t)
        kv1 = ease((u - lt(4) - 3.6) / 1.1); kv2 = ease((u - lt(4) - 3.9) / 1.1)
        bar(ctx, 560, 900, 160, 330, 6.10 * kv1, 7, RO, k, f"+{6.10 * kv1:.1f} %".replace('.', ',') if kv1 > 0.1 else "", "JALÓN", 52)
        bar(ctx, 770, 900, 160, 330, 5.83 * kv2, 7, CU, k, f"+{5.83 * kv2:.1f} %".replace('.', ',') if kv2 > 0.1 else "", "CURL", 52)
        pop(ctx, "CASI EMPATE", 540, 1045, 70, AM, easeb((u - lt(4) - 4.6) / 0.5))
    elif i == 5:
        k1 = ease((u - lt(5) - 0.8) / 0.5); k2 = ease((u - lt(5) - 1.8) / 0.5)
        text(ctx, "PRINCIPIANTES · 10 SEMANAS", 540, 500, F_MONO, 28, CY, k1, align="center", bold=True)
        blocks(ctx, 150, 530, [("JALÓN", RO), ("PRESS", RO)], k1)
        text(ctx, "+6,5 %", 860, 575, F_BIG, 50, WH, k1, align="center")
        blocks(ctx, 150, 640, [("JALÓN", RO), ("PRESS", RO), ("CURL", CU)], k2)
        text(ctx, "+7,0 %", 860, 685, F_BIG, 50, WH, k2, align="center")
        text(ctx, "(+ EXTENSIÓN DE TRÍCEPS)", 360, 745, F_MONO, 22, MU, k2, align="center", bold=True)
        k3 = ease((u - lt(5) - 4.0) / 0.5)
        card(ctx, 140, 800, 800, 150, AM, k3, "ENTRENADOS · 8 SEMANAS", "TAMPOCO HUBO DIFERENCIAS")
    elif i == 6:
        c1 = ease((u - lt(6) - 0.5) / 0.5); c2 = ease((u - lt(6) - 1.3) / 0.5); c3 = ease((u - lt(6) - 2.4) / 0.5)
        card(ctx, 140, 470, 800, 150, CY, c1, "10 · 29 · 20 PERSONAS", "ESTUDIOS PEQUEÑOS")
        card(ctx, 140, 650, 800, 150, CY, c2, "8 A 10 SEMANAS", "ESTUDIOS CORTOS")
        card(ctx, 140, 830, 800, 150, AM, c3, "RESULTADOS MIXTOS", "LA EVIDENCIA ES «ALGO CONTRADICTORIA»")
    elif i == 7:
        row_fig(ctx, 330, 540, 0.45, rep(t), k, RO, 0.5, 0.9, t)
        curl_stand(ctx, 800, 470, 0.45, rep(t + 0.9), ease((u - lt(7) - 3.2) / 0.5), CU, 0.95, t)
        k1 = ease((u - lt(7) - 0.8) / 0.5); k2 = ease((u - lt(7) - 3.2) / 0.5)
        card(ctx, 100, 840, 420, 150, RO, k1, "REMO / JALÓN", "LA BASE")
        card(ctx, 560, 840, 420, 150, CU, k2, "+ CURL", "EXTRA SI ES PRIORIDAD")
    elif i == 8:
        row_fig(ctx, 330, 560, 0.5, rep(t), k, RO, 0.5, 0.8, t)
        curl_stand(ctx, 800, 480, 0.5, rep(t + 0.9), k, CU, 0.9, t)
        pop(ctx, "SÍGUEME", 540, 1060, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    S1 = "Mannarino et al., J Strength Cond Res 2021 · doi:10.1519/JSC.0000000000003234"
    if i == 0:
        pill(ctx, "UN BRAZO DE CADA LADO · PARTE 2", W / 2, 214, CU, k, 30)
        title(ctx, "REMO O CURL", WH, 380, 110, k)
    elif i == 1:
        pill(ctx, "ENSAYO · MISMA PERSONA, DOS BRAZOS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "CADA BRAZO, SU EJERCICIO", WH, 380, 84, k)
        note(ctx, "FIGURAS: ESQUEMA", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 2:
        pill(ctx, "GROSOR DE FLEXORES DEL CODO · ECOGRAFÍA", W / 2, 214, BI, k, 30, filled=True)
        title(ctx, "8 SEMANAS DESPUÉS", WH, 380, 92, k)
        note(ctx, "+11,06 % VS. +5,16 % (P = 0,009)", k, 1112)
        src(ctx, S1, k, 1150)
    elif i == 3:
        pill(ctx, "FUERZA · 10 REPETICIONES MÁXIMAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "CADA UNO EN LO SUYO", WH, 380, 90, k)
        src(ctx, S1, k, 1130)
    elif i == 4:
        pill(ctx, "OTRO ESTUDIO · 29 HOMBRES · 10 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "JALÓN VS. CURL", WH, 380, 96, k)
        note(ctx, "GRUPOS DISTINTOS · SIN DIFERENCIA ENTRE GRUPOS", k, 1112)
        src(ctx, "Gentil et al., Asian J Sports Med 2015 · doi:10.5812/asjsm.24057", k, 1150)
    elif i == 5:
        pill(ctx, "¿Y SI SUMAS CURL?", W / 2, 214, CU, k, 30, filled=True)
        title(ctx, "NO SUMÓ MÚSCULO", WH, 380, 96, k)
        src(ctx, "Gentil 2013 · doi:10.1139/apnm-2012-0176 · de França 2015 · doi:10.1139/apnm-2015-0109", k, 1100)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "NO HAY VEREDICTO FINAL", WH, 380, 86, k)
        src(ctx, "Schoenfeld et al., Sports 2019 · doi:10.3390/sports7070177", k, 1130)
    elif i == 7:
        pill(ctx, "EN TU RUTINA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "BASE + EXTRA", WH, 380, 100, k)
        src(ctx, "doi:10.1519/JSC.0000000000003234 · doi:10.5812/asjsm.24057", k, 1100)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 85 · REMO VS. CURL")
