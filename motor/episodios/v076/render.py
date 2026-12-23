"""v076 · ¿Correr en cinta o en la calle: cuál te cuesta más? (comparación práctica)
Fuentes verificadas en PubMed:
- Jones & Doust 1996, J Sports Sci 14(4):321-7 (doi:10.1080/02640419608727717): 9 corredores entrenados; sin
  resistencia del aire la cinta cuesta menos; 1 % de inclinación igualó el VO2 de la carretera a 10,5–18 km/h (~5 min).
- Shahidi et al. 2026, PLoS One 21(8):e0355988 (doi:10.1371/journal.pone.0355988): 12 corredores entrenados, 8–15 km/h;
  costo de O2 por km 204,2 (pista) vs 197,1 mL/kg/km (cinta al 1 %) ≈ +3,6 % afuera; el 1 % no replica del todo la pista.
- Miller et al. 2019, Sports Med 49(5):763-82 (doi:10.1007/s40279-019-01087-9): revisión y metaanálisis de 34 estudios;
  VO2 submáximo similar con 0 % y 1 %; rendimiento de resistencia peor en cinta motorizada (SMD −0,50).
- Van Hooren et al. 2020, Sports Med 50(4):785-813 (doi:10.1007/s40279-019-01237-z): 33 estudios, 494 personas; biomecánica
  mayormente comparable; ángulo pie-suelo al apoyar ~9,8° menor en cinta (pie más plano; evidencia baja).
- Bottura & Fletcher 2026, Appl Physiol Nutr Metab 51:1-7 (doi:10.1139/apnm-2026-0109): el 1 % fijo depende de velocidad,
  ambiente, método y variabilidad individual.
Serie CINTA VS. CALLE · paleta verde azulado noche + magenta (cinta) + naranja sol (calle) + celeste (aire)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.36, 1.0, 0.82)   # menta (HUD)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.020, 0.075, 0.085], [0.004, 0.016, 0.022])
from engine_ext import *
CY = ACC
TM = (1.0, 0.38, 0.80)    # magenta: cinta
ST = (1.0, 0.62, 0.22)    # naranja sol: calle
AI = (0.55, 0.86, 1.0)    # celeste: aire
CE = (0.86, 0.92, 1.0)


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
def runner(ctx, cx, cy, s, t, a, col=TM, speed=1.0):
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


def treadmill(ctx, cx, y, s, t, a, grade=0.0, col=TM, run=True, speed=1.0):
    """cinta de perfil, frente (consola) a la derecha. (cx, y) = centro de la superficie. grade en radianes"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, y); ctx.scale(s, s)
    # pata trasera / base
    ctx.move_to(-250, 40); ctx.line_to(280, 40); ctx.set_source_rgba(*MU, 0.5 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.save(); ctx.rotate(-grade)
    rrect(ctx, -240, 0, 480, 34, 17); ctx.set_source_rgba(*col, 0.12 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(4); ctx.stroke()
    # cinta en movimiento (hacia atrás = izquierda)
    off = (t * 300 * speed) % 60
    x = 220 - off
    while x > -225:
        ctx.move_to(x, 8); ctx.line_to(x - 26, 8); ctx.set_source_rgba(*WH, 0.55 * a); ctx.set_line_width(4); ctx.stroke()
        x -= 60
    for xx in (-222, 222):
        ctx.new_path(); ctx.arc(xx, 17, 13, 0, 6.283); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
    # poste y consola
    ctx.move_to(205, 0); ctx.line_to(250, -250); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(8); ctx.stroke()
    rrect(ctx, 200, -300, 110, 58, 12); ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(4); ctx.stroke()
    ctx.move_to(150, -205); ctx.line_to(240, -215); ctx.set_source_rgba(*col, 0.7 * a); ctx.set_line_width(7); ctx.stroke()
    if run:
        runner(ctx, -10, -186, 1.0, t, a, col, speed)
    ctx.restore()
    ctx.restore()


def street(ctx, cx, y, s, t, a, col=ST, run=True, speed=1.0, sun=True):
    """calle: suelo con líneas que se desplazan, faroles, sol. (cx, y) = suelo bajo el corredor"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, y); ctx.scale(s, s)
    ctx.move_to(-260, 0); ctx.line_to(260, 0); ctx.set_source_rgba(*col, 0.85 * a); ctx.set_line_width(4); ctx.stroke()
    off = (t * 300 * speed) % 90
    x = 260 - off
    while x > -260:
        fa = clamp((x + 260) / 80) * clamp((260 - x) / 80)
        ctx.move_to(x, 22); ctx.line_to(x - 40, 22); ctx.set_source_rgba(*WH, 0.45 * a * fa); ctx.set_line_width(4); ctx.stroke()
        x -= 90
    off2 = (t * 120 * speed) % 260
    for j in range(3):
        px = 260 - off2 - j * 260 + 260
        if -250 < px < 250:
            fa = clamp((px + 250) / 80) * clamp((250 - px) / 80)
            ctx.move_to(px, 0); ctx.line_to(px, -300); ctx.line_to(px + 34, -300)
            ctx.set_source_rgba(*MU, 0.6 * a * fa); ctx.set_line_width(4); ctx.stroke()
            ctx.new_path(); ctx.arc(px + 40, -292, 9, 0, 6.283); ctx.set_source_rgba(*AM, 0.8 * a * fa); ctx.fill()
    if sun:
        ctx.new_path(); ctx.arc(180, -330, 34, 0, 6.283); ctx.set_source_rgba(*col, 0.2 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(4); ctx.stroke()
        for j in range(8):
            an = j * math.pi / 4 + t * 0.4
            ctx.move_to(180 + 46 * math.cos(an), -330 + 46 * math.sin(an)); ctx.line_to(180 + 62 * math.cos(an), -330 + 62 * math.sin(an))
            ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(4); ctx.stroke()
    if run:
        runner(ctx, -20, -186, 1.0, t, a, col, speed)
    ctx.restore()


def wind(ctx, x0, y0, h, t, a, n=6, length=150, col=AI):
    """ráfagas de aire que vienen de la derecha hacia x0 (frente del corredor)"""
    if a <= 0: return
    for j in range(n):
        yy = y0 + h * (j + 0.5) / n
        f = (t * 0.9 + j * 0.37) % 1
        x = x0 + 40 + (1 - f) * 260
        al = a * math.sin(math.pi * f)
        ctx.move_to(x + length, yy)
        for q in range(1, 13):
            xx = x + length - length * q / 12
            ctx.line_to(xx, yy + 6 * math.sin(q * 0.9 + t * 6 + j))
        ctx.set_source_rgba(*col, 0.85 * al); ctx.set_line_width(4); ctx.stroke()


def hbar(ctx, x, y, w_max, v, vmax, h, col, k, val, lab):
    ww = w_max * v / vmax * k
    rrect(ctx, x, y, max(ww, 8), h, 12); ctx.set_source_rgba(*col, 0.28 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    text(ctx, lab, x, y - 16, F_MONO, 26, col, k, align="left", bold=True)
    text(ctx, val, x + max(ww, 8) - 16, y + h / 2 + 14, F_MONO, 38, WH, k, align="right", bold=True)


def card(ctx, x, y, w, h, col, k, head, sub):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 58, w - 40)
    text(ctx, head, x + w / 2, y + 74, F_BIG, sz, WH, k, align="center")
    sz2 = fit_size(ctx, sub, F_MONO, 24, w - 30, True)
    text(ctx, sub, x + w / 2, y + 122, F_MONO, sz2, col, k, align="center", bold=True)


def check(ctx, x, y, col, a, ok=True):
    ctx.new_path(); ctx.arc(x, y, 26, 0, 6.283); ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    if ok:
        ctx.move_to(x - 12, y); ctx.line_to(x - 3, y + 10); ctx.line_to(x + 13, y - 10)
    else:
        ctx.move_to(x - 10, y - 10); ctx.line_to(x + 10, y + 10); ctx.move_to(x + 10, y - 10); ctx.line_to(x - 10, y + 10)
    ctx.set_line_width(5); ctx.stroke()


def foot(ctx, x, y, s, ang, col, a):
    """pie de perfil apoyando el talón; ang = ángulo pie-suelo (grados)"""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-150, 0); ctx.line_to(240, 0); ctx.set_source_rgba(*MU, 0.6 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.save(); ctx.rotate(-math.radians(ang))
    ctx.move_to(0, 0); ctx.line_to(190, 0); ctx.line_to(200, -26); ctx.line_to(80, -46); ctx.line_to(30, -130)
    ctx.line_to(-6, -130); ctx.line_to(-14, -30); ctx.close_path()
    ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()
    # arco del ángulo
    ctx.new_path(); ctx.arc_negative(0, 0, 120, 0, -math.radians(ang)); ctx.set_source_rgba(*AM, a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        treadmill(ctx, 300, 860, 0.72, t, k)
        street(ctx, 790, 885, 0.72, t, k)
        text(ctx, "CINTA", 300, 990, F_MONO, 40, TM, k, align="center", bold=True)
        text(ctx, "CALLE", 790, 990, F_MONO, 40, ST, k, align="center", bold=True)
        pop(ctx, "5 KM = 5 KM ?", 540, 560, 72, AM, easeb((u - lt(0) - 1.6) / 0.5))
    elif i == 1:
        street(ctx, 330, 900, 0.9, t, k, sun=False)
        ka = ease((u - lt(1) - 0.6) / 0.6)
        wind(ctx, 340, 560, 240, t, ka, n=6)
        text(ctx, "RESISTENCIA DEL AIRE", 760, 540, F_MONO, 28, AI, ka, align="center", bold=True)
        kc = ease((u - lt(1) - 1.6) / 0.6)
        treadmill(ctx, 800, 960, 0.42, t, kc)
        text(ctx, "CINTA: SIN VIENTO", 800, 1030, F_MONO, 26, TM, kc, align="center", bold=True)
        pop(ctx, "MENOS GASTO", 800, 760, 50, AM, easeb((u - lt(1) - 2.6) / 0.5))
    elif i == 2:
        g = math.radians(4.5) * ease((u - lt(2) - 2.6) / 1.2)
        treadmill(ctx, 520, 860, 0.95, t, k, grade=g)
        kg = ease((u - lt(2) - 3.2) / 0.5)
        if kg > 0:
            ctx.save(); ctx.translate(520 - 240 * 0.95, 860 + 40 * 0.95)
            ctx.new_path(); ctx.arc_negative(0, 0, 200, 0, -g); ctx.set_source_rgba(*AM, kg); ctx.set_line_width(4); ctx.stroke()
            ctx.restore()
        pop(ctx, "1 %", 260, 620, 130, AM, easeb((u - lt(2) - 3.4) / 0.5), sub="DE INCLINACIÓN")
    elif i == 3:
        kb1 = ease((u - lt(3) - 2.4) / 1.0); kb2 = ease((u - lt(3) - 3.6) / 1.0)
        street(ctx, 270, 690, 0.42, t, k, sun=False)
        treadmill(ctx, 790, 680, 0.36, t, k, grade=math.radians(4))
        text(ctx, "PISTA", 270, 755, F_MONO, 28, ST, k, align="center", bold=True)
        text(ctx, "CINTA AL 1 %", 790, 755, F_MONO, 28, TM, k, align="center", bold=True)
        text(ctx, "O₂ POR KILÓMETRO (mL/kg/km)", 540, 822, F_MONO, 24, WH, kb1, align="center", bold=True)
        hbar(ctx, 140, 880, 560, 204.2, 204.2, 64, ST, kb1, "204,2", "PISTA")
        hbar(ctx, 140, 990, 560, 197.1, 204.2, 64, TM, kb2, "197,1", "CINTA 1 %")
        pop(ctx, "+3,6 %", 830, 975, 62, AM, easeb((u - lt(3) - 5.4) / 0.5), sub="AFUERA")
    elif i == 4:
        items = [("GASTO DE O₂ A RITMO SUAVE", "≈ PARECIDO", AI, True, 1.4),
                 ("RENDIMIENTO DE RESISTENCIA", "PEOR EN CINTA", TM, False, 3.6)]
        for j, (lab, res, col, ok, dt) in enumerate(items):
            kk = ease((u - lt(4) - dt) / 0.5)
            y0 = 520 + j * 250
            rrect(ctx, 130, y0, 820, 190, 26); ctx.set_source_rgba(*col, 0.08 * kk); ctx.fill_preserve()
            ctx.set_source_rgba(*col, 0.85 * kk); ctx.set_line_width(4); ctx.stroke()
            check(ctx, 210, y0 + 95, col, kk, ok)
            text(ctx, lab, 270, y0 + 78, F_MONO, 30, WH, kk, align="left", bold=True)
            text(ctx, res, 270, y0 + 140, F_BIG, 52, col, kk, align="left")
    elif i == 5:
        kf = ease((u - lt(5) - 1.2) / 0.6); kc = ease((u - lt(5) - 3.0) / 0.6)
        foot(ctx, 200, 700, 0.85, 18, ST, kf)
        foot(ctx, 660, 700, 0.85, 8, TM, kc)
        text(ctx, "CALLE", 290, 790, F_MONO, 30, ST, kf, align="center", bold=True)
        text(ctx, "CINTA", 750, 790, F_MONO, 30, TM, kc, align="center", bold=True)
        pop(ctx, "≈ 10° MÁS PLANO", 540, 950, 64, AM, easeb((u - lt(5) - 3.8) / 0.5), sub="EN LA CINTA")
    elif i == 6:
        kw = easeb((u - 0.1) / 0.5)
        if kw > 0:
            ctx.save(); ctx.translate(540, 590); ctx.scale(kw, kw)
            ctx.move_to(0, -120); ctx.line_to(130, 100); ctx.line_to(-130, 100); ctx.close_path()
            ctx.set_source_rgba(*AM, 0.15); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 1); ctx.set_line_width(7); ctx.stroke()
            text(ctx, "!", 0, 76, F_BIG, 150, AM, 1, align="center")
            ctx.restore()
        items = [("1 % = UN PROMEDIO", 0.6, WH), ("VELOCIDAD", 2.4, ST), ("VIENTO", 3.0, AI), ("CADA PERSONA", 3.6, TM)]
        for j, (s_, dt, col) in enumerate(items):
            kk = ease((u - lt(6) - dt) / 0.4)
            text(ctx, s_, 540, 790 + j * 60, F_MONO, 36, col, kk, align="center", bold=True)
    elif i == 7:
        c1 = ease((u - lt(7) - 0.8) / 0.5); c2 = ease((u - lt(7) - 2.0) / 0.5); c3 = ease((u - lt(7) - 3.4) / 0.5)
        card(ctx, 140, 470, 800, 150, TM, c1, "CINTA AL 1 %", "UNA BUENA BASE, NO UNA REGLA EXACTA")
        card(ctx, 140, 660, 800, 150, AI, c2, "GUÍATE POR EL ESFUERZO", "SENSACIÓN Y PULSO, NO SOLO LA VELOCIDAD")
        card(ctx, 140, 850, 800, 150, ST, c3, "¿COMPITES EN LA CALLE?", "ENTRENA TAMBIÉN AFUERA")
    elif i == 8:
        treadmill(ctx, 300, 760, 0.5, t, k)
        street(ctx, 790, 780, 0.5, t, k)
        pop(ctx, "SÍGUEME", 540, 1000, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "CINTA VS. CALLE", W / 2, 214, TM, k, 30)
        title(ctx, "¿LE CUESTAN LO MISMO A TU CUERPO?", WH, 380, 78, k)
    elif i == 1:
        pill(ctx, "LA DIFERENCIA CLAVE", W / 2, 214, AI, k, 30, filled=True)
        title(ctx, "EL AIRE", WH, 380, 90, k)
        note(ctx, "ESQUEMA · AFUERA EMPUJAS EL AIRE; EN LA CINTA NO HAY VIENTO DE FRENTE", k, 1092)
        src(ctx, "Jones y Doust, J Sports Sci 1996 · doi:10.1080/02640419608727717", k, 1130)
    elif i == 2:
        pill(ctx, "1996 · LA REGLA DEL 1 %", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "INCLINA LA CINTA", WH, 380, 90, k)
        note(ctx, "9 CORREDORES · 10,5–18 KM/H · INCLINACIÓN EXAGERADA EN EL ESQUEMA", k, 1092)
        src(ctx, "Jones y Doust, J Sports Sci 1996 · doi:10.1080/02640419608727717", k, 1130)
    elif i == 3:
        pill(ctx, "2026 · NUEVO ESTUDIO", W / 2, 214, ST, k, 30, filled=True)
        title(ctx, "LA CALLE COSTÓ MÁS", WH, 380, 90, k)
        note(ctx, "12 CORREDORES ENTRENADOS · 8–15 KM/H · CINTA AL 1 % VS. PISTA DE 400 M", k, 1092)
        src(ctx, "Shahidi et al., PLoS One 2026 · doi:10.1371/journal.pone.0355988", k, 1130)
    elif i == 4:
        pill(ctx, "REVISIÓN · 34 ESTUDIOS", W / 2, 214, AI, k, 30, filled=True)
        title(ctx, "¿Y EL RENDIMIENTO?", WH, 380, 90, k)
        src(ctx, "Miller et al., Sports Med 2019 · doi:10.1007/s40279-019-01087-9", k, 1130)
    elif i == 5:
        pill(ctx, "TÉCNICA · 33 ESTUDIOS", W / 2, 214, TM, k, 30, filled=True)
        title(ctx, "CASI IGUAL, CON UN DETALLE", WH, 380, 84, k)
        note(ctx, "ESQUEMA · ÁNGULO PIE-SUELO AL APOYAR · EVIDENCIA DE CALIDAD BAJA", k, 1092)
        src(ctx, "Van Hooren et al., Sports Med 2020 · doi:10.1007/s40279-019-01237-z", k, 1130)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "NO ES UNA REGLA EXACTA", WH, 380, 88, k)
        src(ctx, "Bottura y Fletcher, Appl Physiol Nutr Metab 2026 · doi:10.1139/apnm-2026-0109", k, 1130)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "TU PRÓXIMA CARRERA", WH, 380, 90, k)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 76 · CINTA VS. CALLE")
