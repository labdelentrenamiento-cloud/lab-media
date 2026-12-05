"""v059 · ¿Saltas más después de una sentadilla pesada? Potenciación (PAPE) (APUESTA ANTES DE LA RESPUESTA,
serie TU CUERPO TE SORPRENDE / RENDIMIENTO · paleta vino noche + naranja + verde lima potencia + rojo fatiga + ámbar)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.58, 0.26)   # naranja


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.16, 0.05, 0.07], [0.03, 0.008, 0.016])
from engine_ext import *
CY = ACC
PO = (0.70, 1.0, 0.35)    # potencia / mejora (lima)
FA = RD                   # fatiga (rojo)
AC = AM                   # activación (ámbar)
BL = (0.45, 0.80, 1.0)    # línea base (celeste)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072):
    text(ctx, s, W / 2, y, F_MONO, 21, AM, k, align="center", bold=True)


def athlete(ctx, cx, foot_y, s, bend, lift, col, a, bar=False):
    """figura holográfica: bend 0 = de pie, 1 = sentadilla; lift = altura del salto (px)"""
    if a <= 0: return
    fy = foot_y - lift
    L, T = 135 * s, 190 * s
    a1 = 0.08 + 0.85 * bend; a2 = 0.08 + 1.25 * bend
    knee = (cx + math.sin(a1) * L, fy - math.cos(a1) * L)
    hip = (knee[0] - math.sin(a2) * L, knee[1] - math.cos(a2) * L)
    lean = 0.08 + 0.55 * bend
    sh = (hip[0] + math.sin(lean) * T, hip[1] - math.cos(lean) * T)
    head = (sh[0] + math.sin(lean) * 50 * s, sh[1] - math.cos(lean) * 50 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(16 * s)
    for sx in (-1, 1):
        o = sx * 10 * s
        ctx.move_to(cx + o - 30 * s, fy); ctx.line_to(cx + o + 20 * s, fy)
        ctx.move_to(cx + o, fy); ctx.line_to(knee[0] + o, knee[1]); ctx.line_to(hip[0] + o, hip[1]); ctx.stroke()
    ctx.move_to(*hip); ctx.line_to(*sh); ctx.stroke()
    ctx.new_path(); ctx.arc(head[0], head[1], 30 * s, 0, 6.283)
    ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(6 * s); ctx.stroke()
    if bar:
        bx, by = sh[0] - 6 * s, sh[1] + 6 * s
        ctx.move_to(bx - 170 * s, by); ctx.line_to(bx + 170 * s, by); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(10 * s); ctx.stroke()
        for sx in (-1, 1):
            rrect(ctx, bx + sx * 150 * s - 14 * s, by - 60 * s, 28 * s, 120 * s, 8 * s)
            ctx.set_source_rgba(*CY, 0.3 * a); ctx.fill_preserve(); ctx.set_source_rgba(*CY, a); ctx.set_line_width(4); ctx.stroke()
    else:
        ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(14 * s)
        arm = -1.2 + 2.6 * (1 - bend) if lift > 0 else 0.5 + 0.6 * bend
        ctx.move_to(*sh); ctx.line_to(sh[0] + math.sin(arm) * 130 * s, sh[1] + math.cos(arm) * 130 * s); ctx.stroke()


def ruler(ctx, x, y_floor, h, a, marks=True):
    """regla vertical de altura de salto"""
    ctx.move_to(x, y_floor); ctx.line_to(x, y_floor - h); ctx.set_source_rgba(*CY, 0.7 * a); ctx.set_line_width(4); ctx.stroke()
    if marks:
        for j in range(0, 11):
            yy = y_floor - j * h / 10
            ctx.move_to(x, yy); ctx.line_to(x + (28 if j % 5 == 0 else 14), yy); ctx.set_source_rgba(*CY, 0.6 * a); ctx.set_line_width(3); ctx.stroke()


def jump_bar(ctx, x, y_floor, w, hmax, v, col, a, label=None):
    if a <= 0: return
    hh = hmax * v
    rrect(ctx, x - w / 2, y_floor - hh, w, hh, 16); ctx.set_source_rgba(*col, 0.22 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(4); ctx.stroke()
    if label: text(ctx, label, x, y_floor + 44, F_MONO, 26, col, a, align="center", bold=True)


def baseline(ctx, x0, x1, y, a, lab="TU SALTO NORMAL"):
    if a <= 0: return
    ctx.set_dash([18, 12]); ctx.move_to(x0, y); ctx.line_to(x1, y)
    ctx.set_source_rgba(*BL, 0.9 * a); ctx.set_line_width(4); ctx.stroke(); ctx.set_dash([])
    text(ctx, lab, x0, y - 16, F_MONO, 22, BL, a, bold=True)


def mini_clock(ctx, cx, cy, r, frac, col, a, lab):
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283); ctx.set_source_rgba(*col, 0.10 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(5); ctx.stroke()
    if frac > 0:
        ctx.new_path(); ctx.move_to(cx, cy); ctx.arc(cx, cy, r - 12, -math.pi / 2, -math.pi / 2 + 6.283 * frac); ctx.close_path()
        ctx.set_source_rgba(*col, 0.35 * a); ctx.fill()
    ang = -math.pi / 2 + 6.283 * frac
    ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(ang) * (r - 18), cy + math.sin(ang) * (r - 18))
    ctx.set_source_rgba(*WH, a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    text(ctx, lab, cx, cy + r + 52, F_BIG, 50, col, a, align="center")


def fat(x):  return 0.85 * math.exp(-x / 0.16)           # fatiga: se va rápido (esquema)
def act(x):  return 0.62 * math.exp(-x / 0.75)           # activación: dura más (esquema)
def net(x):  return clamp(0.42 + act(x) - fat(x), 0, 1)  # rendimiento neto (U invertida)
def fatc(x): return 0.10 + fat(x) * 0.85
def actc(x): return 0.10 + act(x) * 0.85


def card(ctx, x, y, w, h, head, body, big_s, col, a):
    if a <= 0: return
    rrect(ctx, x - w / 2, y, w, h, 22); ctx.set_source_rgba(*col, 0.10 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
    for j, s in enumerate(head):
        sz = fit_size(ctx, s, F_MONO, 26, w - 40, True)
        text(ctx, s, x, y + 56 + j * 36, F_MONO, sz, WH, a, align="center", bold=True)
    text(ctx, big_s, x, y + 230, F_BIG, 110, col, a, align="center")
    text(ctx, body, x, y + 290, F_MONO, 24, col, a, align="center", bold=True)


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        # sentadilla con barra -> salto
        if u < lt(0) + 2.4:
            b = 0.5 + 0.5 * math.sin(u * 3.2 - 1.5)
            athlete(ctx, 420, 1030, 0.95, b, 0, CY, k, bar=True)
            text(ctx, "SENTADILLA PESADA", 420, 1088, F_MONO, 28, CY, k, align="center", bold=True)
        else:
            ph = (u - lt(0) - 2.4) % 1.6 / 1.6
            lift = max(0, math.sin(ph * math.pi)) * 90 if ph < 1 else 0
            athlete(ctx, 420, 1030, 0.85, 0.1 if lift > 0 else 0.5, lift, PO, 1)
            text(ctx, "Y SALTAS", 420, 1088, F_MONO, 28, PO, 1, align="center", bold=True)
            ruler(ctx, 760, 1030, 440, 1)
            kq = easeb((u - lt(0) - 3.0) / 0.5)
            if kq > 0:
                ctx.save(); ctx.translate(840, 760); ctx.scale(kq, kq)
                text(ctx, "?", 0, 0, F_BIG, 230, AM, 0.95, align="center"); ctx.restore()
    elif i == 1:
        for j, (lab, col, x, up) in enumerate((("MÁS", PO, 320, True), ("MENOS", FA, 760, False))):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 720); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 170, 0, 6.283); ctx.set_source_rgba(*col, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            sg = 1 if up else -1
            ctx.move_to(0, -60 * sg - 40); ctx.line_to(0, 20 * sg - 40); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            ctx.move_to(-30, -30 * sg - 40); ctx.line_to(0, -60 * sg - 40); ctx.line_to(30, -30 * sg - 40); ctx.stroke()
            text(ctx, lab, 0, 105, F_BIG, 64, col, 1, align="center"); ctx.restore()
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL FINAL" + cur, 540, 1000, F_MONO, 34, AM, ease((u - 0.8) / 0.4), align="center", bold=True)
    elif i == 2:
        mini_clock(ctx, 300, 700, 120, 0.12 * ease((u - 0.3) / 1.0), FA, k, "0–1 MIN")
        baseline(ctx, 520, 900, 620, k)
        v = 0.75 - 0.12 * ease((u - 1.0) / 1.6)
        jump_bar(ctx, 710, 960, 170, 450, v, FA, k, "TU SALTO")
        kd = ease((u - 2.4) / 0.5)
        if kd > 0:
            x = 830; ctx.move_to(x, 600); ctx.line_to(x, 660); ctx.set_source_rgba(*FA, kd); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            ctx.move_to(x - 20, 640); ctx.line_to(x, 662); ctx.line_to(x + 20, 640); ctx.stroke()
    elif i == 3:
        fr = 4 / 12 + (3 / 12) * ease((u - 0.4) / 2.4)
        mn = 4 + int(3 * ease((u - 0.4) / 2.4) + 0.001)
        mini_clock(ctx, 300, 700, 120, fr, PO, k, f"{mn} MIN")
        baseline(ctx, 520, 900, 620, k)
        v = 0.63 + 0.17 * ease((u - 0.8) / 2.0)
        jump_bar(ctx, 710, 960, 170, 450, v, PO, k, "TU SALTO")
        kd = ease((u - 2.6) / 0.5)
        if kd > 0:
            x = 830; ctx.move_to(x, 640); ctx.line_to(x, 570); ctx.set_source_rgba(*PO, kd); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            ctx.move_to(x - 20, 592); ctx.line_to(x, 568); ctx.line_to(x + 20, 592); ctx.stroke()
    elif i == 4:
        up = clamp((u - 0.2) / 2.2)
        series = [(fatc, FA, up, False), (actc, AC, up, False)]
        kn = clamp((u - lt(4) - 2.6) / 1.2)
        if kn > 0: series.append((net, PO, kn, True))
        line_chart(ctx, 200, 520, 680, 400, series, [(0, "0"), (0.5, "5"), (1, "10 MIN")], None, None, 1)
        kl = ease((u - 0.4) / 0.5)
        for j, (lab, col) in enumerate((("CANSANCIO", FA), ("ACTIVACIÓN", AC), ("TU SALTO", PO))):
            aa = kl if j < 2 else ease((u - lt(4) - 2.6) / 0.5)
            x = 210 + j * 240
            ctx.new_path(); ctx.move_to(x, 1010); ctx.line_to(x + 44, 1010); ctx.set_source_rgba(*col, aa); ctx.set_line_width(6); ctx.stroke()
            text(ctx, lab, x + 56, 1019, F_MONO, 22, col, aa, bold=True)
    elif i == 5:
        kk = ease((u - 0.2) / 0.6)
        big(ctx, "62", 330, 700, 210, CY, kk)
        text(ctx, "ESTUDIOS", 330, 760, F_MONO, 30, WH, kk, align="center", bold=True)
        k2 = ease((u - 0.8) / 0.6)
        big(ctx, "1.039", 750, 700, 170, CY, k2)
        text(ctx, "PERSONAS", 750, 760, F_MONO, 30, WH, k2, align="center", bold=True)
        # escala de efecto
        k3 = ease((u - lt(5) - 2.4) / 0.6)
        if k3 > 0:
            x0, x1, y = 190, 890, 900
            labs = (("TRIVIAL", MU), ("PEQUEÑO", PO), ("MODERADO", AM), ("GRANDE", FA))
            sw = (x1 - x0) / 4
            for j, (lab, col) in enumerate(labs):
                rrect(ctx, x0 + j * sw + 4, y, sw - 8, 40, 12); ctx.set_source_rgba(*col, (0.55 if j == 1 else 0.15) * k3); ctx.fill()
                text(ctx, lab, x0 + j * sw + sw / 2, y + 86, F_MONO, 22, col, k3 * (1 if j == 1 else 0.6), align="center", bold=True)
            mx = x0 + sw * 1.5
            ctx.move_to(mx, y - 8); ctx.line_to(mx - 18, y - 38); ctx.line_to(mx + 18, y - 38); ctx.close_path(); ctx.set_source_rgba(*WH, k3); ctx.fill()
    elif i == 6:
        vbars(ctx, [("SIN\nENTRENAR", 0.14 / 0.81, MU), ("ENTRE-\nNADOS", 0.29 / 0.81, AC), ("ATLETAS", 1.0, PO)], 200, 930, 200, 40, 380, clamp((u - 0.3) / 2.0), 1, 26)
        for j, v in enumerate(("0,14", "0,29", "0,81")):
            hv = (0.14, 0.29, 0.81)[j] / 0.81 * 380
            kk = ease((u - 0.9 - j * 0.3) / 0.5)
            text(ctx, v, 300 + j * 240, 930 - hv * ease((u - 0.3 - j * 0.3) / 1.4) - 20, F_BIG, 54, WH, kk, align="center")
    elif i == 7:
        card(ctx, 320, 520, 420, 340, ["CALENTAMIENTO", "SOLO SUAVE"], "VENTAJA PEQUEÑA", "0,16", PO, k)
        card(ctx, 760, 520, 420, 340, ["CON ESFUERZOS", "INTENSOS"], "CASI NADA EXTRA", "0,01", FA, ease((u - lt(7) - 2.4) / 0.5))
        kc = ease((u - lt(7) - 3.2) / 0.5)
        text(ctx, "TAMAÑO DEL EFECTO EXTRA", 540, 920, F_MONO, 26, AM, kc, align="center", bold=True)
    elif i == 8:
        athlete(ctx, 540, 880, 0.62, 0.1, 30 + 30 * abs(math.sin(t * 3)), PO, k)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 120, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "TU CUERPO · RENDIMIENTO", W / 2, 214, CY, k, 30)
        title(ctx, "¿SALTAS MÁS O MENOS?", WH, 380, 100, k)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿MÁS ALTO O MÁS BAJO?", WH, 380, 100, k)
    elif i == 2:
        pill(ctx, "JUSTO DESPUÉS", W / 2, 214, FA, k, 30, filled=True)
        title(ctx, "UN POCO MENOS", WH, 380, 100, k)
        note(ctx, "ESQUEMA · ALTURAS ILUSTRATIVAS", k, 1072)
        src(ctx, "19 ensayos · 0–1 min: efecto −0,33 · Chen, Su y Yang, Front Physiol 2023", k, 1110)
    elif i == 3:
        pill(ctx, "ESPERA UNOS MINUTOS", W / 2, 214, PO, k, 30, filled=True)
        title(ctx, "MEJORA UN POCO", WH, 380, 100, k)
        note(ctx, "ESQUEMA · ALTURAS ILUSTRATIVAS", k, 1072)
        src(ctx, "4–7 min: efecto +0,31 · Chen et al., Front Physiol 2023 · doi:10.3389/fphys.2023.1202789", k, 1110)
    elif i == 4:
        pill(ctx, "POR QUÉ PASA", W / 2, 214, AC, k, 30, filled=True)
        title(ctx, "LA FATIGA SE VA PRIMERO", WH, 380, 90, k)
        note(ctx, "ESQUEMA · CURVAS ILUSTRATIVAS", k, 1072)
        src(ctx, "Equilibrio potenciación-fatiga · Tillin y Bishop, Sports Med 2009", k, 1110)
    elif i == 5:
        pill(ctx, "METAANÁLISIS 2025", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "EFECTO PEQUEÑO", WH, 380, 100, k)
        src(ctx, "Xu, Blazevich, Boullosa et al., Sports Med 2025 · doi:10.1007/s40279-024-02170-6", k, 1110)
    elif i == 6:
        pill(ctx, "QUIÉN GANA MÁS", W / 2, 214, PO, k, 30, filled=True)
        title(ctx, "MÁS ENTRENADO, MÁS EFECTO", WH, 380, 86, k)
        note(ctx, "TAMAÑO DEL EFECTO EN POTENCIA", k, 1072)
        src(ctx, "Wilson et al., J Strength Cond Res 2013 (32 estudios) · Xu et al. 2025", k, 1110)
    elif i == 7:
        pill(ctx, "OJO", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿YA CALIENTAS BIEN?", WH, 380, 100, k)
        src(ctx, "Según el calentamiento previo · Xu et al., Sports Med 2025 (62 estudios)", k, 1110)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 59 · POTENCIACIÓN")
