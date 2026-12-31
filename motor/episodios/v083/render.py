"""v083 · Press plano vs. inclinado: lo que pasó en 8 semanas (serie ÁNGULO DEL BANCO · PECHO)
Fuentes verificadas (PubMed + texto completo en PMC):
- Chaves et al. 2020, Int J Exerc Sci 13(6):859-872 (doi:10.70252/FDNB1158, PMC7449336): 47 hombres jóvenes sin
  entrenamiento; press plano (n = 15), inclinado a 44° en máquina Smith (n = 15) o combinación (n = 17); 1 vez por semana,
  8 semanas, 4 series de 8–12RM (6 desde la semana 5), mismo número de series. Grosor por ecografía (n = 10 por grupo) en
  2.º, 3.er y 5.º espacio intercostal. 2.º espacio (pecho alto): inclinado > plano, diferencia 0,62 cm (IC 95 % 0,23–1,0),
  p = 0,003; inclinado > combinación 0,50 cm. 3.er y 5.º espacio: sin diferencia (p = 0,095 y 0,227).
  Fuerza isométrica en press plano (~+10 kg) y en press inclinado (~+11 kg) sin diferencia entre grupos.
- Albarello et al. 2022, J Electromyogr Kinesiol 67:102722 (doi:10.1016/j.jelekin.2022.102722): 13 hombres; press inclinado
  a 45°: más EMG y más aumento agudo del área en la porción clavicular; press plano: más en la porción esternocostal.
- Chernov et al. 2025, Eur J Sport Sci (EJ-Sport) 4(5) (doi:10.24018/ejsport.2025.4.5.255): EMG de la porción clavicular
  mayor a 32° y 43° que a 20°.
Paleta: petróleo noche + coral (HUD) + celeste (plano) + lima (inclinado) + ámbar (porción alta) + violeta (porción esternal)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.50, 0.43)   # coral (HUD)


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.020, 0.070, 0.085], [0.004, 0.016, 0.022])
from engine_ext import *
CY = ACC
FL = (0.42, 0.80, 1.0)    # celeste: press plano
IN = (0.72, 1.0, 0.38)    # lima: press inclinado
UP = (1.0, 0.78, 0.28)    # ámbar: porción clavicular (alta)
ST = (0.70, 0.58, 1.0)    # violeta: porción esternal
CE = (0.88, 0.92, 1.0)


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
    if sub:
        s2 = fit_size(ctx, sub, F_MONO, 28, W - 300, True)
        text(ctx, sub, 0, 56, F_MONO, s2, subcol, 1, align="center", bold=True)
    ctx.restore()


def rep(t, speed=1.0):
    return 0.5 - 0.5 * math.cos(t * speed * 2.4)


# ------------------------------------------------------------------ figuras
def _elbow(S, Hd, l, prefer):
    dx, dy = Hd[0] - S[0], Hd[1] - S[1]; d = math.hypot(dx, dy)
    d = min(d, 2 * l - 0.5)
    mx, my = (S[0] + Hd[0]) / 2, (S[1] + Hd[1]) / 2
    h = math.sqrt(max(l * l - (d / 2) ** 2, 0))
    nx, ny = -dy / max(d, 1e-6), dx / max(d, 1e-6)
    if prefer(nx, ny) < prefer(-nx, -ny): nx, ny = -nx, -ny
    return (mx + nx * h, my + ny * h)


def _limb(ctx, pts, col, a, w=9):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*col, 0.16 * a); ctx.set_line_width(w * 3.4); ctx.stroke_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(w); ctx.stroke()


def _glow(ctx, x, y, col, a, r=46):
    if a <= 0: return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, 0.8 * a); g.add_color_stop_rgba(1, *col, 0)
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source(g); ctx.fill()


def press_fig(ctx, cx, ground, s, ph, ang, col, a, gup=0.0, gmid=0.0, arc_k=0.0):
    """press en banco de perfil (cabeza a la derecha). ang = inclinación del respaldo en grados.
    ph 0 = barra arriba, 1 = abajo. gup/gmid = brillo en pecho alto / medio."""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, ground); ctx.scale(s, s)
    ctx.move_to(-300, 0); ctx.line_to(260, 0); ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    th = math.radians(ang)
    hip = (-110, -146)
    ut = (math.cos(th), -math.sin(th))          # eje del tronco, de cadera a hombro
    nrm = (math.sin(th), math.cos(th))          # hacia el respaldo (abajo)
    S = (hip[0] + ut[0] * 175, hip[1] + ut[1] * 175)
    # asiento + respaldo
    rrect(ctx, -230, -126, 140, 26, 10); ctx.set_source_rgba(*MU, 0.25 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*MU, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
    b0 = (hip[0] + nrm[0] * 24 - ut[0] * 10, hip[1] + nrm[1] * 24 - ut[1] * 10)
    b1 = (b0[0] + ut[0] * 250, b0[1] + ut[1] * 250)
    ctx.move_to(*b0); ctx.line_to(*b1); ctx.set_source_rgba(*col, 0.18 * a); ctx.set_line_width(40); ctx.stroke()
    ctx.move_to(*b0); ctx.line_to(*b1); ctx.set_source_rgba(*col, 0.75 * a); ctx.set_line_width(20); ctx.stroke()
    for x in (-200, -20):
        ctx.move_to(x, -100); ctx.line_to(x, 0); ctx.set_source_rgba(*MU, 0.9 * a); ctx.set_line_width(5); ctx.stroke()
    if ang > 5:
        ctx.move_to(b1[0] - nrm[0] * 0, b1[1]); ctx.line_to(b1[0] + 10, 0)
        ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(5); ctx.stroke()
    # piernas y tronco
    knee = (-235, -178); foot = (-255, -6)
    _limb(ctx, [hip, knee, foot], col, a, 10)
    _limb(ctx, [S, hip], col, a, 14)
    hd = (S[0] + ut[0] * 70 - nrm[0] * 10, S[1] + ut[1] * 70 - nrm[1] * 10)
    ctx.new_path(); ctx.arc(hd[0], hd[1], 27, 0, 6.283)
    ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()
    # brazos: la barra sube en vertical sobre el hombro
    hy = S[1] - (70 + 110 * (1 - ph))
    hand = (S[0] - 6, hy)
    E = _elbow(S, hand, 80, lambda nx, ny: ny - 0.3 * nx)
    _limb(ctx, [S, E, hand], col, a, 9)
    ctx.new_path(); ctx.arc(hand[0], hand[1], 50, 0, 6.283); ctx.set_source_rgba(*col, 0.12 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()
    ctx.new_path(); ctx.arc(hand[0], hand[1], 12, 0, 6.283); ctx.set_source_rgba(*WH, a); ctx.fill()
    pu = (S[0] - ut[0] * 22 - nrm[0] * 26, S[1] - ut[1] * 22 - nrm[1] * 26)
    pm = (S[0] - ut[0] * 70 - nrm[0] * 24, S[1] - ut[1] * 70 - nrm[1] * 24)
    _glow(ctx, *pu, UP, gup, 44)
    _glow(ctx, *pm, ST, gmid, 48)
    # arco del ángulo
    if arc_k > 0 and ang > 5:
        c = (b0[0], b0[1])
        ctx.new_path(); ctx.arc_negative(c[0], c[1], 120, 0, -th * arc_k)
        ctx.set_source_rgba(*AM, arc_k); ctx.set_line_width(4); ctx.stroke()
        ctx.move_to(c[0], c[1]); ctx.line_to(c[0] + 150, c[1]); ctx.set_source_rgba(*AM, 0.6 * arc_k); ctx.set_line_width(2); ctx.stroke()
        text(ctx, f"{ang:.0f}°", c[0] + 150, c[1] - 30, F_BIG, 54, AM, arc_k, align="left")
    ctx.restore()


def pec(ctx, cx, top, s, a, ku=0.3, km=0.3, kl=0.3, t=0.0, dots=0.0, scan=False):
    """pectoral mayor de frente (ESQUEMA): porción clavicular (alta) y esternal (media y baja)"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, top); ctx.scale(s, s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    # contorno del tronco
    ctx.move_to(-250, -30); ctx.curve_to(-330, 40, -300, 220, -250, 340)
    ctx.move_to(250, -30); ctx.curve_to(330, 40, 300, 220, 250, 340)
    ctx.set_source_rgba(*CE, 0.45 * a); ctx.set_line_width(3); ctx.stroke()
    # clavículas y esternón
    for sg in (-1, 1):
        ctx.move_to(sg * 12, -8); ctx.curve_to(sg * 90, -24, sg * 170, -10, sg * 240, -36)
        ctx.set_source_rgba(*CE, 0.9 * a); ctx.set_line_width(9); ctx.stroke()
    rrect(ctx, -12, -4, 24, 300, 10); ctx.set_source_rgba(*CE, 0.55 * a); ctx.fill()

    def region(pts, col, k):
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.close_path()
        ctx.set_source_rgba(*col, (0.06 + 0.40 * k) * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, (0.35 + 0.6 * k) * a); ctx.set_line_width(3.5); ctx.stroke()
    for sg in (-1, 1):
        up = [(sg * 18, 6), (sg * 210, -14), (sg * 250, 70), (sg * 18, 72)]
        mid = [(sg * 18, 80), (sg * 248, 80), (sg * 236, 130), (sg * 18, 170)]
        low = [(sg * 18, 178), (sg * 232, 138), (sg * 200, 240), (sg * 110, 285), (sg * 18, 278)]
        region(up, UP, ku); region(mid, ST, km); region(low, ST, kl)
        # fibras
        for j in range(5):
            f = 0.15 + 0.17 * j
            ctx.move_to(sg * 20, 20 + 230 * f); ctx.line_to(sg * 238, 60 + 40 * f)
            ctx.set_source_rgba(*WH, 0.10 * a); ctx.set_line_width(2); ctx.stroke()
    if dots > 0:   # puntos de ecografía (2.º, 3.er y 5.º espacio intercostal), lado izquierdo de la pantalla
        for j, (yy, lab, col, kk) in enumerate([(40, "2.º", UP, ku), (125, "3.º", ST, km), (225, "5.º", ST, kl)]):
            dk = ease((dots - 0.2 * j) / 0.4)
            ctx.new_path(); ctx.arc(-120, yy, 11, 0, 6.283); ctx.set_source_rgba(*WH, dk * a); ctx.fill()
            ctx.new_path(); ctx.arc(-120, yy, 20 + 4 * math.sin(t * 4 + j), 0, 6.283)
            ctx.set_source_rgba(*col, 0.8 * dk * a); ctx.set_line_width(3); ctx.stroke()
    if scan:
        sy = -20 + (t * 110) % 320
        ctx.move_to(-260, sy); ctx.line_to(260, sy); ctx.set_source_rgba(*WH, 0.45 * a); ctx.set_line_width(2); ctx.stroke()
    ctx.restore()


