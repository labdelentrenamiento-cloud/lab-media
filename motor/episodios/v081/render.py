"""v081 · Un brazo de cada lado: ¿curl inclinado o predicador? (serie UN BRAZO / UNA PIERNA DE CADA LADO)
Fuentes verificadas en PubMed:
- Kobayashi, Maeo et al. 2026, J Sports Sci 44(23):3288-3301 (doi:10.1080/02640414.2026.2741751): 21 adultos sin
  entrenamiento; un brazo curl inclinado con mancuerna (hombro extendido) y el otro curl predicador (hombro flexionado);
  70 % 1RM, 5×10, 2/sem, 12 semanas. Volumen por resonancia: bíceps +22,1 % vs +18,9 % (inclinado mayor);
  braquial +17,1 % vs +21,1 % y braquiorradial +13,5 % vs +17,6 % (predicador mayor); flexores del codo totales
  +17,6 % vs +19,2 % (sin diferencia, P = 0,134).
- Kassiano et al. 2025, Int J Sports Med 46(5):334-343 (doi:10.1055/a-2517-0509): 63 mujeres jóvenes, 8 semanas,
  grupos distintos; grosor de flexores del codo: proximal mayor con inclinado, distal mayor con predicador.
- Attarieh et al. 2025, Eur J Sport Sci 25(4):e12279 (doi:10.1002/ejsc.12279): curl predicador vs bayesiano en polea
  con perfil de resistencia igualado, 15 hombres, 10 semanas: sin diferencias de hipertrofia ni fuerza.
Paleta: azul noche + lima (HUD) + coral (inclinado) + turquesa (predicador) + ámbar (bíceps) + violeta (braquial)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.72, 1.0, 0.36)   # lima (HUD)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.030, 0.048, 0.105], [0.005, 0.009, 0.024])
from engine_ext import *
CY = ACC
IN = (1.0, 0.47, 0.38)    # coral: inclinado
PR = (0.28, 0.92, 0.86)   # turquesa: predicador
BI = (1.0, 0.76, 0.28)    # ámbar: bíceps
BR = (0.70, 0.56, 1.0)    # violeta: braquial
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


def curl_fig(ctx, x, y, s, mode, ph, a, col, bk=0.6, rk=0.4, t=0.0):
    """persona de perfil (mira a la derecha) haciendo curl con mancuerna. Origen = hombro.
    mode 'inc' = banco inclinado, brazo colgando detrás del tronco (hombro extendido);
    mode 'pre' = predicador, brazo adelante apoyado en el atril (hombro flexionado).
    ph 0 = codo estirado, 1 = codo flexionado. bk / rk = brillo de bíceps / braquial."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    S = (0, 0)
    if mode == "inc":
        tv = (0.50, 0.866); hip = add(S, tv, 270); head = add(S, tv, -100)
        d = (0.0, 1.0); fmax = math.radians(135)
        # banco inclinado (detrás de la espalda) + asiento
        bn = rot(tv, math.pi / 2)            # hacia atrás (izquierda)
        b0 = add(add(S, tv, -60), bn, 52); b1 = add(add(hip, tv, 20), bn, 52)
        ctx.move_to(*b0); ctx.line_to(*b1); ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(22); ctx.stroke()
        ctx.move_to(*b0); ctx.line_to(*b1); ctx.set_source_rgba(*col, 0.12 * a); ctx.set_line_width(40); ctx.stroke()
        ctx.move_to(hip[0] - 20, hip[1] + 46); ctx.line_to(hip[0] + 190, hip[1] + 46)
        ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(20); ctx.stroke()
        ctx.move_to(b1[0], b1[1] + 10); ctx.line_to(b1[0] - 20, hip[1] + 210)
        ctx.move_to(hip[0] + 140, hip[1] + 56); ctx.line_to(hip[0] + 160, hip[1] + 210)
        ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(6); ctx.stroke()
        knee = add(hip, (1, 0), 190); foot = add(knee, (0.15, 1), 170)
    else:
        tv = (-0.10, 0.995); hip = add(S, tv, 270); head = add(S, tv, -100)
        d = (0.70, 0.714); fmax = math.radians(125)
        # atril del predicador (bajo el brazo)
        pn = rot(d, math.pi / 2)              # cara posterior del brazo (abajo-izquierda)
        p0 = add(add(S, d, 40), pn, 34); p1 = add(add(S, d, 215), pn, 34)
        ctx.move_to(*p0); ctx.line_to(*p1); ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(24); ctx.stroke()
        ctx.move_to(*p0); ctx.line_to(*p1); ctx.set_source_rgba(*col, 0.12 * a); ctx.set_line_width(44); ctx.stroke()
        st = add(p0, d, 60)
        ctx.move_to(st[0], st[1] + 14); ctx.line_to(st[0] + 10, hip[1] + 230)
        ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(6); ctx.stroke()
        ctx.move_to(hip[0] - 70, hip[1] + 46); ctx.line_to(hip[0] + 60, hip[1] + 46)
        ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(20); ctx.stroke()
        knee = add(hip, (0.98, 0.2), 170); foot = add(knee, (-0.05, 1), 170)
    flex = fmax * ph
    E = add(S, d, 200)
    fd = rot(d, -flex)
    Hd = add(E, fd, 180)
    n = rot(d, -math.pi / 2)                  # cara anterior del brazo
    # tronco y pierna (holograma tenue)
    ctx.move_to(*S); ctx.line_to(*hip); ctx.set_source_rgba(*CE, 0.22 * a); ctx.set_line_width(60); ctx.stroke()
    ctx.move_to(*S); ctx.line_to(*hip); ctx.set_source_rgba(*CE, 0.80 * a); ctx.set_line_width(11); ctx.stroke()
    ctx.move_to(*hip); ctx.line_to(*knee); ctx.line_to(*foot); ctx.set_source_rgba(*CE, 0.45 * a); ctx.set_line_width(10); ctx.stroke()
    # braquial (bajo el bíceps: mitad baja del húmero → cúbito)
    r0 = add(add(S, d, 95), n, 6); r1 = add(add(E, fd, 26), n, 2)
    muscle(ctx, r0, r1, n, 22 + 6 * ph, BR, rk, a, 0.62, 3)
    # bíceps (cruza el hombro: nace en la escápula)
    b0 = add(add(S, d, 4), n, 10); b1 = add(add(E, fd, 34), n, 6)
    muscle(ctx, b0, b1, n, 30 + 16 * ph, BI, bk, a, 0.55, 3.5)
    if bk > 0.6:
        for j in range(3):
            f = (t * 0.9 + j / 3) % 1
            c = add(add(b0, (b1[0] - b0[0], b1[1] - b0[1]), 0.15 + 0.7 * f), n, 20 + 8 * ph)
            ctx.new_path(); ctx.arc(c[0], c[1], 5, 0, 6.283); ctx.set_source_rgba(*WH, 0.75 * a * math.sin(math.pi * f)); ctx.fill()
    # huesos
    ctx.move_to(*S); ctx.line_to(*E); ctx.set_source_rgba(*CE, 0.92 * a); ctx.set_line_width(15); ctx.stroke()
    ctx.move_to(*E); ctx.line_to(*Hd); ctx.set_line_width(13); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 0, 22, 0, 6.283); ctx.set_source_rgba(*CE, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, a); ctx.set_line_width(4); ctx.stroke()
    ctx.new_path(); ctx.arc(*E, 14, 0, 6.283); ctx.set_source_rgba(*WH, 0.85 * a); ctx.fill()
    dumbbell(ctx, add(Hd, fd, 10), (0.0, 1.0) if False else rot(fd, math.pi / 2), a)
    # cabeza
    ctx.new_path(); ctx.arc(head[0], head[1], 46, 0, 6.283); ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(3.5); ctx.stroke()
    ctx.new_path(); ctx.arc(head[0] + 24, head[1] - 4, 5, 0, 6.283); ctx.set_source_rgba(*CE, 0.9 * a); ctx.fill()
    ctx.restore()


