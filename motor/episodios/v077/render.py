"""v077 · ¿Bici o correr: cuál cuida más tus huesos? (comparación práctica · serie huesos)
Fuentes verificadas en PubMed:
- Nordengen et al. 2019, Br J Sports Med 53(14):870-8 (doi:10.1136/bjsports-2018-099099): 21 estudios, 1.069.034 personas;
  pedalear se asocia a menor incidencia de ECV (RR 0,84) y mortalidad CV (RR 0,83). Estudios de cohorte.
- Rector et al. 2008, Metabolism 57(2):226-32 (doi:10.1016/j.metabol.2007.09.005): 27 ciclistas vs 16 corredores aficionados,
  hombres 20–59 años; osteopenia de columna o cadera en 63 % vs 19 %.
- Olmedillas et al. 2012, BMC Med 10:168 (doi:10.1186/1741-7015-10-168): revisión de 31 estudios; el ciclismo de ruta no parece
  tener beneficio osteogénico; DMO baja en zonas clave como la columna lumbar.
- Hilkens et al. 2024, Int J Sport Nutr Exerc Metab 34(1):38-47 (doi:10.1123/ijsnem.2023-0080): 36 ciclistas de élite, 18 semanas,
  5 bloques de 5 min de saltos/semana + 15 g de colágeno; DMO del cuello femoral 0,789→0,774 (control) vs 0,803→0,809 (intervención).
- Nagle y Brooks 2011, Sports Health 3(3):235-43 (doi:10.1177/1941738111398857): evidencia preocupante pero inconsistente y de
  calidad limitada, sobre todo transversal.
- OMS 2020 (Bull et al., Br J Sports Med 54(24):1451-62, doi:10.1136/bjsports-2020-102955): fortalecimiento muscular ≥2 días/semana.
Serie BICI VS. CORRER · paleta ciruela noche + hueso hielo + lima (bici) + coral (correr) + rosa (corazón)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.66, 0.90, 1.0)   # hueso hielo (HUD y esqueleto)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.070, 0.035, 0.105], [0.014, 0.008, 0.030])
from engine_ext import *
CY = ACC
BK = (0.72, 1.0, 0.32)    # lima: bici
RN = (1.0, 0.47, 0.36)    # coral: correr
HT = (1.0, 0.36, 0.55)    # rosa: corazón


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
def runner(ctx, cx, cy, s, t, a, col=RN, speed=1.0):
    """corredor de perfil (mira a la derecha); (cx,cy) = cadera; los pies quedan ~cy+180*s"""
    if a <= 0: return
    ph = t * 7.0 * speed
    ctx.save(); ctx.translate(cx, cy - 6 * s * abs(math.sin(ph))); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    hip = (0, 0); neck = (28, -150)

    def limb(base, a1, a2, l1, l2, w, alpha):
        kx = base[0] + l1 * math.sin(a1); ky = base[1] + l1 * math.cos(a1)
        fx = kx + l2 * math.sin(a2); fy = ky + l2 * math.cos(a2)
        ctx.move_to(*base); ctx.line_to(kx, ky); ctx.line_to(fx, fy)
        ctx.set_source_rgba(*col, alpha * a); ctx.set_line_width(w); ctx.stroke()

    for sgn, al in ((-1, 0.45), (1, 1.0)):
        sw = sgn * math.sin(ph)
        limb(hip, 0.75 * sw, 0.75 * sw - 0.55 - 0.45 * max(0, -sw), 92, 96, 16, al)
        limb((neck[0] - 6, neck[1] + 18), -0.9 * sw, -0.9 * sw + 1.5, 62, 58, 12, al)
    ctx.move_to(*hip); ctx.line_to(*neck); ctx.set_source_rgba(*col, a); ctx.set_line_width(18); ctx.stroke()
    ctx.new_path(); ctx.arc(neck[0] + 12, neck[1] - 42, 30, 0, 6.283)
    ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()


def ground(ctx, x0, x1, y, t, a, col, speed=1.0):
    ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(4); ctx.stroke()
    off = (t * 260 * speed) % 80
    x = x1 - off
    while x > x0 + 30:
        fa = clamp((x - x0) / 70) * clamp((x1 - x) / 70)
        ctx.move_to(x, y + 20); ctx.line_to(x - 34, y + 20); ctx.set_source_rgba(*WH, 0.4 * a * fa); ctx.set_line_width(4); ctx.stroke()
        x -= 80


def impacts(ctx, x, y, t, a, col=AM):
    """ondas de impacto en el suelo bajo el pie"""
    if a <= 0: return
    for j in range(3):
        f = (t * 1.6 + j / 3) % 1
        ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.28)
        ctx.new_path(); ctx.arc(0, 0, 20 + f * 90, 0, 6.283)
        ctx.restore()
        ctx.set_source_rgba(*col, a * (1 - f) * 0.9); ctx.set_line_width(4); ctx.stroke()


def cyclist(ctx, cx, cy, s, t, a, col=BK, saddle=0.0):
    """bici de perfil (mira a la derecha) con ciclista; (cx, cy) = eje del pedalier; ruedas apoyan en cy+70*s"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    R = 95
    rw, fw = (-205, -25), (195, -25)
    for wx, wy in (rw, fw):
        ctx.new_path(); ctx.arc(wx, wy, R, 0, 6.283); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(6); ctx.stroke()
        for k in range(6):
            an = k * math.pi / 3 + t * 5
            ctx.move_to(wx, wy); ctx.line_to(wx + R * math.cos(an), wy + R * math.sin(an))
            ctx.set_source_rgba(*col, 0.35 * a); ctx.set_line_width(2); ctx.stroke()
    seat = (-55, -195); head = (130, -190); bb = (0, 0)
    for p, q in ((rw, bb), (bb, seat), (seat, rw), (seat, head), (head, bb), (head, fw)):
        ctx.move_to(*p); ctx.line_to(*q)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(8); ctx.stroke()
    ctx.move_to(head[0] - 5, head[1] - 10); ctx.line_to(head[0] + 10, head[1] - 45); ctx.line_to(head[0] + 55, head[1] - 45)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(7); ctx.stroke()
    # sillín (resaltable)
    sa = max(0.0, saddle)
    rrect(ctx, seat[0] - 45, seat[1] - 22, 90, 18, 9)
    ctx.set_source_rgba(*AM, (0.25 + 0.5 * sa) * a) if sa > 0 else ctx.set_source_rgba(*col, 0.25 * a)
    ctx.fill_preserve(); ctx.set_source_rgba(*(AM if sa > 0 else col), a); ctx.set_line_width(4); ctx.stroke()
    # ciclista
    hip = (seat[0] + 5, seat[1] - 30); sh = (95, -330); hand = (head[0] + 50, head[1] - 52)
    ph = t * 6
    for sgn, al in ((-1, 0.45), (1, 1.0)):
        px = 52 * math.cos(ph + (0 if sgn > 0 else math.pi)); py = 52 * math.sin(ph + (0 if sgn > 0 else math.pi))
        fx, fy = bb[0] + px, bb[1] + py
        dx, dy = fx - hip[0], fy - hip[1]; L = math.hypot(dx, dy); l1 = 115
        mx, my = (hip[0] + fx) / 2, (hip[1] + fy) / 2
        h = math.sqrt(max(0, l1 ** 2 - (L / 2) ** 2))
        kx, ky = mx + h * dy / L, my - h * dx / L
        ctx.move_to(*hip); ctx.line_to(kx, ky); ctx.line_to(fx, fy)
        ctx.set_source_rgba(*col, al * a); ctx.set_line_width(15); ctx.stroke()
        ctx.move_to(fx - 22, fy); ctx.line_to(fx + 22, fy); ctx.set_source_rgba(*col, al * a); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(*hip); ctx.line_to(*sh); ctx.set_source_rgba(*col, a); ctx.set_line_width(18); ctx.stroke()
    ctx.move_to(*sh); ctx.line_to(sh[0] + 45, sh[1] + 70); ctx.line_to(*hand); ctx.set_line_width(12); ctx.stroke()
    ctx.new_path(); ctx.arc(sh[0] + 48, sh[1] - 40, 30, 0, 6.283)
    ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()