def emg(ctx, x0, y, w, amp, col, t, a):
    if a <= 0: return
    ctx.move_to(x0, y)
    for j in range(0, int(w), 4):
        f = j / w
        v = math.sin(j * 0.37 + t * 9) * math.sin(j * 0.11 + t * 3.1) * amp * (0.4 + 0.6 * math.sin(math.pi * f))
        ctx.line_to(x0 + j, y + v)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(3); ctx.stroke()


def chip(ctx, cx, y, s, col, k, size=30):
    if k <= 0: return
    font(ctx, F_MONO, size, True); tw = ctx.text_extents(s).x_advance
    rrect(ctx, cx - tw / 2 - 26, y, tw + 52, 62, 31); ctx.set_source_rgba(*col, 0.12 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(3); ctx.stroke()
    text(ctx, s, cx, y + 42, F_MONO, size, WH, k, align="center", bold=True)


def tag(ctx, x, y, tx, ty, s, col, k, size=26):
    if k <= 0: return
    ctx.move_to(x, y); ctx.line_to(tx, ty); ctx.set_source_rgba(*col, 0.8 * k); ctx.set_line_width(2.5); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y, 7, 0, 6.283); ctx.set_source_rgba(*col, k); ctx.fill()
    al = "left" if tx >= x else "right"
    text(ctx, s, tx + (10 if al == "left" else -10), ty + 9, F_MONO, size, col, k, align=al, bold=True)


