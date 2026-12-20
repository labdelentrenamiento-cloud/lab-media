"""v073 · ¿Elevaciones de talón de pie o sentado? (Kinoshita et al. 2023, Front Physiol: 14 adultos sin
entrenamiento, una pierna de pie/rodilla estirada y otra sentada/rodilla a 90°, 70 % 1RM, 5×10, 2/sem, 12 semanas,
volumen por resonancia: gastrocnemio lateral 12,4 % vs 1,7 %, medial 9,2 % vs 0,6 %, sóleo 2,1 % vs 2,9 % (similar);
mecanismo: el gemelo cruza la rodilla y con ella flexionada se acorta y se activa menos (Cresswell 1995);
matiz: metaanálisis 2025 (Varovic) sin diferencias claras por longitud muscular en general) · serie PANTORRILLA ·
paleta verde abismo + coral + menta + oro
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.50, 0.40)   # coral


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.020, 0.075, 0.080], [0.004, 0.016, 0.022])
from engine_ext import *
CY = ACC
CO = ACC                   # coral: gemelo (gastrocnemio)
MN = (0.42, 1.0, 0.76)     # menta: sóleo
CE = (0.58, 0.82, 1.0)     # celeste: huesos / estructura
NO = (1.0, 0.36, 0.42)
TH = 220   # largo del muslo dibujado


def floor_y(ky, s):
    return ky + 342 * s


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
def _belly(ctx, p0, p1, bulge, peak, side=1):
    """músculo fusiforme entre p0 y p1; abultado hacia el lado 'side' (normal izquierda = +1)"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * side, dx / L * side
    pts_out, pts_in = [], []
    for j in range(21):
        f = j / 20
        w = bulge * (math.sin(math.pi * min(1, f / (2 * peak)) if f < peak else math.sin(math.pi * (0.5 + 0.5 * (f - peak) / (1 - peak))))) if 0 < f < 1 else 0
        w = max(0.0, w)
        x = p0[0] + dx * f; y = p0[1] + dy * f
        pts_out.append((x + nx * w, y + ny * w)); pts_in.append((x - nx * w * 0.18, y - ny * w * 0.18))
    ctx.move_to(*pts_out[0])
    for p in pts_out[1:]: ctx.line_to(*p)
    for p in reversed(pts_in): ctx.line_to(*p)
    ctx.close_path()