def heart(ctx, cx, cy, s, t, a, col=HT):
    if a <= 0: return
    b = 1 + 0.07 * max(0, math.sin(t * 7.5)) ** 8
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s * b, s * b)
    ctx.move_to(0, 60)
    ctx.curve_to(-120, -20, -90, -120, 0, -60)
    ctx.curve_to(90, -120, 120, -20, 0, 60)
    ctx.close_path(); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()


def ecg(ctx, x0, x1, y, t, a, col=HT):
    if a <= 0: return
    w = x1 - x0; pts = []
    for q in range(161):
        f = q / 160; x = x0 + f * w
        ph = (f * 3 - t * 0.9) % 1
        v = 0
        if 0.40 < ph < 0.44: v = -18
        elif 0.44 < ph < 0.48: v = 70
        elif 0.48 < ph < 0.52: v = -40
        elif 0.60 < ph < 0.70: v = 14 * math.sin((ph - 0.6) / 0.1 * math.pi)
        pts.append((x, y - v))
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(4); ctx.stroke()


def jumper(ctx, cx, gy, s, t, a, col=BK):
    """figura saltando en el lugar; gy = suelo"""
    if a <= 0: return
    ph = (t * 1.4) % 1
    hgt = 120 * math.sin(math.pi * ph) if ph < 0.7 else 0
    crouch = 0 if ph < 0.7 else math.sin((ph - 0.7) / 0.3 * math.pi)
    ctx.save(); ctx.translate(cx, gy - hgt * s); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    hip_y = -190 + 50 * crouch
    for sg in (-1, 1):
        ctx.move_to(sg * 14, hip_y); ctx.line_to(sg * (30 + 25 * crouch), (hip_y) / 2); ctx.line_to(sg * 22, 0)
        ctx.set_source_rgba(*col, a); ctx.set_line_width(15); ctx.stroke()
        ctx.move_to(sg * 20, hip_y - 140); ctx.line_to(sg * 70, hip_y - 200 + 60 * crouch)
        ctx.set_line_width(11); ctx.stroke()
    ctx.move_to(0, hip_y); ctx.line_to(0, hip_y - 160); ctx.set_line_width(18); ctx.stroke()
    ctx.new_path(); ctx.arc(0, hip_y - 205, 30, 0, 6.283)
    ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()
    ctx.move_to(cx - 110 * s, gy + 4); ctx.line_to(cx + 110 * s, gy + 4); ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    if hgt < 6: impacts(ctx, cx, gy + 4, t, a * 0.9)


