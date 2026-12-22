"""v075 · ¿Hip thrust o sentadilla: cuál hace crecer más el glúteo? (Plotkin et al. 2023, Front Physiol 14:1279170:
34 jóvenes sin experiencia (18 hip thrust, 16 sentadilla), 3–6 series de 8–12, 2/sem, 9 semanas, volumen de series igualado;
resonancia: glúteo mayor (inferior/medio/superior) similar entre grupos (estimaciones levemente a favor del hip thrust,
con mucha incertidumbre); sentadilla > cuádriceps (+3,6 cm²) y aductores (+2,5 cm²); EMG del glúteo mayor en el hip thrust
en todas las zonas y todos dijeron sentirlo más, pero eso no predijo el crecimiento; 3RM sentadilla +44 % vs +17 %,
3RM hip thrust +63 % vs +34 %, peso muerto +15 % vs +16 %; corrección 2026 solo de financiamiento/conflictos/registro;
contexto: metaanálisis Krause Neto et al. 2025, 12 estudios) · serie GLÚTEO ·
paleta azul acero noche + coral (hip thrust) + verde lima (sentadilla) + rosa (glúteo) + celeste (cuádriceps) + violeta (aductores)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.42, 0.86, 1.0)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.035, 0.062, 0.120], [0.006, 0.012, 0.030])
from engine_ext import *
CY = ACC
HTC = (1.0, 0.52, 0.36)    # coral: hip thrust
SQC = (0.55, 0.96, 0.42)   # lima: sentadilla
GL = (1.0, 0.42, 0.74)     # rosa: glúteo
QU = (0.40, 0.80, 1.0)     # celeste: cuádriceps
AD = (0.72, 0.58, 1.0)     # violeta: aductores
CE = (0.86, 0.90, 1.0)     # huesos / estructura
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


def body(ctx, S, H, K, A, toe, head, a, gl=0.8, qu=0.3, ad=0.2, t=0.0, fibers=True):
    """dibuja torso/muslo/pierna con glúteo, cuádriceps y aductores (esquema)"""
    ut = unit(H, S); uk = unit(H, K)
    pb = rot(ut, -math.pi / 2)             # espalda / parte posterior del tronco
    thp = rot(uk, math.pi / 2)             # parte posterior del muslo
    # torso
    ctx.move_to(*S); ctx.line_to(*H); ctx.set_source_rgba(*CE, 0.30 * a); ctx.set_line_width(54); ctx.stroke()
    ctx.move_to(*S); ctx.line_to(*H); ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(11); ctx.stroke()
    # aductores (detrás del cuádriceps), cuádriceps, glúteo
    muscle(ctx, add(H, uk, 18), add(K, uk, -40), thp, 20, AD, ad, a, 0.35)
    muscle(ctx, add(add(H, uk, 26), thp, -8), add(add(K, uk, -14), thp, -8), (-thp[0], -thp[1]), 36, QU, qu, a, 0.45)
    g0 = add(add(H, ut, 62), pb, 8); g1 = add(add(H, uk, 64), thp, 6)
    gn = unit((0, 0), (pb[0] + thp[0], pb[1] + thp[1]))
    muscle(ctx, g0, g1, gn, 58, GL, gl, a, 0.5, 4.5)
    if fibers and gl > 0.6:
        for j in range(3):
            f = (t * 0.9 + j / 3) % 1
            c = add(add(g0, (g1[0] - g0[0], g1[1] - g0[1]), 0.15 + 0.7 * f), gn, 26)
            ctx.new_path(); ctx.arc(c[0], c[1], 5, 0, 6.283); ctx.set_source_rgba(*WH, 0.75 * gl * a * math.sin(math.pi * f)); ctx.fill()
    # huesos
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*H); ctx.line_to(*K); ctx.set_source_rgba(*CE, 0.92 * a); ctx.set_line_width(14); ctx.stroke()
    ctx.move_to(*K); ctx.line_to(*A); ctx.set_line_width(12); ctx.stroke()
    ctx.move_to(*A); ctx.line_to(*toe); ctx.set_line_width(10); ctx.stroke()
    for P, r in ((H, 17), (K, 13)):
        ctx.new_path(); ctx.arc(P[0], P[1], r, 0, 6.283); ctx.set_source_rgba(*WH, 0.85 * a); ctx.fill()
    ctx.new_path(); ctx.arc(head[0], head[1], 42, 0, 6.283); ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(3.5); ctx.stroke()


def bar_end(ctx, P, a, col=AM, r=44):
    ctx.new_path(); ctx.arc(P[0], P[1], r, 0, 6.283); ctx.set_source_rgba(*col, 0.12 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.arc(P[0], P[1], 9, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.fill()


def squat_fig(ctx, x, y, s, depth, a, t=0.0, gl=0.8, qu=0.6, ad=0.5, label=None):
    """sentadilla con barra, de perfil mirando a la derecha. (x,y) = tobillo en el suelo"""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    A = (0, 0); toe = (70, 6)
    a_s = math.radians(38 * depth); a_t = math.radians(92 * depth); a_tr = math.radians(12 + 33 * depth)
    K = add(A, (math.sin(a_s), -math.cos(a_s)), 175)
    H = add(K, (-math.sin(a_t), -math.cos(a_t)), 185)
    S = add(H, (math.sin(a_tr), -math.cos(a_tr)), 205)
    head = add(S, (math.sin(a_tr), -math.cos(a_tr)), 62)
    ctx.move_to(-120, 8); ctx.line_to(170, 8); ctx.set_source_rgba(*MU, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
    body(ctx, S, H, K, A, toe, head, a, gl, qu, ad, t)
    bar_end(ctx, add(S, (-math.cos(a_tr), -math.sin(a_tr)), 30), a)
    ctx.restore()


def ht_fig(ctx, x, y, s, ext, a, t=0.0, gl=0.9, qu=0.25, ad=0.2):
    """hip thrust: espalda alta en el banco, pies en el suelo. (x,y) = borde del banco (hombros)"""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # banco
    rrect(ctx, -210, 6, 200, 150, 14); ctx.set_source_rgba(*MU, 0.10 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*MU, 0.6 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.move_to(-230, 160); ctx.line_to(440, 160); ctx.set_source_rgba(*MU, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
    S = (-10, -6); A = (330, 156); toe = (392, 150)
    H = (lerp(140, 178, ext), lerp(126, -18, ext))
    # rodilla por cinemática inversa (rodilla hacia arriba)
    L1, L2 = 185, 175
    dx, dy = A[0] - H[0], A[1] - H[1]; dd = min(math.hypot(dx, dy), L1 + L2 - 1)
    aa = (L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd); aa = math.acos(max(-1, min(1, aa)))
    base = math.atan2(dy, dx); ang = base - aa
    K = (H[0] + L1 * math.cos(ang), H[1] + L1 * math.sin(ang))
    ut = unit(H, S)
    head = add(S, ut, 66)
    body(ctx, S, H, K, A, toe, head, a, gl, qu, ad, t)
    bar_end(ctx, add(H, rot(ut, math.pi / 2), 46), a)
    ctx.restore()


def mri_pelvis(ctx, cx, cy, s, t, a, glk=1.0):
    """corte transversal de cadera (esquema): pelvis y glúteos atrás"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.save(); ctx.scale(1.0, 0.62); ctx.new_path(); ctx.arc(0, 0, 230, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve(); ctx.set_source_rgba(*CE, 0.7 * a); ctx.set_line_width(4); ctx.stroke()
    for sx in (-1, 1):
        ctx.save(); ctx.translate(sx * 108, 62); ctx.rotate(sx * 0.35); ctx.scale(1.0, 0.62); ctx.new_path(); ctx.arc(0, 0, 100, 0, 6.283); ctx.restore()
        ctx.set_source_rgba(*GL, (0.10 + 0.30 * glk) * a); ctx.fill_preserve(); ctx.set_source_rgba(*GL, 0.95 * a); ctx.set_line_width(3.5); ctx.stroke()
        ctx.save(); ctx.translate(sx * 120, -10); ctx.scale(1.0, 0.55); ctx.new_path(); ctx.arc(0, 0, 40, 0, 6.283); ctx.restore()
        ctx.set_source_rgba(*WH, 0.5 * a); ctx.fill()
    ctx.new_path(); ctx.arc(0, 40, 22, 0, 6.283); ctx.set_source_rgba(*WH, 0.5 * a); ctx.fill()
    sy = -140 + (t * 110) % 280
    hw = 230 * math.sqrt(max(0, 1 - (sy / 142.6) ** 2))
    ctx.move_to(-hw, sy); ctx.line_to(hw, sy); ctx.set_source_rgba(*WH, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


def mri_thigh(ctx, cx, cy, r, t, a, qk=1.0, ak=1.0):
    """corte transversal del muslo (esquema): cuádriceps adelante, aductores medial, isquios atrás"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.set_source_rgba(*CE, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.7 * a); ctx.set_line_width(4); ctx.stroke()
    def blob(x, y, sx, sy, col, k):
        ctx.save(); ctx.translate(x, y); ctx.scale(sx, sy); ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.restore()
        ctx.set_source_rgba(*col, (0.08 + 0.30 * k) * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, (0.4 + 0.55 * k) * a); ctx.set_line_width(3); ctx.stroke()
    blob(0, -r * 0.42, 0.74, 0.46, QU, qk)
    blob(-r * 0.52, r * 0.22, 0.36, 0.44, AD, ak)
    blob(r * 0.22, r * 0.52, 0.56, 0.34, MU, 0.1)
    ctx.new_path(); ctx.arc(r * 0.08, -r * 0.02, r * 0.14, 0, 6.283); ctx.set_source_rgba(*WH, 0.6 * a); ctx.fill()
    sy = -r + (t * 120) % (2 * r)
    hw = math.sqrt(max(0, r * r - sy * sy))
    ctx.move_to(-hw, sy); ctx.line_to(hw, sy); ctx.set_source_rgba(*WH, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


def emg(ctx, x, y, w, amp, col, a, t, lab):
    if a <= 0: return
    rrect(ctx, x, y - 50, w, 100, 14); ctx.set_source_rgba(*col, 0.06 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.5 * a); ctx.set_line_width(2.5); ctx.stroke()
    ctx.move_to(x + 10, y)
    for j in range(1, 120):
        xx = x + 10 + (w - 20) * j / 119
        env = 0.5 + 0.5 * math.sin(j * 0.11 - t * 3)
        v = math.sin(j * 1.7 + t * 31) * math.sin(j * 0.73 + t * 17)
        ctx.line_to(xx, y - 42 * amp * env * v)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(2.5); ctx.stroke()
    text(ctx, lab, x + w / 2, y + 86, F_MONO, 24, col, a, align="center", bold=True)


def bar(ctx, x, base, w, maxh, v, vmax, col, k, val, lab=None, vs=34):
    hh = maxh * v / vmax * k
    rrect(ctx, x, base - max(hh, 6), w, max(hh, 6), 10); ctx.set_source_rgba(*col, 0.3 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    text(ctx, val, x + w / 2, base - max(hh, 6) - 16, F_MONO, vs, WH, k, align="center", bold=True)
    if lab: text(ctx, lab, x + w / 2, base + 42, F_MONO, 24, col, k, align="center", bold=True)


def card(ctx, x, y, w, h, col, k, head, sub):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 58, w - 40)
    text(ctx, head, x + w / 2, y + 74, F_BIG, sz, WH, k, align="center")
    sz2 = fit_size(ctx, sub, F_MONO, 24, w - 30, True)
    text(ctx, sub, x + w / 2, y + 122, F_MONO, sz2, col, k, align="center", bold=True)


def legend(ctx, x, y, items, a):
    for j, (col, s_) in enumerate(items):
        ctx.new_path(); ctx.arc(x, y + j * 40, 10, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.fill()
        text(ctx, s_, x + 24, y + j * 40 + 9, F_MONO, 24, col, a, align="left", bold=True)


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    w = wave(t)
    if i == 0:
        ht_fig(ctx, 220, 790, 0.72, w, k, t, gl=0.5 + 0.5 * w)
        squat_fig(ctx, 800, 980, 0.78, 1 - w, k, t, gl=0.4 + 0.5 * (1 - w), qu=0.4 + 0.5 * (1 - w))
        text(ctx, "HIP THRUST", 280, 1040, F_MONO, 34, HTC, k, align="center", bold=True)
        text(ctx, "SENTADILLA", 790, 1040, F_MONO, 34, SQC, k, align="center", bold=True)
        pop(ctx, "VS", 540, 640, 84, AM, easeb((u - lt(0) - 1.2) / 0.5))
    elif i == 1:
        n = int(34 * clamp((u - 0.1) / 1.6))
        split = ease((u - lt(1) - 4.4) / 1.0)
        for j in range(n):
            g = 0 if j < 18 else 1
            col_j = (np.array(CE) * (1 - split) + np.array(HTC if g == 0 else SQC) * split).tolist()
            jj = j if g == 0 else j - 18
            x0 = 540 + (j - 16.5) * 22
            x1 = (130 + (jj % 9) * 40) if g == 0 else (640 + (jj % 8) * 40)
            y1 = 470 + (jj // 9 if g == 0 else jj // 8) * 52
            x = lerp(x0, x1, split); yy = lerp(470, y1, split)
            ctx.new_path(); ctx.arc(x, yy, 9, 0, 6.283); ctx.set_source_rgba(*col_j, 0.9 * k); ctx.fill()
            ctx.move_to(x, yy + 13); ctx.line_to(x, yy + 33); ctx.set_source_rgba(*col_j, 0.9 * k); ctx.set_line_width(5); ctx.stroke()
        kg = ease((u - lt(1) - 4.8) / 0.5)
        text(ctx, "18 · SOLO HIP THRUST", 290, 640, F_MONO, 26, HTC, kg, align="center", bold=True)
        text(ctx, "16 · SOLO SENTADILLA", 790, 640, F_MONO, 26, SQC, kg, align="center", bold=True)
        ht_fig(ctx, 230, 830, 0.46, w, kg, t, gl=0.5 + 0.5 * w)
        squat_fig(ctx, 790, 1010, 0.50, 1 - w, kg, t, gl=0.4 + 0.4 * (1 - w), qu=0.4 + 0.4 * (1 - w))
    elif i == 2:
        kf = ease((u - 0.1) / 0.5)
        ht_fig(ctx, 330, 600, 0.75, w, kf, t, gl=1.0)
        ke = ease((u - lt(2) - 1.6) / 0.6)
        emg(ctx, 130, 860, 380, 1.0, HTC, ke, t, "HIP THRUST")
        emg(ctx, 570, 860, 380, 0.6, SQC, ke, t, "SENTADILLA")
        pop(ctx, "TODOS: «LO SIENTO MÁS»", 540, 1040, 46, GL, easeb((u - lt(2) - 3.6) / 0.5))
    elif i == 3:
        km = ease((u - 0.1) / 0.5)
        mri_pelvis(ctx, 540, 640, 1.0, t, km)
        text(ctx, "GLÚTEO MAYOR", 540, 822, F_MONO, 28, GL, km, align="center", bold=True)
        kb = ease((u - lt(3) - 1.8) / 1.0)
        base = 1010
        bar(ctx, 280, base, 200, 150, 1.0, 1.0, HTC, kb, "", "HIP THRUST")
        bar(ctx, 600, base, 200, 150, 0.94, 1.0, SQC, kb, "", "SENTADILLA")
        pop(ctx, "≈", 540, 960, 110, AM, easeb((u - lt(3) - 2.6) / 0.5))
    elif i == 4:
        km = ease((u - 0.1) / 0.5)
        mri_thigh(ctx, 300, 640, 170, t, km, qk=0.5 + 0.5 * w, ak=0.5 + 0.5 * w)
        legend(ctx, 120, 860, [(QU, "CUÁDRICEPS"), (AD, "ADUCTORES")], km)
        kq = ease((u - lt(4) - 2.4) / 0.6); ka = ease((u - lt(4) - 3.6) / 0.6)
        card(ctx, 560, 470, 400, 150, QU, kq, "+3,6 CM²", "CUÁDRICEPS · SENTADILLA")
        card(ctx, 560, 660, 400, 150, AD, ka, "+2,5 CM²", "ADUCTORES · SENTADILLA")
        text(ctx, "VENTAJA SOBRE EL HIP THRUST", 760, 860, F_MONO, 22, SQC, ka, align="center", bold=True)
    elif i == 5:
        groups = [("3RM SENTADILLA", 44, 17), ("3RM HIP THRUST", 34, 63), ("3RM PESO MUERTO", 15, 16)]
        base = 960
        for j, (lab, sq, ht) in enumerate(groups):
            kk = ease((u - 0.2 - j * 1.1) / 0.8)
            x = 110 + j * 300
            bar(ctx, x, base, 110, 330, sq, 63, SQC, kk, f"+{sq} %", vs=28)
            bar(ctx, x + 130, base, 110, 330, ht, 63, HTC, kk, f"+{ht} %", vs=28)
            text(ctx, lab, x + 120, base + 44, F_MONO, 22, WH, kk, align="center", bold=True)
        legend(ctx, 330, 470, [(SQC, "SENTADILLA"), (HTC, "HIP THRUST")], k)
        pop(ctx, "≈", 850, 520, 90, AM, easeb((u - lt(5) - 3.6) / 0.5))
    elif i == 6:
        kw = easeb((u - 0.1) / 0.5)
        if kw > 0:
            ctx.save(); ctx.translate(540, 590); ctx.scale(kw, kw)
            ctx.move_to(0, -120); ctx.line_to(130, 100); ctx.line_to(-130, 100); ctx.close_path()
            ctx.set_source_rgba(*AM, 0.15); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 1); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "!", 0, 76, F_BIG, 150, AM, 1, align="center")
            ctx.restore()
        items = [("34 PRINCIPIANTES · 9 SEMANAS", 0.6, WH), ("SENTIRLO MÁS ≠ CRECER MÁS", 3.0, GL),
                 ("METAANÁLISIS 2025 (12 ESTUDIOS):", 4.2, WH), ("VARIOS EJERCICIOS DE CADERA SIRVEN", 4.8, AM)]
        for j, (s_, dt, col) in enumerate(items):
            kk = ease((u - lt(6) - dt) / 0.4)
            text(ctx, s_, 540, 790 + j * 56, F_MONO, 32, col, kk, align="center", bold=True)
    elif i == 7:
        c1 = ease((u - lt(7) - 0.8) / 0.5); c2 = ease((u - lt(7) - 2.6) / 0.5)
        squat_fig(ctx, 290, 770, 0.52, 1 - w, c1, t, gl=0.4 + 0.4 * (1 - w), qu=0.4 + 0.5 * (1 - w), ad=0.3 + 0.4 * (1 - w))
        ht_fig(ctx, 700, 650, 0.50, w, c2, t, gl=0.5 + 0.5 * w)
        card(ctx, 110, 850, 400, 150, SQC, c1, "SENTADILLA", "GLÚTEO + MUSLOS")
        card(ctx, 570, 850, 400, 150, HTC, c2, "HIP THRUST", "FOCO EN EL GLÚTEO")
        pop(ctx, "O LOS DOS", 540, 1080, 48, AM, easeb((u - lt(7) - 4.4) / 0.5))
    elif i == 8:
        ht_fig(ctx, 420, 760, 0.62, w, k, t, gl=0.5 + 0.5 * w)
        pop(ctx, "SÍGUEME", 540, 1000, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    P = "Plotkin et al., Front Physiol 2023 · doi:10.3389/fphys.2023.1279170"
    if i == 0:
        pill(ctx, "HIP THRUST VS. SENTADILLA", W / 2, 214, HTC, k, 30)
        title(ctx, "¿CUÁL HACE CRECER MÁS TU GLÚTEO?", WH, 380, 80, k)
    elif i == 1:
        pill(ctx, "EL ESTUDIO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "UN EJERCICIO POR GRUPO", WH, 380, 88, k)
        note(ctx, "34 JÓVENES SIN EXPERIENCIA · 3–6 SERIES DE 8–12 · 2 VECES/SEM · 9 SEMANAS", k, 1092)
        src(ctx, P, k, 1130)
    elif i == 2:
        pill(ctx, "ELECTROMIOGRAFÍA", W / 2, 214, GL, k, 30, filled=True)
        title(ctx, "EL HIP THRUST SE SIENTE MÁS", WH, 380, 84, k)
        note(ctx, "ESQUEMA · MÁS ACTIVIDAD ELÉCTRICA (EMG) DEL GLÚTEO EN EL HIP THRUST, PRIMERA SESIÓN", k, 1092)
        src(ctx, P, k, 1130)
    elif i == 3:
        pill(ctx, "RESULTADO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "GLÚTEO: CRECIÓ PARECIDO", WH, 380, 88, k)
        note(ctx, "ESQUEMA · RESONANCIA ANTES Y DESPUÉS · DIFERENCIAS PEQUEÑAS E INCIERTAS ENTRE GRUPOS", k, 1092)
        src(ctx, P, k, 1130)
    elif i == 4:
        pill(ctx, "LA DIFERENCIA", W / 2, 214, SQC, k, 30, filled=True)
        title(ctx, "LOS MUSLOS", WH, 380, 90, k)
        note(ctx, "ESQUEMA · ÁREA DE SECCIÓN MEDIDA CON RESONANCIA · VENTAJA DE LA SENTADILLA", k, 1092)
        src(ctx, P, k, 1130)
    elif i == 5:
        pill(ctx, "FUERZA", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "CADA UNO GANA EN LO SUYO", WH, 380, 86, k)
        note(ctx, "AUMENTO MEDIO DEL MÁXIMO A 3 REPETICIONES (3RM) EN 9 SEMANAS", k, 1092)
        src(ctx, P, k, 1130)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "SENTIR NO ES CRECER", WH, 380, 90, k)
        src(ctx, "Krause Neto et al., Front Physiol 2025 · doi:10.3389/fphys.2025.1542334", k, 1130)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, SQC, k, 30, filled=True)
        title(ctx, "TU DÍA DE GLÚTEO", WH, 380, 90, k)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 75 · GLÚTEO")