def xsec(ctx, cx, cy, r, t, a, bk=1.0, rk=1.0):
    """corte transversal del brazo (ESQUEMA): húmero, braquial pegado al hueso y bíceps por delante (arriba)"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.set_source_rgba(*CE, 0.06 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.7 * a); ctx.set_line_width(4); ctx.stroke()
    # tríceps (atrás, tenue)
    ctx.save(); ctx.translate(0, r * 0.55); ctx.scale(0.72, 0.36); ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*MU, 0.14 * a); ctx.fill_preserve(); ctx.set_source_rgba(*MU, 0.55 * a); ctx.set_line_width(3); ctx.stroke()
    # braquial (entre el hueso y el bíceps)
    ctx.save(); ctx.translate(0, -r * 0.16); ctx.scale(0.62, 0.26); ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*BR, (0.08 + 0.32 * rk) * a); ctx.fill_preserve(); ctx.set_source_rgba(*BR, (0.4 + 0.6 * rk) * a); ctx.set_line_width(3); ctx.stroke()
    # bíceps (adelante)
    ctx.save(); ctx.translate(0, -r * 0.58); ctx.scale(0.58, 0.30); ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*BI, (0.08 + 0.32 * bk) * a); ctx.fill_preserve(); ctx.set_source_rgba(*BI, (0.4 + 0.6 * bk) * a); ctx.set_line_width(3); ctx.stroke()
    # húmero
    ctx.new_path(); ctx.arc(0, r * 0.12, r * 0.15, 0, 6.283); ctx.set_source_rgba(*WH, 0.6 * a); ctx.fill()
    sy = -r + (t * 120) % (2 * r)
    hw = math.sqrt(max(0, r * r - sy * sy))
    ctx.move_to(-hw, sy); ctx.line_to(hw, sy); ctx.set_source_rgba(*WH, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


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


def arm_zones(ctx, cx, top, h, k, kt, kb, t):
    """brazo (frente) dividido en zona alta y baja (ESQUEMA)"""
    if k <= 0: return
    ctx.save()
    w = 150
    # contorno del brazo
    ctx.new_path(); ctx.move_to(cx - w / 2, top); ctx.curve_to(cx - w / 2 - 30, top + h * 0.4, cx - w / 2 - 10, top + h * 0.8, cx - w / 2 + 20, top + h)
    ctx.line_to(cx + w / 2 - 20, top + h); ctx.curve_to(cx + w / 2 + 10, top + h * 0.8, cx + w / 2 + 30, top + h * 0.4, cx + w / 2, top)
    ctx.close_path(); ctx.set_source_rgba(*CE, 0.05 * k); ctx.fill_preserve(); ctx.set_source_rgba(*CE, 0.6 * k); ctx.set_line_width(3.5); ctx.stroke()
    # zona alta
    rrect(ctx, cx - w / 2 - 6, top + 20, w + 12, h * 0.40, 30)
    ctx.set_source_rgba(*IN, (0.08 + 0.30 * kt) * k); ctx.fill_preserve(); ctx.set_source_rgba(*IN, (0.3 + 0.7 * kt) * k); ctx.set_line_width(4); ctx.stroke()
    # zona baja
    rrect(ctx, cx - w / 2 + 4, top + h * 0.55, w - 8, h * 0.40, 30)
    ctx.set_source_rgba(*PR, (0.08 + 0.30 * kb) * k); ctx.fill_preserve(); ctx.set_source_rgba(*PR, (0.3 + 0.7 * kb) * k); ctx.set_line_width(4); ctx.stroke()
    # codo
    ctx.new_path(); ctx.arc(cx, top + h + 16, 16, 0, 6.283); ctx.set_source_rgba(*WH, 0.8 * k); ctx.fill()
    text(ctx, "HOMBRO", cx, top - 22, F_MONO, 24, MU, k, align="center", bold=True)
    text(ctx, "CODO", cx, top + h + 70, F_MONO, 24, MU, k, align="center", bold=True)
    ctx.restore()


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        k2 = ease((u - 0.12) / 0.35)
        curl_fig(ctx, 200, 560, 0.62, "inc", rep(t), k, IN, 0.9, 0.5, t)
        curl_fig(ctx, 690, 560, 0.62, "pre", rep(t + 0.9), k2, PR, 0.6, 0.9, t)
        text(ctx, "INCLINADO", 300, 960, F_BIG, 60, IN, k, align="center")
        text(ctx, "PREDICADOR", 790, 960, F_BIG, 60, PR, k2, align="center")
        pop(ctx, "VS", 545, 640, 96, AM, easeb((u - 0.3) / 0.45))
        pop(ctx, "¿QUÉ GANÓ CADA UNO?", 540, 1060, 70, AM, easeb((u - lt(0) - 4.2) / 0.5))
    elif i == 1:
        curl_fig(ctx, 230, 520, 0.46, "inc", rep(t), k, IN, 0.7, 0.5, t)
        curl_fig(ctx, 650, 520, 0.46, "pre", rep(t + 0.9), k, PR, 0.6, 0.7, t)
        text(ctx, "BRAZO 1", 300, 840, F_MONO, 30, IN, k, align="center", bold=True)
        text(ctx, "BRAZO 2", 730, 840, F_MONO, 30, PR, k, align="center", bold=True)
        ks = [ease((u - lt(1) - x) / 0.5) for x in (1.0, 2.6, 4.6, 5.6)]
        chip(ctx, 260, 900, "21 ADULTOS", CY, ks[0]); chip(ctx, 540, 900, "12 SEMANAS", CY, ks[1])
        chip(ctx, 820, 900, "5 × 10", AM, ks[2])
        text(ctx, "70 % DE 1RM · 2 DÍAS POR SEMANA", 540, 1020, F_MONO, 28, AM, ks[3], align="center", bold=True)
    elif i == 2:
        xsec(ctx, 540, 610, 150, t, k, 1.0, 0.2)
        text(ctx, "BÍCEPS", 760, 540, F_MONO, 30, BI, k, bold=True)
        kv1 = ease((u - lt(2) - 3.6) / 1.0); kv2 = ease((u - lt(2) - 4.8) / 1.0)
        hbar(ctx, 850, 22.1 / 24, IN, kv1, "INCLINADO", "+22 %")
        hbar(ctx, 985, 18.9 / 24, PR, kv2, "PREDICADOR", "+19 %")
    elif i == 3:
        xsec(ctx, 540, 610, 150, t, k, 0.2, 1.0)
        text(ctx, "BRAQUIAL", 735, 625, F_MONO, 30, BR, k, bold=True)
        text(ctx, "BÍCEPS", 760, 540, F_MONO, 26, MU, k, bold=True)
        kv1 = ease((u - lt(3) - 4.2) / 1.0); kv2 = ease((u - lt(3) - 5.4) / 1.0)
        hbar(ctx, 850, 21.1 / 24, PR, kv1, "PREDICADOR", "+21 %")
        hbar(ctx, 985, 17.1 / 24, IN, kv2, "INCLINADO", "+17 %")
    elif i == 4:
        kv1 = ease((u - lt(4) - 3.2) / 1.1); kv2 = ease((u - lt(4) - 3.6) / 1.1)
        bar(ctx, 250, 880, 220, 360, 17.6 * kv1, 20, IN, k, f"+{17.6 * kv1:.0f} %" if kv1 > 0.1 else "", "INCLINADO", 76)
        bar(ctx, 610, 880, 220, 360, 19.2 * kv2, 20, PR, k, f"+{19.2 * kv2:.0f} %" if kv2 > 0.1 else "", "PREDICADOR", 76)
        pop(ctx, "CASI EMPATE", 540, 1040, 72, AM, easeb((u - lt(4) - 3.4) / 0.5))
    elif i == 5:
        kt = ease((u - lt(5) - 2.4) / 0.6); kb = ease((u - lt(5) - 5.0) / 0.6)
        arm_zones(ctx, 540, 520, 470, k, kt, kb, t)
        text(ctx, "INCLINADO", 300, 640, F_BIG, 48, IN, kt, align="center")
        text(ctx, "+ PARTE ALTA", 300, 690, F_MONO, 26, WH, kt, align="center", bold=True)
        text(ctx, "PREDICADOR", 790, 860, F_BIG, 48, PR, kb, align="center")
        text(ctx, "+ PARTE BAJA", 790, 910, F_MONO, 26, WH, kb, align="center", bold=True)
    elif i == 6:
        c1 = ease((u - lt(6) - 0.5) / 0.5); c2 = ease((u - lt(6) - 1.2) / 0.5); c3 = ease((u - lt(6) - 2.6) / 0.5)
        card(ctx, 140, 470, 800, 150, IN, c1, "CURL INCLINADO", "UN POCO MÁS DE BÍCEPS · PARTE ALTA")
        card(ctx, 140, 650, 800, 150, PR, c2, "CURL PREDICADOR", "UN POCO MÁS DE BRAQUIAL · PARTE BAJA")
        card(ctx, 140, 830, 800, 150, AM, c3, "ALTERNA LOS DOS", "EL BRAZO COMPLETO CRECIÓ PARECIDO")
    elif i == 7:
        curl_fig(ctx, 250, 560, 0.62, "inc", rep(t), k, IN, 0.8, 0.5, t)
        curl_fig(ctx, 690, 560, 0.62, "pre", rep(t + 0.9), k, PR, 0.5, 0.8, t)
        pop(ctx, "SÍGUEME", 540, 1060, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    S1 = "Kobayashi, Maeo et al., J Sports Sci 2026 · doi:10.1080/02640414.2026.2741751"
    if i == 0:
        pill(ctx, "UN BRAZO DE CADA LADO", W / 2, 214, IN, k, 30)
        title(ctx, "CURL INCLINADO O PREDICADOR", WH, 380, 80, k)
    elif i == 1:
        pill(ctx, "ENSAYO · MISMA PERSONA, DOS BRAZOS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "CADA BRAZO, SU CURL", WH, 380, 88, k)
        src(ctx, S1, k, 1130)
    elif i == 2:
        pill(ctx, "VOLUMEN POR RESONANCIA · 12 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "BÍCEPS", BI, 380, 96, k)
        note(ctx, "CORTE DEL BRAZO: ESQUEMA", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 3:
        pill(ctx, "EL MÚSCULO DE ABAJO", W / 2, 214, BR, k, 30, filled=True)
        title(ctx, "BRAQUIAL", BR, 380, 96, k)
        note(ctx, "BRAQUIORRADIAL: +18 % CON PREDICADOR VS. +14 %", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 4:
        pill(ctx, "TODOS LOS FLEXORES DEL CODO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "EL TOTAL", WH, 380, 96, k)
        note(ctx, "DIFERENCIA NO SIGNIFICATIVA (P = 0,134)", k, 1112)
        src(ctx, S1, k, 1150)
    elif i == 5:
        pill(ctx, "OTRO ESTUDIO · 8 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "63 MUJERES EN BRASIL", WH, 380, 86, k)
        note(ctx, "GROSOR MUSCULAR POR ECOGRAFÍA · ZONAS EN ESQUEMA", k, 1092)
        src(ctx, "Kassiano et al., Int J Sports Med 2025 · doi:10.1055/a-2517-0509", k, 1130)
    elif i == 6:
        pill(ctx, "EN TU RUTINA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "NINGUNO GANA EN TODO", WH, 380, 86, k)
        note(ctx, "CON CARGA IGUALADA EN POLEA NO HUBO DIFERENCIAS (ATTARIEH 2025)", k, 1062)
        src(ctx, "doi:10.1002/ejsc.12279 · doi:10.1080/02640414.2026.2741751", k, 1100)
    elif i == 7:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 81 · CURL INCLINADO VS. PREDICADOR")