def card(ctx, x, y, w, h, col, k, head, sub):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 56, w - 40)
    text(ctx, head, x + w / 2, y + 72, F_BIG, sz, WH, k, align="center")
    sz2 = fit_size(ctx, sub, F_MONO, 24, w - 30, True)
    text(ctx, sub, x + w / 2, y + 118, F_MONO, sz2, col, k, align="center", bold=True)


def hbar(ctx, y, frac, col, k, lab, val):
    x0 = 170; wmax = 740
    ww = wmax * frac * k
    rrect(ctx, x0, y, max(ww, 10), 64, 32); ctx.set_source_rgba(*col, 0.25 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, k); ctx.set_line_width(4); ctx.stroke()
    text(ctx, lab, x0, y - 18, F_MONO, 26, col, k, bold=True)
    if k > 0.6: text(ctx, val, x0 + ww - 24, y + 45, F_MONO, 30, WH, k, align="right", bold=True)


def eq_row(ctx, y, lab, col, k):
    if k <= 0: return
    text(ctx, lab, 260, y, F_BIG, 64, col, k, align="center")
    text(ctx, "PLANO", 520, y - 6, F_MONO, 30, FL, k, align="center", bold=True)
    text(ctx, "≈", 660, y + 4, F_BIG, 70, AM, k, align="center")
    text(ctx, "INCLINADO", 820, y - 6, F_MONO, 30, IN, k, align="center", bold=True)


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    r = rep(t)
    if i == 0:
        press_fig(ctx, 330, 1000, 0.80, r, 0, FL, k, gmid=0.5 + 0.5 * r)
        press_fig(ctx, 790, 1000, 0.80, 1 - r, 44, IN, k, gup=0.5 + 0.5 * (1 - r))
        text(ctx, "PLANO", 300, 1060, F_BIG, 64, FL, k, align="center")
        text(ctx, "INCLINADO", 780, 1060, F_BIG, 64, IN, k, align="center")
        pop(ctx, "VS", 540, 1060, 80, AM, easeb((u - 0.25) / 0.45))
    elif i == 1:
        ku = 0.5 + 0.5 * ease((u - lt(1) - 1.0) / 0.6)
        km = 0.5 * ease((u - lt(1) - 3.4) / 0.6)
        pec(ctx, 540, 520, 1.2, k, ku, km, km, t)
        k1 = ease((u - lt(1) - 1.0) / 0.5); k2 = ease((u - lt(1) - 3.4) / 0.5)
        for kk, yy, col, s_ in ((k1, 960, UP, "PORCIÓN ALTA · NACE EN LA CLAVÍCULA"), (k2, 1020, ST, "PORCIÓN GRANDE · NACE EN EL ESTERNÓN")):
            if kk <= 0: continue
            rrect(ctx, 175, yy - 30, 34, 34, 8); ctx.set_source_rgba(*col, 0.6 * kk); ctx.fill()
            text(ctx, s_, 230, yy - 2, F_MONO, 30, col, kk, bold=True)
    elif i == 2:
        press_fig(ctx, 320, 820, 0.62, r, 0, FL, k)
        press_fig(ctx, 760, 820, 0.62, 1 - r, 44, IN, k, arc_k=ease((u - lt(2) - 6.0) / 0.8))
        text(ctx, "GRUPO PLANO", 300, 870, F_MONO, 28, FL, k, align="center", bold=True)
        text(ctx, "GRUPO INCLINADO", 760, 870, F_MONO, 28, IN, k, align="center", bold=True)
        ks = [ease((u - lt(2) - x) / 0.5) for x in (0.9, 2.6, 4.0)]
        chip(ctx, 260, 920, "47 HOMBRES", CY, ks[0]); chip(ctx, 540, 920, "8 SEMANAS", CY, ks[1])
        chip(ctx, 820, 920, "MISMAS SERIES", AM, ks[2], 28)
    elif i == 3:
        pec(ctx, 290, 560, 0.86, k, 1.0, 0.15, 0.15, t, dots=1.0, scan=True)
        
        kk = easeb((u - lt(3) - 2.2) / 0.6)
        pop(ctx, "+6 MM", 740, 700, 130, IN, kk, "MÁS GROSOR", UP)
        k2 = ease((u - lt(3) - 3.4) / 0.6)
        text(ctx, "CON EL INCLINADO", 740, 800, F_MONO, 28, IN, k2, align="center", bold=True)
        text(ctx, "QUE CON EL PLANO", 740, 840, F_MONO, 28, FL, k2, align="center", bold=True)
        text(ctx, "DIFERENCIA AJUSTADA 6,2 MM", 740, 900, F_MONO, 24, MU, k2, align="center", bold=True)
        text(ctx, "(IC 95 %: 2,3–10 MM)", 740, 934, F_MONO, 24, MU, k2, align="center", bold=True)
    elif i == 4:
        pec(ctx, 540, 480, 0.62, k, 0.15, 0.9, 0.9, t, dots=1.0)
        k1 = ease((u - lt(4) - 1.0) / 0.5); k2 = ease((u - lt(4) - 1.8) / 0.5)
        eq_row(ctx, 840, "MEDIA", ST, k1)
        eq_row(ctx, 980, "BAJA", ST, k2)
        ctx.move_to(170, 900); ctx.line_to(930, 900); ctx.set_source_rgba(*MU, 0.4 * k1); ctx.set_line_width(2); ctx.stroke()
    elif i == 5:
        press_fig(ctx, 330, 690, 0.52, r, 0, FL, k)
        press_fig(ctx, 790, 690, 0.52, 1 - r, 44, IN, k)
        kv1 = ease((u - lt(5) - 1.6) / 1.0); kv2 = ease((u - lt(5) - 2.2) / 1.0)
        hbar(ctx, 800, 10 / 13, FL, kv1, "TEST EN BANCO PLANO", "≈ +10 KG")
        hbar(ctx, 940, 11 / 13, IN, kv2, "TEST EN BANCO INCLINADO", "≈ +11 KG")
    elif i == 6:
        press_fig(ctx, 330, 900, 0.70, 1 - r, 44, IN, k, gup=0.6 + 0.4 * (1 - r))
        kk = ease((u - lt(6) - 2.4) / 0.6)
        text(ctx, "PORCIÓN ALTA", 790, 560, F_MONO, 26, UP, kk, align="center", bold=True)
        emg(ctx, 620, 640, 340, 46, IN, t, kk)
        text(ctx, "INCLINADO", 790, 720, F_MONO, 24, IN, kk, align="center", bold=True)
        emg(ctx, 620, 800, 340, 20, FL, t + 1.3, kk)
        text(ctx, "PLANO", 790, 880, F_MONO, 24, FL, kk, align="center", bold=True)
        chip(ctx, 540, 960, "SOLO 10 POR GRUPO EN LA ECOGRAFÍA", RD, ease((u - lt(6) - 0.3) / 0.5), 26)
    elif i == 7:
        c1 = ease((u - lt(7) - 0.8) / 0.5); c2 = ease((u - lt(7) - 3.2) / 0.5)
        card(ctx, 140, 480, 800, 150, IN, c1, "¿PECHO ALTO? SUMA EL INCLINADO", "EN LOS ESTUDIOS: RESPALDO ENTRE 32° Y 45°")
        card(ctx, 140, 660, 800, 150, FL, c2, "¿FUERZA? CUALQUIERA DE LOS DOS", "EN ESTE ESTUDIO LA FUERZA SUBIÓ IGUAL")
        press_fig(ctx, 560, 1000, 0.40, 1 - r, 44, IN, c1, gup=0.8)
    elif i == 8:
        press_fig(ctx, 330, 900, 0.70, r, 0, FL, k)
        press_fig(ctx, 790, 900, 0.70, 1 - r, 44, IN, k, gup=0.8)
        pop(ctx, "SÍGUEME", 540, 1040, 92, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    S1 = "Chaves et al., Int J Exerc Sci 2020 · doi:10.70252/FDNB1158"
    if i == 0:
        pill(ctx, "MISMO TRABAJO · 8 SEMANAS", W / 2, 214, CY, k, 30)
        title(ctx, "¿PLANO O INCLINADO?", WH, 380, 96, k)
    elif i == 1:
        pill(ctx, "ANATOMÍA DEL PECHO", W / 2, 214, UP, k, 30, filled=True)
        title(ctx, "2 PORCIONES DEL PECTORAL", WH, 380, 86, k)
        note(ctx, "ESQUEMA DEL PECTORAL MAYOR, DE FRENTE", k, 1092)
    elif i == 2:
        pill(ctx, "ENSAYO ALEATORIZADO · BRASIL", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "PLANO VS. INCLINADO", WH, 380, 90, k)
        note(ctx, "SIN EXPERIENCIA · 1 DÍA POR SEMANA · 4–6 SERIES DE 8–12 · MÁQUINA SMITH", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 3:
        pill(ctx, "GROSOR POR ECOGRAFÍA · 8 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "EL PECHO ALTO", UP, 380, 96, k)
        note(ctx, "MEDIDO EN EL 2.º ESPACIO ENTRE COSTILLAS · ESQUEMA", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 4:
        pill(ctx, "3.er Y 5.º ESPACIO ENTRE COSTILLAS", W / 2, 214, ST, k, 30, filled=True)
        title(ctx, "PECHO MEDIO Y BAJO", ST, 380, 92, k)
        note(ctx, "SIN DIFERENCIA SIGNIFICATIVA ENTRE LOS GRUPOS", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 5:
        pill(ctx, "FUERZA ISOMÉTRICA · 8 SEMANAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "FUERZA: EMPATE", WH, 380, 96, k)
        note(ctx, "SIN DIFERENCIA ENTRE GRUPOS · SUBIDA PROMEDIO EN KG-FUERZA", k, 1092)
        src(ctx, S1, k, 1130)
    elif i == 6:
        pill(ctx, "OJO CON EL TAMAÑO", W / 2, 214, RD, k, 30, filled=True)
        title(ctx, "OTROS ESTUDIOS COINCIDEN", WH, 380, 86, k)
        note(ctx, "ACTIVACIÓN (EMG) EN ESQUEMA · ALBARELLO 2022 (45°) · CHERNOV 2025 (32° Y 43° > 20°)", k, 1092)
        src(ctx, "doi:10.1016/j.jelekin.2022.102722 · doi:10.24018/ejsport.2025.4.5.255", k, 1130)
    elif i == 7:
        pill(ctx, "EN TU RUTINA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "¿QUÉ HAGO EL LUNES?", WH, 380, 92, k)
        src(ctx, "Chaves 2020 · Albarello 2022 · Chernov 2025", k, 1130)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 83 · PRESS PLANO VS. INCLINADO")