def vbar(ctx, x, base, w, hmax, v, vmax, col, k, val, lab, sub):
    hh = hmax * v / vmax * k
    rrect(ctx, x, base - max(hh, 8), w, max(hh, 8), 14); ctx.set_source_rgba(*col, 0.28 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    text(ctx, val, x + w / 2, base - max(hh, 8) - 22, F_BIG, 76, WH, k, align="center")
    text(ctx, lab, x + w / 2, base + 46, F_MONO, 30, col, k, align="center", bold=True)
    text(ctx, sub, x + w / 2, base + 84, F_MONO, 22, MU, k, align="center", bold=True)


def check(ctx, x, y, col, a, ok=True):
    ctx.new_path(); ctx.arc(x, y, 26, 0, 6.283); ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    if ok:
        ctx.move_to(x - 12, y); ctx.line_to(x - 3, y + 10); ctx.line_to(x + 13, y - 10)
    else:
        ctx.move_to(x, y - 14); ctx.line_to(x, y + 12); ctx.move_to(x - 10, y + 2); ctx.line_to(x, y + 12); ctx.line_to(x + 10, y + 2)
    ctx.set_line_width(5); ctx.stroke()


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
        cyclist(ctx, 300, 820, 0.62, t, k)
        ground(ctx, 110, 490, 868, t, k, BK)
        runner(ctx, 780, 700, 0.85, t, k)
        ground(ctx, 610, 970, 868, t, k, RN)
        text(ctx, "BICI", 300, 950, F_MONO, 40, BK, k, align="center", bold=True)
        text(ctx, "CORRER", 780, 950, F_MONO, 40, RN, k, align="center", bold=True)
        pop(ctx, "¿Y TUS HUESOS?", 540, 1050, 66, AM, easeb((u - lt(0) - 2.0) / 0.5))
    elif i == 1:
        heart(ctx, 540, 640, 1.5, t, k)
        ecg(ctx, 170, 910, 860, t, k)
        pop(ctx, "−16 %", 540, 1000, 76, AM, easeb((u - lt(1) - 2.6) / 0.5), sub="RIESGO DE ENFERMEDAD CARDIOVASCULAR")
    elif i == 2:
        kb = ease((u - lt(2) - 0.3) / 0.6)
        cyclist(ctx, 290, 860, 0.55, t, kb, saddle=ease((u - lt(2) - 3.0) / 0.5))
        text(ctx, "EL SILLÍN SOSTIENE", 290, 990, F_MONO, 26, BK, kb, align="center", bold=True)
        text(ctx, "TU PESO", 290, 1024, F_MONO, 26, BK, kb, align="center", bold=True)
        kr = ease((u - lt(2) - 1.0) / 0.6)
        ctx.new_path()
        skeleton(ctx, 790, 470, 0.42, t, hl={"legs": (RN, 1), "hips": (RN, 1), "spine": (RN, 1)}, scan=False,
                 load=kr, base_a=0.85 * kr)
        impacts(ctx, 790, 895, t, kr)
        text(ctx, "IMPACTO + CARGA", 790, 990, F_MONO, 26, RN, kr, align="center", bold=True)
    elif i == 3:
        kb1 = ease((u - lt(3) - 0.6) / 1.0); kb2 = ease((u - lt(3) - 3.6) / 1.0)
        vbar(ctx, 220, 920, 240, 380, 63, 63, BK, kb1, "63 %", "CICLISTAS", "n = 27")
        vbar(ctx, 620, 920, 240, 380, 19, 63, RN, kb2, "19 %", "CORREDORES", "n = 16")
    elif i == 4:
        skeleton(ctx, 380, 470, 0.58, t, hl={"spine": (RD, 1)}, scan=True)
        kc = ease((u - lt(4) - 4.6) / 0.5)
        callout(ctx, 395, 690, 720, 600, "COLUMNA", RD, kc, sub="DENSIDAD BAJA")
    elif i == 5:
        jumper(ctx, 270, 900, 0.95, t, k)
        text(ctx, "5 MIN · 5 DÍAS/SEM", 270, 960, F_MONO, 26, BK, k, align="center", bold=True)
        items = [("CON SALTOS", "0,803 → 0,809", BK, True, 1.6), ("SIN SALTOS", "0,789 → 0,774", RN, False, 5.0)]
        for j, (lab, val, col, ok, dt) in enumerate(items):
            kk = ease((u - lt(5) - dt) / 0.5)
            y0 = 560 + j * 210
            rrect(ctx, 500, y0, 470, 170, 24); ctx.set_source_rgba(*col, 0.08 * kk); ctx.fill_preserve()
            ctx.set_source_rgba(*col, 0.85 * kk); ctx.set_line_width(4); ctx.stroke()
            check(ctx, 556, y0 + 58, col, kk, ok)
            text(ctx, lab, 600, y0 + 72, F_BIG, 46, col, kk, align="left")
            text(ctx, val, 735, y0 + 132, F_MONO, 30, WH, kk, align="center", bold=True)
        text(ctx, "g/cm² · CUELLO DEL FÉMUR", 735, 1010, F_MONO, 22, MU, ease((u - lt(5) - 1.6) / 0.5), align="center", bold=True)
    elif i == 6:
        kw = easeb((u - 0.1) / 0.5)
        if kw > 0:
            ctx.save(); ctx.translate(540, 580); ctx.scale(kw, kw)
            ctx.move_to(0, -120); ctx.line_to(130, 100); ctx.line_to(-130, 100); ctx.close_path()
            ctx.set_source_rgba(*AM, 0.15); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 1); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "!", 0, 76, F_BIG, 150, AM, 1, align="center")
            ctx.restore()
        items = [("ESTUDIOS DE OBSERVACIÓN", 0.6, WH), ("LA BICI NO ES MALA", 3.0, BK), ("SOLO CARGA POCO EL HUESO", 4.2, CY)]
        for j, (s_, dt, col) in enumerate(items):
            kk = ease((u - lt(6) - dt) / 0.4)
            text(ctx, s_, 540, 800 + j * 66, F_MONO, 36, col, kk, align="center", bold=True)
    elif i == 7:
        c1 = ease((u - lt(7) - 1.2) / 0.5); c2 = ease((u - lt(7) - 3.0) / 0.5); c3 = ease((u - lt(7) - 4.4) / 0.5)
        card(ctx, 140, 470, 800, 150, BK, c1, "¿TU CARDIO ES LA BICI?", "SIGUE PEDALEANDO: TU CORAZÓN LO AGRADECE")
        card(ctx, 140, 660, 800, 150, CY, c2, "PESAS ≥ 2 DÍAS POR SEMANA", "RECOMENDACIÓN DE LA OMS PARA ADULTOS")
        card(ctx, 140, 850, 800, 150, AM, c3, "+ ALGUNOS SALTOS", "IMPACTO BREVE PARA TUS HUESOS")
    elif i == 8:
        cyclist(ctx, 300, 760, 0.42, t, k)
        runner(ctx, 790, 660, 0.6, t, k)
        pop(ctx, "SÍGUEME", 540, 1000, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "BICI VS. CORRER", W / 2, 214, BK, k, 30)
        title(ctx, "¿CUÁL CUIDA MÁS TUS HUESOS?", WH, 380, 80, k)
    elif i == 1:
        pill(ctx, "21 ESTUDIOS · 1.069.034 PERSONAS", W / 2, 214, HT, k, 30, filled=True)
        title(ctx, "TU CORAZÓN: GANA LA BICI", WH, 380, 86, k)
        note(ctx, "ESTUDIOS DE COHORTE · ASOCIACIÓN, NO CAUSA DEMOSTRADA", k, 1092)
        src(ctx, "Nordengen et al., Br J Sports Med 2019 · doi:10.1136/bjsports-2018-099099", k, 1130)
    elif i == 2:
        pill(ctx, "CÓMO SE FORTALECE EL HUESO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "IMPACTO Y CARGA", WH, 380, 90, k)
        note(ctx, "ESQUEMA", k, 1092)
    elif i == 3:
        pill(ctx, "CICLISTAS VS. CORREDORES", W / 2, 214, RN, k, 30, filled=True)
        title(ctx, "TENÍAN OSTEOPENIA", WH, 380, 90, k)
        note(ctx, "HOMBRES AFICIONADOS DE 20–59 AÑOS · COLUMNA O CADERA", k, 1092)
        src(ctx, "Rector et al., Metabolism 2008 · doi:10.1016/j.metabol.2007.09.005", k, 1130)
    elif i == 4:
        pill(ctx, "REVISIÓN · 31 ESTUDIOS", W / 2, 214, RD, k, 30, filled=True)
        title(ctx, "CICLISMO DE RUTA", WH, 380, 90, k)
        src(ctx, "Olmedillas et al., BMC Med 2012 · doi:10.1186/1741-7015-10-168", k, 1130)
    elif i == 5:
        pill(ctx, "ENSAYO · 36 CICLISTAS DE ÉLITE", W / 2, 214, BK, k, 30, filled=True)
        title(ctx, "SALTOS PARA EL HUESO", WH, 380, 90, k)
        note(ctx, "18 SEMANAS · SALTOS + 15 G DE COLÁGENO · SIN DIFERENCIA EN CADERA TOTAL NI COLUMNA", k, 1092)
        src(ctx, "Hilkens et al., Int J Sport Nutr Exerc Metab 2024 · doi:10.1123/ijsnem.2023-0080", k, 1130)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "EVIDENCIA LIMITADA", WH, 380, 90, k)
        src(ctx, "Nagle y Brooks, Sports Health 2011 · doi:10.1177/1941738111398857", k, 1130)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "SI PEDALEAS", WH, 380, 90, k)
        src(ctx, "OMS 2020 · Bull et al., Br J Sports Med · doi:10.1136/bjsports-2020-102955", k, 1130)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 77 · BICI VS. CORRER")
