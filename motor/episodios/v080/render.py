"""v080 · Una pierna sentada, la otra acostada: ¿cuál creció más? (curl femoral · serie UNA PIERNA DE CADA LADO)
Fuentes verificadas en PubMed (texto completo PMC7969179):
- Maeo et al. 2021, Med Sci Sports Exerc 53(4):825-837 (doi:10.1249/MSS.0000000000002523): 20 adultos sanos sin
  entrenamiento sistemático de fuerza en los 12 meses previos; una pierna curl sentado (cadera ~90°), la otra acostado
  (cadera ~30°); 70 % 1RM, 5 series de 10, 2 sesiones/semana, 12 semanas. Volumen por resonancia: isquiotibiales completos
  +14 % vs +9 %; cabeza larga del bíceps femoral +14,4 % vs +6,5 %; semitendinoso +23,6 % vs +19,3 %;
  semimembranoso +8,2 % vs +3,6 %; cabeza corta (monoarticular) +10 % vs +9 % (sin diferencia).
- Varovic et al. 2025, Int J Sports Med 46(14):1027-1036 (doi:10.1055/a-2615-4935): metaanálisis bayesiano, 12 estudios:
  entrenar con longitud muscular media mayor o menor produce efectos hipertróficos similares (diferencias triviales).
- Wolf et al. 2026 (e-pub 2025), Sports Med Health Sci 8(1):34-42 (doi:10.1016/j.smhs.2025.03.001): revisión sistemática,
  8 estudios: el tamaño muscular podría aumentar más con músculo largo, pero la evidencia es mixta.
Serie UNA PIERNA DE CADA LADO · paleta petróleo noche + menta (HUD) + ámbar (sentado) + celeste (acostado) + rosa (femoral)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.40, 1.0, 0.78)   # menta (HUD)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.020, 0.080, 0.085], [0.004, 0.018, 0.022])
from engine_ext import *
CY = ACC
SE = (1.0, 0.64, 0.26)    # ámbar anaranjado: sentado
PR = (0.45, 0.76, 1.0)    # celeste: acostado
HM = (1.0, 0.42, 0.56)    # rosa: isquiotibiales
CE = (0.86, 0.92, 0.96)   # huesos / estructura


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
def add(p, v, s=1.0): return (p[0] + v[0] * s, p[1] + v[1] * s)


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
    return (dx / l, dy / l)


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


def bone(ctx, P, Q, w, a):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*P); ctx.line_to(*Q); ctx.set_source_rgba(*CE, 0.22 * a); ctx.set_line_width(w * 3); ctx.stroke()
    ctx.move_to(*P); ctx.line_to(*Q); ctx.set_source_rgba(*CE, 0.92 * a); ctx.set_line_width(w); ctx.stroke()


def joint(ctx, P, r, a):
    ctx.new_path(); ctx.arc(P[0], P[1], r, 0, 6.283); ctx.set_source_rgba(*WH, 0.85 * a); ctx.fill()


def hip_arc(ctx, H, a0, a1, col, a, lab):
    if a <= 0: return
    ctx.new_path(); ctx.arc(H[0], H[1], 62, min(a0, a1), max(a0, a1))
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(4); ctx.set_dash([8, 7]); ctx.stroke(); ctx.set_dash([])
    m = (a0 + a1) / 2
    text(ctx, lab, H[0] + math.cos(m) * 104, H[1] + math.sin(m) * 104 + 10, F_MONO, 26, col, a, align="center", bold=True)


def curl_fig(ctx, x, y, s, mode, ph, a, col, hm=0.8, t=0.0, angle=False, stretch=0.0):
    """curl femoral de perfil. mode 'seated' (cadera ~90°) o 'prone' (acostado). ph 0 = rodilla extendida, 1 = flexionada"""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    H = (0, 0); K = (220, 0)
    if mode == "seated":
        S = (-34, -250); head = (-44, -312)
        th = math.radians(8 + 82 * ph)                 # de casi horizontal (adelante) a vertical (abajo)
        A = add(K, (math.cos(th), math.sin(th)), 205)
        n = (0, 1)                                     # parte posterior del muslo = abajo
        # asiento y respaldo
        rrect(ctx, -70, 34, 300, 26, 10); ctx.set_source_rgba(*col, 0.14 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
        rrect(ctx, -104, -270, 26, 300, 10); ctx.set_source_rgba(*col, 0.14 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
        ctx.move_to(80, 60); ctx.line_to(80, 190); ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(5); ctx.stroke()
        # rodillo sobre el muslo
        ctx.new_path(); ctx.arc(170, -40, 20, 0, 6.283); ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
        isch = (-6, 26)
    else:
        S = (-270, -12); head = (-334, -26)
        th = math.radians(-6 - 84 * ph)                # de casi horizontal (atrás) a vertical (arriba)
        A = add(K, (math.cos(th), math.sin(th)), 205)
        n = (0, -1)                                    # parte posterior del muslo = arriba
        rrect(ctx, -330, 34, 500, 26, 10); ctx.set_source_rgba(*col, 0.14 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
        for xx in (-280, 120):
            ctx.move_to(xx, 60); ctx.line_to(xx, 190); ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(5); ctx.stroke()
        isch = (-30, -14)
    # tronco
    ctx.move_to(*S); ctx.line_to(*H); ctx.set_source_rgba(*CE, 0.28 * a); ctx.set_line_width(56); ctx.stroke()
    ctx.move_to(*S); ctx.line_to(*H); ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(11); ctx.stroke()
    # isquiotibiales: del isquion a detrás de la rodilla (más largo si la cadera está doblada)
    ku = unit(H, K)
    p1 = add(add(K, ku, -6), n, 10)
    muscle(ctx, isch, p1, n, 34 + 6 * hm, HM, hm, a, 0.45, 4)
    if hm > 0.5:
        for j in range(3):
            f = (t * 0.9 + j / 3) % 1
            c = add(add(isch, (p1[0] - isch[0], p1[1] - isch[1]), 0.12 + 0.76 * f), n, 18)
            ctx.new_path(); ctx.arc(c[0], c[1], 5, 0, 6.283); ctx.set_source_rgba(*WH, 0.75 * a * math.sin(math.pi * f)); ctx.fill()
    if stretch > 0:
        for P, dr in ((isch, -1), (p1, 1)):
            q = add(add(P, ku, 34 * dr), n, 70)
            ctx.move_to(*add(q, ku, -22 * dr)); ctx.line_to(*q)
            ctx.line_to(*add(add(q, ku, -12 * dr), n, -9)); ctx.move_to(*q); ctx.line_to(*add(add(q, ku, -12 * dr), n, 9))
            ctx.set_source_rgba(*HM, stretch * a); ctx.set_line_width(5); ctx.stroke()
    bone(ctx, H, K, 14, a); bone(ctx, K, A, 12, a)
    # rodillo del tobillo
    ctx.new_path(); ctx.arc(A[0] + (-18 if mode == "seated" else 0), A[1] + (0 if mode == "seated" else -18), 24, 0, 6.283)
    ctx.set_source_rgba(*col, 0.2 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    joint(ctx, H, 17, a); joint(ctx, K, 13, a)
    ctx.new_path(); ctx.arc(head[0], head[1], 40, 0, 6.283); ctx.set_source_rgba(*CE, 0.06 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(3.5); ctx.stroke()
    if angle:
        if mode == "seated": hip_arc(ctx, H, -math.pi / 2 - 0.13, 0, col, angle, "90°")
        else: hip_arc(ctx, H, math.pi + 0.05, math.pi * 2 - 0.05, col, angle, "~30°")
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


def legs_front(ctx, k, t):
    """dos piernas de frente: izquierda = sentado, derecha = acostado"""
    leg(ctx, 420, 470, 0.62, k, SE, 0.10 + 0.08 * rep(t))
    leg(ctx, 660, 470, 0.62, k, PR, 0.10 + 0.08 * rep(t + 1.2))
    text(ctx, "SENTADO", 420, 880, F_BIG, 46, SE, k, align="center")
    text(ctx, "ACOSTADO", 660, 880, F_BIG, 46, PR, k, align="center")


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        curl_fig(ctx, 215, 730, 0.70, "seated", rep(t), k, SE, 0.9, t)
        curl_fig(ctx, 740, 760, 0.44, "prone", rep(t + 0.8), ease((u - 0.15) / 0.4), PR, 0.9, t)
        text(ctx, "SENTADO", 290, 935, F_BIG, 58, SE, k, align="center")
        text(ctx, "ACOSTADO", 760, 935, F_BIG, 58, PR, ease((u - 0.15) / 0.4), align="center")
        pop(ctx, "VS", 560, 560, 90, AM, easeb((u - 0.4) / 0.5))
        pop(ctx, "¿CUÁL CRECIÓ MÁS?", 540, 1035, 76, AM, easeb((u - lt(0) - 2.8) / 0.5))
    elif i == 1:
        legs_front(ctx, k, t)
        ks = [ease((u - lt(1) - x) / 0.5) for x in (1.0, 2.6, 3.9, 5.4)]
        chip(ctx, 260, 960, "20 ADULTOS", CY, ks[0]); chip(ctx, 540, 960, "12 SEMANAS", CY, ks[1])
        chip(ctx, 820, 960, "5 × 10", AM, ks[2])
        text(ctx, "70 % DE 1RM · 2 DÍAS POR SEMANA", 540, 1070, F_MONO, 28, AM, ks[3], align="center", bold=True)
    elif i == 2:
        kv1 = ease((u - lt(2) - 1.8) / 1.2); kv2 = ease((u - lt(2) - 4.6) / 1.0)
        bar(ctx, 250, 960, 220, 390, 14 * kv1, 14, SE, k, f"+{14 * kv1:.0f} %" if kv1 > 0.08 else "", "SENTADO", 80)
        bar(ctx, 610, 960, 220, 390, 9 * kv2, 14, PR, k, f"+{9 * kv2:.0f} %" if kv2 > 0.12 else "", "ACOSTADO", 80)
    elif i == 3:
        k1 = ease((u - lt(3) - 2.2) / 0.9); k2 = ease((u - lt(3) - 4.0) / 0.9)
        curl_fig(ctx, 470, 640, 0.48, "seated", rep(t), 0.6 * k, SE, 1.0, t)
        hbar(ctx, 790, 14.4 / 16, SE, k1, "SENTADO", "+14,4 %")
        hbar(ctx, 930, 6.5 / 16, PR, k2, "ACOSTADO", "+6,5 %")
    elif i == 4:
        kb = ease((u - lt(4) - 1.2) / 0.6)
        curl_fig(ctx, 215, 720, 0.66, "seated", 0.6, k, SE, 1.0, t, angle=kb, stretch=kb)
        curl_fig(ctx, 750, 760, 0.44, "prone", 0.6, k, PR, 0.5, t, angle=kb)
        k3 = easeb((u - lt(4) - 2.6) / 0.5)
        text(ctx, "CADERA DOBLADA", 290, 940, F_MONO, 30, SE, kb, align="center", bold=True)
        text(ctx, "CADERA ESTIRADA", 770, 940, F_MONO, 30, PR, kb, align="center", bold=True)
        pop(ctx, "FEMORAL MÁS ESTIRADO", 540, 1035, 70, HM, k3)
    elif i == 5:
        c1 = ease((u - lt(5) - 0.6) / 0.5); c2 = ease((u - lt(5) - 2.4) / 0.5); c3 = ease((u - lt(5) - 5.6) / 0.5)
        card(ctx, 140, 480, 800, 150, SE, c1, "1 ESTUDIO · 20 PERSONAS", "SIN EXPERIENCIA · UNA PIERNA DE CADA LADO")
        card(ctx, 140, 660, 800, 150, CY, c2, "METAANÁLISIS · 12 ESTUDIOS", "MÚSCULO MÁS ESTIRADO VS. MÁS CORTO")
        pop(ctx, "CRECIMIENTO PARECIDO", 540, 920, 70, AM, easeb((u - lt(5) - 5.6) / 0.5), sub="EN GENERAL")
    elif i == 6:
        c1 = ease((u - lt(6) - 0.9) / 0.5); c2 = ease((u - lt(6) - 3.6) / 0.5); c3 = ease((u - lt(6) - 5.4) / 0.5)
        card(ctx, 140, 470, 800, 150, SE, c1, "¿LAS DOS MÁQUINAS?", "ELIGE EL CURL SENTADO")
        card(ctx, 140, 650, 800, 150, PR, c2, "¿SOLO LA ACOSTADA?", "ÚSALA IGUAL: TAMBIÉN CRECIÓ (+9 %)")
        card(ctx, 140, 830, 800, 150, HM, c3, "CADERA DOBLADA", "= FEMORAL MÁS ESTIRADO")
    elif i == 7:
        curl_fig(ctx, 470, 740, 0.78, "seated", rep(t), k, SE, 0.9, t)
        pop(ctx, "SÍGUEME", 540, 1010, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    S1 = "Maeo et al., Med Sci Sports Exerc 2021 · doi:10.1249/MSS.0000000000002523"
    if i == 0:
        pill(ctx, "UNA PIERNA DE CADA LADO", W / 2, 214, SE, k, 30)
        title(ctx, "CURL FEMORAL: SENTADO O ACOSTADO", WH, 380, 80, k)
    elif i == 1:
        pill(ctx, "ENSAYO · MISMA PERSONA, DOS PIERNAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "CADA PIERNA, SU MÁQUINA", WH, 380, 86, k)
        src(ctx, S1, k, 1130)
    elif i == 2:
        pill(ctx, "VOLUMEN POR RESONANCIA · 12 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "ISQUIOTIBIALES COMPLETOS", WH, 380, 86, k)
        note(ctx, "AUMENTO DEL VOLUMEN MUSCULAR (MEDIA DEL GRUPO)", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 3:
        pill(ctx, "MÚSCULO POR MÚSCULO", W / 2, 214, HM, k, 30, filled=True)
        title(ctx, "BÍCEPS FEMORAL · CABEZA LARGA", WH, 380, 80, k)
        note(ctx, "CABEZA CORTA (SOLO CRUZA LA RODILLA): +10 % VS. +9 %", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 4:
        pill(ctx, "LA EXPLICACIÓN", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "LA CADERA CAMBIA EL ESTIRAMIENTO", WH, 380, 78, k)
        note(ctx, "ESQUEMA · EL FEMORAL CRUZA CADERA Y RODILLA", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 5:
        pill(ctx, "OJO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "UN ESTUDIO NO ES LA ÚLTIMA PALABRA", WH, 380, 76, k)
        src(ctx, "Varovic et al., Int J Sports Med 2025 · doi:10.1055/a-2615-4935", k, 1110)
    elif i == 6:
        pill(ctx, "EN TU RUTINA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "QUÉ ELEGIR", WH, 380, 90, k)
        note(ctx, "PERSONAS SIN EXPERIENCIA: TÓMALO COMO GUÍA", k, 1062)
        src(ctx, S1, k, 1100)
    elif i == 7:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 80 · CURL FEMORAL")