def calf_leg(ctx, kx, ky, s, theta, a, t=0.0, lift=0.0, gas=1.0, sol=1.0, gas_col=CO, sol_col=MN,
             seat=False, pad=False):
    """pierna de perfil (mira a la derecha). (kx,ky)=rodilla. theta: 0 = muslo vertical (de pie), 1 = muslo
    horizontal (sentado, rodilla a 90°). lift: elevación del talón 0–1. gas/sol: brillo (activación) de cada músculo."""
    if a <= 0: return
    ctx.save(); ctx.translate(kx, ky); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    h = 34 * lift
    ctx.translate(0, -h)
    th = theta * math.pi / 2
    dx, dy = -math.sin(th), -math.cos(th)            # dirección del muslo (rodilla → cadera)
    px, py = dy, -dx                                 # cara posterior del muslo
    hip = (dx * TH, dy * TH)
    ank = (0, 300)
    # asiento / apoyo de máquina
    if seat:
        rrect(ctx, -330, 48, 300, 40, 12); ctx.set_source_rgba(*MU, 0.25 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    # muslo (contorno)
    tw = 62
    ctx.move_to(hip[0] + px * tw, hip[1] + py * tw); ctx.line_to(px * 52, py * 52)
    ctx.move_to(hip[0] - px * tw, hip[1] - py * tw); ctx.line_to(-px * 48, -py * 48)
    ctx.set_source_rgba(*CE, 0.45 * a); ctx.set_line_width(4); ctx.stroke()
    # huesos
    ctx.move_to(*hip); ctx.line_to(0, 0); ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(13); ctx.stroke()
    ctx.move_to(0, 0); ctx.line_to(*ank); ctx.set_line_width(12); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 0, 20, 0, 6.283); ctx.set_source_rgba(*CE, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, a); ctx.set_line_width(4); ctx.stroke()
    # pie: el antepié queda en el suelo, el talón sube
    floor = 340 + h
    toe = (128, floor)
    ang = math.atan2(floor - 300, 128) - math.atan2(40 * 1.0, 128) * 0 - 0.0
    ang = math.asin(clamp((floor - 330) / 128, -1, 1)) * 0.9
    ca, sa = math.cos(ang), math.sin(ang)
    heel = (ank[0] - 44 * ca, ank[1] + 26 - 44 * sa + 10)
    ctx.move_to(*heel); ctx.line_to(ank[0] + 10, ank[1] + 6); ctx.line_to(*toe)
    ctx.set_source_rgba(*CE, 0.85 * a); ctx.set_line_width(12); ctx.stroke()
    # sóleo (debajo de la rodilla, más profundo)
    if sol > 0:
        _belly(ctx, (-14, 60), (-22, 262), 42, 0.6, side=1)
        ctx.set_source_rgba(*sol_col, (0.10 + 0.30 * sol) * a); ctx.fill_preserve()
        ctx.set_source_rgba(*sol_col, (0.35 + 0.6 * sol) * a); ctx.set_line_width(3.5); ctx.stroke()
    # gemelo: nace en el fémur (sobre la rodilla) → se acorta al doblar la rodilla
    o = (dx * 46 + px * 22, dy * 46 + py * 22)
    ins = (-26, 222)
    L = math.hypot(ins[0] - o[0], ins[1] - o[1])
    bul = 62 * (1 + 0.45 * clamp((268 - L) / 70))
    _belly(ctx, o, ins, bul, 0.42, side=1)
    ctx.set_source_rgba(*gas_col, (0.08 + 0.34 * gas) * a); ctx.fill_preserve()
    ctx.set_source_rgba(*gas_col, (0.3 + 0.65 * gas) * a); ctx.set_line_width(4); ctx.stroke()
    if gas > 0.6:   # fibras activas
        for j in range(3):
            f = (t * 0.8 + j / 3) % 1
            x = o[0] + (ins[0] - o[0]) * (0.2 + 0.6 * f) - 22; y = o[1] + (ins[1] - o[1]) * (0.2 + 0.6 * f)
            ctx.new_path(); ctx.arc(x, y, 5, 0, 6.283); ctx.set_source_rgba(*WH, 0.7 * gas * a * math.sin(math.pi * f)); ctx.fill()
    # tendón de Aquiles
    ctx.move_to(-24, 222); ctx.curve_to(-26, 262, -28, 290, heel[0] + 6, heel[1] - 6)
    ctx.set_source_rgba(*WH, 0.75 * a); ctx.set_line_width(5); ctx.stroke()
    # almohadilla de máquina sobre la rodilla
    if pad:
        rrect(ctx, -70, -62, 150, 36, 14); ctx.set_source_rgba(*AM, 0.25 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*AM, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()
    return L


def step_block(ctx, x, y, w, a):
    if a <= 0: return
    rrect(ctx, x, y, w, 26, 6); ctx.set_source_rgba(*MU, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(3); ctx.stroke()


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
    text(ctx, val, x + w / 2, base - max(hh, 6) - 18, F_MONO, 34, WH, k, align="center", bold=True)
    text(ctx, lab, x + w / 2, base + 40, F_MONO, 22, col, k, align="center", bold=True)


def raise_wave(t, speed=1.0):
    return 0.5 - 0.5 * math.cos(t * 2.6 * speed)


def mri(ctx, cx, cy, r, t, a, gas_k=1.0, sol_k=1.0):
    """corte transversal de pantorrilla (esquema): dos cabezas del gemelo + sóleo + tibia/peroné, con barrido"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.set_source_rgba(*CE, 0.06 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*CE, 0.7 * a); ctx.set_line_width(4); ctx.stroke()
    ctx.save(); ctx.scale(1.0, 0.55); ctx.new_path(); ctx.arc(0, r * 0.62, r * 0.66, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*MN, 0.25 * sol_k * a); ctx.fill_preserve(); ctx.set_source_rgba(*MN, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
    for sx in (-1, 1):
        ctx.save(); ctx.translate(sx * r * 0.36, r * 0.56); ctx.scale(0.34, 0.26); ctx.new_path(); ctx.arc(0, 0, r, 0, 6.283); ctx.restore()
        ctx.set_source_rgba(*CO, 0.3 * gas_k * a); ctx.fill_preserve(); ctx.set_source_rgba(*CO, 0.95 * a); ctx.set_line_width(3); ctx.stroke()
    for (bx, by, br) in ((-r * 0.2, -r * 0.42, r * 0.17), (r * 0.42, -r * 0.18, r * 0.09)):
        ctx.new_path(); ctx.arc(bx, by, br, 0, 6.283); ctx.set_source_rgba(*WH, 0.5 * a); ctx.fill()
    sy = -r + (t * 120) % (2 * r)
    hw = math.sqrt(max(0, r * r - sy * sy))
    ctx.move_to(-hw, sy); ctx.line_to(hw, sy); ctx.set_source_rgba(*WH, 0.8 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        w = raise_wave(t)
        step_block(ctx, 210, floor_y(657, 0.85), 200, k)
        calf_leg(ctx, 260, 657, 0.85, 0.0, k, t, lift=w, gas=0.4 + 0.6 * w)
        calf_leg(ctx, 790, 657, 0.85, 1.0, k, t, lift=w, gas=0.15, seat=True, pad=True)
        text(ctx, "DE PIE", 290, 1010, F_MONO, 34, CO, k, align="center", bold=True)
        text(ctx, "SENTADO", 760, 1010, F_MONO, 34, MN, k, align="center", bold=True)
        pop(ctx, "¿CUÁL CRECE?", 700, 540, 76, AM, easeb((u - lt(0) - 2.4) / 0.5))
    elif i == 1:
        n = int(14 * clamp((u - 0.1) / 1.4))
        for j in range(n):
            x = 540 + (j - 6.5) * 52
            ctx.new_path(); ctx.arc(x, 470, 13, 0, 6.283); ctx.set_source_rgba(*CE, 0.9 * k); ctx.fill()
            ctx.move_to(x, 486); ctx.line_to(x, 512); ctx.set_source_rgba(*CE, 0.9 * k); ctx.set_line_width(6); ctx.stroke()
        k1 = ease((u - lt(1) - 2.6) / 0.5); k2 = ease((u - lt(1) - 5.0) / 0.5)
        w = raise_wave(t)
        calf_leg(ctx, 300, 692, 0.78, 0.0, k1, t, lift=w * k1, gas=0.4 + 0.6 * w)
        calf_leg(ctx, 790, 692, 0.78, 1.0, k2, t, lift=w * k2, gas=0.15, seat=True, pad=True)
        text(ctx, "RODILLA ESTIRADA", 320, 1010, F_MONO, 28, CO, k1, align="center", bold=True)
        text(ctx, "RODILLA A 90°", 760, 1010, F_MONO, 28, MN, k2, align="center", bold=True)
    elif i == 2:
        c1 = ease((u - 0.1) / 0.5); c2 = ease((u - 0.5) / 0.5); c3 = ease((u - 0.9) / 0.5)
        card(ctx, 160, 470, 240, 150, CO, c1, "70 % 1RM", "CARGA")
        card(ctx, 420, 470, 240, 150, AM, c2, "5 × 10", "SERIES × REPS")
        card(ctx, 680, 470, 240, 150, MN, c3, "2 × SEM", "12 SEMANAS")
        km = ease((u - lt(2) - 2.4) / 0.5)
        mri(ctx, 540, 830, 150, t, km)
        text(ctx, "RESONANCIA", 790, 830, F_MONO, 26, CE, km, align="left", bold=True)
    elif i == 3:
        kb = ease((u - lt(3) - 0.2) / 1.0); ks = ease((u - lt(3) - 3.0) / 1.0)
        base = 940
        bar(ctx, 170, base, 150, 380, 12.4, 12.4, CO, kb, "+12,4 %", "LATERAL")
        bar(ctx, 340, base, 150, 380, 9.2, 12.4, CO, kb, "+9,2 %", "MEDIAL")
        bar(ctx, 590, base, 150, 380, 1.7, 12.4, MN, ks, "+1,7 %", "LATERAL")
        bar(ctx, 760, base, 150, 380, 0.6, 12.4, MN, ks, "+0,6 %", "MEDIAL")
        text(ctx, "DE PIE", 330, 470, F_BIG, 54, CO, kb, align="center")
        text(ctx, "SENTADO", 750, 470, F_BIG, 54, MN, ks, align="center")
        ctx.move_to(540, 500); ctx.line_to(540, 960); ctx.set_source_rgba(*WH, 0.25 * k); ctx.set_line_width(2); ctx.stroke()
    elif i == 4:
        kl = ease((u - 0.1) / 0.5); kr = ease((u - lt(4) - 1.4) / 0.5)
        calf_leg(ctx, 290, 650, 0.85, 0.0, kl, t, gas=1.0, sol=0.25)
        calf_leg(ctx, 800, 650, 0.85, 1.0, kr, t, gas=0.12, sol=0.25, seat=True)
        ka = ease((u - lt(4) - 2.4) / 0.5)
        text(ctx, "ESTIRADO", 300, 985, F_MONO, 30, CO, kl, align="center", bold=True)
        text(ctx, "ACTIVO", 300, 1022, F_MONO, 30, WH, kl, align="center", bold=True)
        text(ctx, "ACORTADO", 760, 985, F_MONO, 30, NO, ka, align="center", bold=True)
        text(ctx, "TRABAJA MENOS", 760, 1022, F_MONO, 30, WH, ka, align="center", bold=True)
        # flecha: el gemelo cruza la rodilla
        kc = ease((u - lt(4) - 0.9) / 0.5)
        text(ctx, "CRUZA LA RODILLA", 420, 560, F_MONO, 26, AM, kc, align="left", bold=True)
        ctx.move_to(410, 552); ctx.line_to(280, 600); ctx.set_source_rgba(*AM, kc); ctx.set_line_width(4); ctx.stroke()
    elif i == 5:
        kl = ease((u - 0.1) / 0.5)
        calf_leg(ctx, 250, 678, 0.72, 0.0, kl, t, gas=0.12, sol=1.0)
        calf_leg(ctx, 790, 678, 0.72, 1.0, kl, t, gas=0.12, sol=1.0, seat=True)
        kb = ease((u - lt(5) - 2.2) / 0.8)
        base = 1045
        rrect(ctx, 300, base - 60 * kb * 2.1 / 2.9 - 4, 200, 60 * kb * 2.1 / 2.9 + 4, 8)
        ctx.set_source_rgba(*MN, 0.3 * kb); ctx.fill()
        text(ctx, "DE PIE +2,1 %", 400, base - 72 * kb - 10, F_MONO, 30, WH, kb, align="center", bold=True)
        rrect(ctx, 580, base - 60 * kb - 4, 200, 60 * kb + 4, 8); ctx.set_source_rgba(*MN, 0.3 * kb); ctx.fill()
        text(ctx, "SENTADO +2,9 %", 680, base - 72 * kb - 10, F_MONO, 30, WH, kb, align="center", bold=True)
        text(ctx, "SÓLEO", 560, 520, F_BIG, 60, MN, kl, align="center")
    elif i == 6:
        kw = easeb((u - 0.1) / 0.5)
        if kw > 0:
            ctx.save(); ctx.translate(540, 600); ctx.scale(kw, kw)
            ctx.move_to(0, -120); ctx.line_to(130, 100); ctx.line_to(-130, 100); ctx.close_path()
            ctx.set_source_rgba(*AM, 0.15); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 1); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "!", 0, 76, F_BIG, 150, AM, 1, align="center")
            ctx.restore()
        items = [("1 ESTUDIO", 0.9), ("14 PERSONAS", 1.7), ("SIN EXPERIENCIA PREVIA", 2.6)]
        for j, (s, dt) in enumerate(items):
            kk = ease((u - lt(6) - dt) / 0.4)
            text(ctx, "· " + s, 540, 790 + j * 52, F_MONO, 34, WH, kk, align="center", bold=True)
    elif i == 7:
        c1 = ease((u - lt(7) - 0.8) / 0.5); c2 = ease((u - lt(7) - 3.0) / 0.5)
        w = raise_wave(t)
        step_block(ctx, 220, floor_y(596, 0.62), 160, c1)
        calf_leg(ctx, 270, 596, 0.62, 0.0, c1, t, lift=w, gas=0.4 + 0.6 * w, sol=0.5)
        calf_leg(ctx, 790, 596, 0.62, 1.0, c2, t, lift=w, gas=0.12, sol=1.0, seat=True, pad=True)
        card(ctx, 140, 880, 380, 150, CO, c1, "1º DE PIE", "GEMELOS · RODILLA ESTIRADA")
        card(ctx, 560, 880, 380, 150, MN, c2, "+ SENTADO", "PARA EL SÓLEO")
    elif i == 8:
        w = raise_wave(t)
        step_block(ctx, 450, floor_y(586, 0.62), 180, k)
        calf_leg(ctx, 500, 586, 0.62, 0.0, k, t, lift=w, gas=0.4 + 0.6 * w)
        pop(ctx, "SÍGUEME", 540, 990, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "DE PIE VS. SENTADO", W / 2, 214, CO, k, 30)
        title(ctx, "¿CÓMO CRECEN MÁS TUS GEMELOS?", WH, 380, 84, k)
    elif i == 1:
        pill(ctx, "EL ESTUDIO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "UNA PIERNA DE CADA FORMA", WH, 380, 88, k)
        note(ctx, "14 ADULTOS SIN EXPERIENCIA · CADA PERSONA ENTRENÓ UNA PIERNA DE PIE Y LA OTRA SENTADA", k, 1092)
        src(ctx, "Kinoshita et al., Front Physiol 2023 · doi:10.3389/fphys.2023.1272106", k, 1130)
    elif i == 2:
        pill(ctx, "MISMO PLAN", W / 2, 214, MN, k, 30, filled=True)
        title(ctx, "12 SEMANAS IGUALES", WH, 380, 90, k)
        note(ctx, "ESQUEMA · VOLUMEN DE CADA MÚSCULO MEDIDO CON RESONANCIA MAGNÉTICA ANTES Y DESPUÉS", k, 1092)
        src(ctx, "Kinoshita et al., Front Physiol 2023", k, 1130)
    elif i == 3:
        pill(ctx, "RESULTADO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "CRECIMIENTO DEL GEMELO", WH, 380, 88, k)
        note(ctx, "VOLUMEN DEL GASTROCNEMIO · SENTADO: SIN CAMBIO SIGNIFICATIVO", k, 1092)
        src(ctx, "Kinoshita et al., Front Physiol 2023 · doi:10.3389/fphys.2023.1272106", k, 1130)
    elif i == 4:
        pill(ctx, "POR QUÉ", W / 2, 214, CO, k, 30, filled=True)
        title(ctx, "EL GEMELO PASA LA RODILLA", WH, 380, 88, k)
        note(ctx, "ESQUEMA · CON LA RODILLA DOBLADA EL GEMELO SE ACORTA Y SU ACTIVACIÓN (EMG) BAJA", k, 1092)
        src(ctx, "Cresswell et al., Exp Brain Res 1995 · doi:10.1007/BF00240964", k, 1130)
    elif i == 5:
        pill(ctx, "EL OTRO MÚSCULO", W / 2, 214, MN, k, 30, filled=True)
        title(ctx, "EL SÓLEO NO CAMBIÓ LA HISTORIA", WH, 380, 84, k)
        note(ctx, "SÓLEO: CRECIMIENTO PARECIDO EN AMBAS POSICIONES (DIFERENCIA NO SIGNIFICATIVA)", k, 1092)
        src(ctx, "Kinoshita et al., Front Physiol 2023", k, 1130)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "FALTA CONFIRMARLO", WH, 380, 90, k)
        note(ctx, "EN GENERAL, ENTRENAR CON EL MÚSCULO LARGO O CORTO DIO GANANCIAS PARECIDAS", k, 1056)
        note(ctx, "(METAANÁLISIS DE 12 ESTUDIOS) · EL GEMELO SERÍA UN CASO ESPECIAL", k, 1092)
        src(ctx, "Varovic et al., Int J Sports Med 2025 · doi:10.1055/a-2615-4935", k, 1130)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, CO, k, 30, filled=True)
        title(ctx, "TU RUTINA DE PANTORRILLA", WH, 380, 88, k)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 73 · PANTORRILLA")
