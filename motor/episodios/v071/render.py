"""v071 · ¿Cuánta proteína al día necesitas de verdad para ganar músculo? (mínimo general 0,8 g/kg, metaanálisis de
49 ensayos: +0,3 kg de masa magra, meseta ≈1,6 g/kg, margen hasta 2,2 g/kg, ejemplo de 70 kg, entrenar pesa más,
cómo calcularlo) · serie PROTEÍNA AL DÍA · paleta verde bosque noche + salmón proteína + menta músculo + celeste + ámbar
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.56, 0.44)   # salmón (proteína)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.022, 0.078, 0.045], [0.005, 0.020, 0.012])
from engine_ext import *
CY = ACC
SA = ACC
MI = (0.42, 1.0, 0.68)    # menta (músculo)
CE = (0.45, 0.80, 1.0)    # celeste
NO = (1.0, 0.40, 0.45)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def pop(ctx, s, x, y, size, col, k, sub=None, subcol=WH):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    text(ctx, s, 0, 0, F_BIG, size, col, 1, align="center")
    if sub: text(ctx, sub, 0, 56, F_MONO, 30, subcol, 1, align="center", bold=True)
    ctx.restore()


# ------------------------------------------------------------------ módulos del episodio
def amino_chain(ctx, x0, x1, y, t, a, n=11, amp=40, col=SA, fold=0.0):
    """cadena de aminoácidos (esferas unidas) que ondula; fold>0 la enrolla en hélice"""
    if a <= 0: return
    pts = []
    for j in range(n):
        f = j / (n - 1)
        x = x0 + (x1 - x0) * f
        yy = y + amp * math.sin(f * 6.0 + t * 2.2) * (1 - fold)
        if fold > 0:
            ang = f * 6.283 * 2 + t * 1.5
            x = x * (1 - fold) + (540 + 150 * math.cos(ang)) * fold
            yy = yy * (1 - fold) + (y + (f - 0.5) * 260 + 30 * math.sin(ang)) * fold
        pts.append((x, yy))
    ctx.new_path()
    for j, p in enumerate(pts): (ctx.move_to if j == 0 else ctx.line_to)(*p)
    ctx.set_source_rgba(*WH, 0.45 * a); ctx.set_line_width(5); ctx.stroke()
    for j, (x, yy) in enumerate(pts):
        r = 22 + 6 * (j % 3 == 0)
        c = (SA, MI, CE)[j % 3]
        ctx.new_path(); ctx.arc(x, yy, r, 0, 6.283)
        ctx.set_source_rgba(*c, 0.22 * a); ctx.fill_preserve(); ctx.set_source_rgba(*c, 0.95 * a); ctx.set_line_width(4); ctx.stroke()


def ruler(ctx, x0, x1, y, a, vmax=2.6, marks=(0, 0.8, 1.6, 2.4)):
    """regla horizontal de g/kg/día; devuelve una función valor → x"""
    fx = lambda v: x0 + (x1 - x0) * v / vmax
    if a <= 0: return fx
    rrect(ctx, x0, y - 14, x1 - x0, 28, 14); ctx.set_source_rgba(*WH, 0.06 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*WH, 0.45 * a); ctx.set_line_width(3); ctx.stroke()
    for k in range(int(vmax * 10) + 1):
        v = k / 10; x = fx(v); big_t = (k % 4 == 0)
        ctx.move_to(x, y + 18); ctx.line_to(x, y + (40 if big_t else 28))
        ctx.set_source_rgba(*WH, (0.7 if big_t else 0.3) * a); ctx.set_line_width(2); ctx.stroke()
    for v in marks:
        text(ctx, ("%.1f" % v).replace(".", ","), fx(v), y + 80, F_MONO, 28, MU, a, align="center", bold=True)
    text(ctx, "G/KG/DÍA", x1, y + 124, F_MONO, 22, MU, a, align="right")
    return fx


def marker(ctx, x, y, col, a, label, up=True, size=30):
    if a <= 0: return
    dy = -1 if up else 1
    ctx.move_to(x, y + dy * 20); ctx.line_to(x - 18, y + dy * 52); ctx.line_to(x + 18, y + dy * 52); ctx.close_path()
    ctx.set_source_rgba(*col, a); ctx.fill()
    text(ctx, label, x, y + dy * (78 if up else 100), F_MONO, size, col, a, align="center", bold=True)


def flex_arm(ctx, cx, cy, s, a, col=MI, pump=0.0):
    """brazo flexionado de perfil (hombro a la izquierda); pump agranda el bíceps"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    b = 1 + 0.18 * pump
    ctx.move_to(-170, 40)                                   # hombro
    ctx.curve_to(-120, -10, -40, -70 * b, 30, -50 * b)       # bíceps arriba
    ctx.curve_to(70, -40, 90, -80, 100, -150)               # antebrazo sube
    ctx.line_to(140, -170); ctx.line_to(160, -130)          # puño
    ctx.curve_to(140, -60, 120, 30, 60, 60)                  # antebrazo abajo
    ctx.curve_to(0, 80, -100, 90, -170, 90); ctx.close_path()
    ctx.set_source_rgba(*col, 0.08 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(5 / s); ctx.stroke()
    for j in range(3):
        yy = 20 - j * 22
        ctx.move_to(-130, yy + 30); ctx.curve_to(-80, yy - 20 * b, -10, yy - 30 * b, 30, yy - 10)
        ctx.set_source_rgba(*col, 0.3 * a); ctx.set_line_width(2.5 / s); ctx.stroke()
    ctx.restore()


def plate(ctx, cx, cy, r, a, f=1.0, col=SA):
    """plato visto desde arriba con una porción (f = cuánto se llena)"""
    if a <= 0: return
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283); ctx.set_source_rgba(*WH, 0.06 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*WH, 0.6 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, cy, r * 0.72, 0, 6.283); ctx.set_source_rgba(*WH, 0.25 * a); ctx.set_line_width(2); ctx.stroke()
    if f > 0:
        ctx.move_to(cx, cy); ctx.arc(cx, cy, r * 0.62, -math.pi / 2, -math.pi / 2 + 6.283 * 0.33 * clamp(f)); ctx.close_path()
        ctx.set_source_rgba(*col, 0.35 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(3); ctx.stroke()


def scale_icon(ctx, cx, cy, a, label="70 KG", col=CE):
    """báscula de baño con lectura"""
    if a <= 0: return
    rrect(ctx, cx - 130, cy - 110, 260, 220, 40); ctx.set_source_rgba(*col, 0.10 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, cx - 80, cy - 80, 160, 64, 12); ctx.set_source_rgba(0, 0, 0, 0.4 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.7 * a); ctx.set_line_width(2); ctx.stroke()
    text(ctx, label, cx, cy - 33, F_MONO, 34, WH, a, align="center", bold=True)
    for sx in (-55, 55):
        rrect(ctx, cx + sx - 32, cy + 10, 64, 80, 28); ctx.set_source_rgba(*col, 0.35 * a); ctx.fill()


def plateau(x):   # ESQUEMA: dos fases (sube hasta ≈1,6 y luego se aplana) — eje x 0,4–2,6 g/kg
    v = 0.4 + 2.2 * x
    return 0.08 + (0.78 * (v - 0.4) / 1.22 if v < 1.62 else 0.78 + 0.01 * (v - 1.62))


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        amino_chain(ctx, 170, 910, 540, t, k)
        flex_arm(ctx, 560, 790, 0.75, ease((u - 0.6) / 0.5), pump=0.5 + 0.5 * math.sin(t * 3))
        pop(ctx, "¿CUÁNTOS GRAMOS?", 540, 1040, 84, AM, easeb((u - 1.3) / 0.5))
    elif i == 1:
        fx = ruler(ctx, 170, 910, 720, k)
        km = ease((u - lt(1) - 2.0) / 0.5)
        marker(ctx, fx(0.83), 706, CE, km, "≈0,8", up=True, size=40)
        kb = ease((u - lt(1) - 4.5) / 0.6)
        if kb > 0:
            rrect(ctx, 170, 820 + 40, 740, 96, 24)
            ctx.set_source_rgba(*CE, 0.08 * kb); ctx.fill_preserve(); ctx.set_source_rgba(*CE, 0.8 * kb); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "MÍNIMO GENERAL · NO PARA GANAR MÚSCULO", 540, 920, F_MONO, 26, WH, kb, align="center", bold=True)
        plate(ctx, 540, 530, 70, ease((u - 0.3) / 0.5), f=0.6 + 0.4 * math.sin(t))
    elif i == 2:
        kd = ease((u - 0.1) / 0.5)
        n = int(49 * clamp((u - 0.2) / 2.2))
        for j in range(49):
            if j >= n: break
            r, c = divmod(j, 7)
            x = 300 + c * 80; y = 465 + r * 52
            ctx.new_path(); ctx.arc(x, y, 18, 0, 6.283)
            ctx.set_source_rgba(*SA, 0.25 * kd); ctx.fill_preserve(); ctx.set_source_rgba(*SA, 0.9 * kd); ctx.set_line_width(3); ctx.stroke()
        pop(ctx, "+0,3 KG", 540, 960, 118, AM, easeb((u - lt(2) - 5.0) / 0.5), "MASA MAGRA EXTRA")
    elif i == 3:
        kc = ease((u - 0.1) / 0.5)
        p = clamp((u - 0.3) / 3.0)
        line_chart(ctx, 200, 480, 680, 380, [(plateau, MI, p, True)],
                   [((0.8 - 0.4) / 2.2, "0,8"), ((1.6 - 0.4) / 2.2, "1,6"), ((2.4 - 0.4) / 2.2, "2,4")], "G/KG/DÍA", "MÚSCULO GANADO", kc)
        kb = ease((u - lt(3) - 2.4) / 0.5)
        if kb > 0:
            xb = 200 + 680 * (1.62 - 0.4) / 2.2
            for yy in range(480, 860, 24):
                ctx.move_to(xb, yy); ctx.line_to(xb, yy + 12)
            ctx.set_source_rgba(*AM, kb); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "SE ESTANCA", xb + 140, 440, F_MONO, 30, AM, kb, align="center", bold=True)
    elif i == 4:
        fx = ruler(ctx, 170, 910, 820, k)
        kz = ease((u - lt(4) - 2.6) / 0.8)
        if kz > 0:
            xa, xb = fx(1.6), fx(1.6 + 0.6 * kz)
            rrect(ctx, xa, 800, xb - xa, 40, 12); ctx.set_source_rgba(*MI, 0.55 * kz); ctx.fill()
        marker(ctx, fx(1.6), 806, MI, ease((u - 0.4) / 0.5), "1,6", up=True, size=34)
        marker(ctx, fx(2.2), 806, AM, ease((u - lt(4) - 3.4) / 0.5), "2,2", up=True, size=34)
        # personas distintas: siluetas de tamaños variados
        kp = ease((u - 0.2) / 0.6)
        for j, (x, s, c) in enumerate([(260, 0.8, CE), (400, 1.05, SA), (540, 0.9, MI), (680, 1.15, CE), (820, 0.85, SA)]):
            bob = 4 * math.sin(t * 2 + j)
            base = 640 + bob
            ctx.new_path(); ctx.arc(x, base - 150 * s, 20 * s, 0, 6.283); ctx.set_source_rgba(*c, kp); ctx.fill()
            rrect(ctx, x - 30 * s, base - 122 * s, 60 * s, 122 * s, 22 * s)
            ctx.set_source_rgba(*c, 0.25 * kp); ctx.fill_preserve(); ctx.set_source_rgba(*c, kp); ctx.set_line_width(3); ctx.stroke()
    elif i == 5:
        ks = ease((u - 0.1) / 0.5)
        scale_icon(ctx, 300, 640, ks)
        k1 = ease((u - lt(5) - 1.6) / 0.5)
        k2 = ease((u - lt(5) - 3.0) / 0.5)
        text(ctx, "× 1,6 =", 560, 590, F_MONO, 38, MU, k1, align="center", bold=True)
        pop(ctx, "112 G", 790, 610, 92, MI, easeb((u - lt(5) - 1.9) / 0.5))
        text(ctx, "× 2,2 =", 560, 760, F_MONO, 38, MU, k2, align="center", bold=True)
        pop(ctx, "154 G", 790, 780, 92, AM, easeb((u - lt(5) - 3.3) / 0.5))
        kb = ease((u - lt(5) - 4.2) / 0.5)
        text(ctx, "AL DÍA, EN TOTAL", 540, 940, F_MONO, 32, WH, kb, align="center", bold=True)
    elif i == 6:
        kk = ease((u - 0.1) / 0.5)
        base = 850; bw = 190
        # barra 1: solo pesas
        g1 = ease(clamp((u - 0.4) / 1.2))
        h1 = 300 * (1.1 / 1.4) * g1
        rrect(ctx, 260, base - h1, bw, h1, 14); ctx.set_source_rgba(*MI, 0.25 * kk); ctx.fill_preserve()
        ctx.set_source_rgba(*MI, 0.95 * kk); ctx.set_line_width(3); ctx.stroke()
        text(ctx, "≈ +1,1 KG", 260 + bw / 2, base - h1 - 24, F_MONO, 32, MI, kk * g1, align="center", bold=True)
        text(ctx, "SOLO PESAS", 260 + bw / 2, base + 46, F_MONO, 26, WH, kk, align="center", bold=True)
        # barra 2: pesas + proteína (apilada)
        g2 = ease(clamp((u - lt(6) - 2.6) / 1.0))
        rrect(ctx, 630, base - h1, bw, h1, 14); ctx.set_source_rgba(*MI, 0.25 * kk); ctx.fill_preserve()
        ctx.set_source_rgba(*MI, 0.95 * kk); ctx.set_line_width(3); ctx.stroke()
        h2 = 300 * (0.3 / 1.4) * g2
        if h2 > 1:
            rrect(ctx, 630, base - h1 - h2 - 6, bw, h2, 12); ctx.set_source_rgba(*SA, 0.4); ctx.fill_preserve()
            ctx.set_source_rgba(*SA, 1); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "+0,3", 630 + bw / 2, base - h1 - h2 - 30, F_MONO, 32, SA, g2, align="center", bold=True)
        text(ctx, "+ PROTEÍNA", 630 + bw / 2, base + 46, F_MONO, 26, WH, kk, align="center", bold=True)
        pop(ctx, "ENTRENAR PESA MÁS", 540, 1010, 66, AM, easeb((u - lt(6) - 4.4) / 0.5))
    elif i == 7:
        kc = ease((u - 0.1) / 0.5)
        if kc > 0:
            rrect(ctx, 170, 470, 740, 140, 30)
            ctx.set_source_rgba(*AM, 0.10 * kc); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 0.9 * kc); ctx.set_line_width(4); ctx.stroke()
            text(ctx, "TU PESO × 1,6", 540, 568, F_BIG, 84, WH, kc, align="center")
        for j in range(4):
            kj = easeb((u - lt(7) - 2.4 - j * 0.3) / 0.5)
            plate(ctx, 255 + j * 190, 790, 74, kj, f=1.0, col=(SA, MI, CE, SA)[j])
        kl = ease((u - lt(7) - 3.6) / 0.5)
        text(ctx, "3–4 COMIDAS AL DÍA", 540, 950, F_MONO, 32, WH, kl, align="center", bold=True)
    elif i == 8:
        amino_chain(ctx, 170, 910, 640, t, k)
        pop(ctx, "SÍGUEME", 540, 1000, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "ESTUDIO EXPLICADO", W / 2, 214, SA, k, 30)
        title(ctx, "PROTEÍNA PARA GANAR MÚSCULO", WH, 380, 86, k)
    elif i == 1:
        pill(ctx, "LO BÁSICO", W / 2, 214, CE, k, 30, filled=True)
        title(ctx, "LA RECOMENDACIÓN GENERAL", WH, 380, 86, k)
        note(ctx, "0,83 G/KG/DÍA: NIVEL SEGURO PARA ADULTOS (OMS/FAO/UNU) Y REFERENCIA DE EFSA", k, 1072)
        src(ctx, "WHO/FAO/UNU, Tech Rep Ser 935 (2007) · EFSA, EFSA Journal 2012 · doi:10.2903/j.efsa.2012.2557", k, 1110)
    elif i == 2:
        pill(ctx, "METAANÁLISIS", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "49 ENSAYOS CON PESAS", WH, 380, 90, k)
        note(ctx, "1.863 PERSONAS · ≥6 SEMANAS · +0,30 KG DE MASA LIBRE DE GRASA CON MÁS PROTEÍNA", k, 1072)
        src(ctx, "Morton et al., Br J Sports Med 2018 · doi:10.1136/bjsports-2017-097608", k, 1110)
    elif i == 3:
        pill(ctx, "EL PUNTO DE QUIEBRE", W / 2, 214, MI, k, 30, filled=True)
        title(ctx, "MÁS NO SIEMPRE SUMA", WH, 380, 90, k)
        note(ctx, "ESQUEMA · SIN MÁS GANANCIA SOBRE ≈1,62 G/KG/DÍA (IC 95 %: 1,03–2,20)", k, 1072)
        src(ctx, "Morton et al., Br J Sports Med 2018", k, 1110)
    elif i == 4:
        pill(ctx, "MARGEN DE SEGURIDAD", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "CADA CUERPO ES DISTINTO", WH, 380, 88, k)
        note(ctx, "LOS AUTORES: ≈2,2 G/KG/DÍA PARA MAXIMIZAR · ISSN: 1,4–2,0 G/KG/DÍA BASTA A LA MAYORÍA", k, 1072)
        src(ctx, "Morton et al. 2018 · Jäger et al., J Int Soc Sports Nutr 2017 · doi:10.1186/s12970-017-0177-8", k, 1110)
    elif i == 5:
        pill(ctx, "EJEMPLO", W / 2, 214, CE, k, 30, filled=True)
        title(ctx, "SI PESAS 70 KILOS", WH, 380, 90, k)
        note(ctx, "CÁLCULO: 70 × 1,6 = 112 G · 70 × 2,2 = 154 G · PROTEÍNA TOTAL DEL DÍA (COMIDA + SUPLEMENTOS)", k, 1072)
        src(ctx, "Basado en Morton et al., Br J Sports Med 2018", k, 1110)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, NO, k, 32, filled=True)
        title(ctx, "LA PROTEÍNA ES UN EXTRA", WH, 380, 88, k)
        note(ctx, "MISMO METAANÁLISIS · SOLO PESAS: ≈+1,1 KG DE MASA MAGRA (PROMEDIO) · PROTEÍNA: +0,3 KG", k, 1072)
        src(ctx, "Morton et al., Br J Sports Med 2018 · barras: esquema a escala", k, 1110)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, MI, k, 30, filled=True)
        title(ctx, "CALCULA TU NÚMERO", WH, 380, 90, k)
        note(ctx, "REPARTE EN TOMAS CADA 3–4 H (ISSN) · CON ENFERMEDAD RENAL, CONSULTA ANTES A TU MÉDICO", k, 1072)
        src(ctx, "Jäger et al., J Int Soc Sports Nutr 2017", k, 1110)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 71 · PROTEÍNA")
