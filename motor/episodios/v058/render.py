"""v058 · ¿Tu músculo recuerda? Memoria muscular tras una pausa (APUESTA ANTES DE LA RESPUESTA,
serie TU CUERPO TE SORPRENDE / MEMORIA MUSCULAR · paleta violeta noche + magenta + ámbar vuelta + verde entrena)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.45, 0.82)   # magenta


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.11, 0.05, 0.17], [0.018, 0.008, 0.035])
from engine_ext import *
CY = ACC
TR = GR                   # entrenar (verde)
PA = RD                   # pausa (rojo)
BK = AM                   # vuelta (ámbar)
NV = (0.45, 0.80, 1.0)    # novatos / sin pausa (celeste)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072):
    text(ctx, s, W / 2, y, F_MONO, 21, AM, k, align="center", bold=True)


def muscle(ctx, cx, cy, L, T, col, a, t=0.0):
    """vientre muscular en huso con tendones y estrías"""
    if a <= 0: return
    hl = L / 2
    ctx.new_path()
    ctx.move_to(cx - hl, cy)
    ctx.curve_to(cx - hl * 0.55, cy - T, cx + hl * 0.55, cy - T, cx + hl, cy)
    ctx.curve_to(cx + hl * 0.55, cy + T, cx - hl * 0.55, cy + T, cx - hl, cy)
    ctx.close_path()
    ctx.set_source_rgba(*col, 0.14 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(5); ctx.stroke()
    for j in range(-3, 4):
        f = j / 4
        ctx.new_path(); ctx.move_to(cx - hl * 0.8, cy + f * T * 0.25)
        ctx.curve_to(cx - hl * 0.3, cy + f * T * 0.95, cx + hl * 0.3, cy + f * T * 0.95, cx + hl * 0.8, cy + f * T * 0.25)
        ctx.set_source_rgba(*col, (0.30 + 0.15 * math.sin(t * 4 + j)) * a); ctx.set_line_width(2); ctx.stroke()
    for sx in (-1, 1):
        ctx.move_to(cx + sx * hl, cy); ctx.line_to(cx + sx * (hl + 70), cy)
        ctx.set_source_rgba(*WH, 0.7 * a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def prt(x):
    """grupo con pausa (esquema): sube 0-10, baja 10-20, sube rápido 20-25, sigue 25-30"""
    w = x * 30
    if w <= 10: return 0.10 + 0.45 * ease(w / 10 * 0.9 + 0.1) * (w / 10) ** 0.6
    if w <= 20: return 0.55 - 0.23 * ((w - 10) / 10) ** 0.8
    if w <= 25: return 0.32 + 0.31 * ((w - 20) / 5) ** 0.7
    return 0.63 + 0.12 * ((w - 25) / 5)


def crt(x):
    """grupo sin pausa (esquema): 10 semanas sin entrenar, luego 20 de entrenamiento"""
    w = x * 30
    if w <= 10: return 0.10
    return 0.10 + 0.65 * ((w - 10) / 20) ** 0.75


CH = dict(x0=190, y0=540, w=700, h=400)


def chart(ctx, k, up_p, up_c, a):
    x0, y0, w, h = CH["x0"], CH["y0"], CH["w"], CH["h"]
    # franjas de fases
    for (f0, f1, col, lab) in ((0, 1 / 3, TR, "ENTRENA"), (1 / 3, 2 / 3, PA, "PAUSA"), (2 / 3, 1, BK, "VUELVE")):
        ctx.rectangle(x0 + f0 * w, y0, (f1 - f0) * w, h); ctx.set_source_rgba(*col, 0.07 * a * k); ctx.fill()
        text(ctx, lab, x0 + (f0 + f1) / 2 * w, y0 + 34, F_MONO, 22, col, a * k, align="center", bold=True)
    series = []
    if up_c > 0: series.append((crt, NV, up_c, False))
    if up_p > 0: series.append((prt, BK, up_p, True))
    line_chart(ctx, x0, y0, w, h, series, [(0, "0"), (1 / 3, "10"), (2 / 3, "20"), (1, "30 SEM")], None, "MÚSCULO", a * k)


def card(ctx, x, y, w, h, head, body, col, a):
    if a <= 0: return
    rrect(ctx, x - w / 2, y, w, h, 22); ctx.set_source_rgba(*col, 0.10 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(3); ctx.stroke()
    text(ctx, head, x, y + 58, F_BIG, 48, col, a, align="center")
    for j, s in enumerate(body):
        sz = fit_size(ctx, s, F_MONO, 26, w - 40, True)
        text(ctx, s, x, y + 112 + j * 38, F_MONO, sz, WH, a, align="center", bold=True)


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        sh = ease((u - 1.0) / 2.0)
        muscle(ctx, 540, 720, 560, 170 - 70 * sh, TR if sh < 0.5 else PA, k, t)
        kp = ease((u - 0.9) / 0.4)
        text(ctx, "MESES SIN ENTRENAR", 540, 960, F_MONO, 30, PA, kp, align="center", bold=True)
        kq = easeb((u - lt(0) - 3.0) / 0.5)
        if kq > 0:
            ctx.save(); ctx.translate(540, 760); ctx.scale(kq, kq)
            text(ctx, "?", 0, 0, F_BIG, 230, AM, 0.95, align="center"); ctx.restore()
    elif i == 1:
        for j, (lab, col, x) in enumerate((("SÍ", GR, 330), ("NO", RD, 750))):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 740); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 150, 0, 6.283); ctx.set_source_rgba(*col, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            text(ctx, lab, 0, 55, F_BIG, 150, col, 1, align="center"); ctx.restore()
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL FINAL" + cur, 540, 990, F_MONO, 34, AM, ease((u - 0.8) / 0.4), align="center", bold=True)
    elif i == 2:
        x0, x1, y = 170, 910, 760
        segs = ((0, TR, "ENTRENA", "10 SEM"), (1, PA, "PAUSA", "10 SEM"), (2, BK, "VUELVE", "10 SEM"))
        sw = (x1 - x0) / 3
        for j, col, lab, n in segs:
            kk = ease((u - lt(2) - 0.6 - j * 1.1) / 0.6)
            if kk <= 0: continue
            xs = x0 + j * sw + 6
            rrect(ctx, xs, y - 60, (sw - 12) * kk, 120, 18); ctx.set_source_rgba(*col, 0.22); ctx.fill_preserve()
            ctx.set_source_rgba(*col, 1); ctx.set_line_width(4); ctx.stroke()
            text(ctx, lab, xs + (sw - 12) / 2, y - 92, F_MONO, 28, col, kk, align="center", bold=True)
            text(ctx, n, xs + (sw - 12) / 2, y + 18, F_BIG, 54, WH, kk, align="center")
        for j in range(4):
            xx = x0 + j * sw
            ctx.move_to(xx, y + 80); ctx.line_to(xx, y + 100); ctx.set_source_rgba(*MU, k); ctx.set_line_width(3); ctx.stroke()
            text(ctx, str(j * 10), xx, y + 140, F_MONO, 24, MU, k, align="center")
        kn = ease((u - 0.3) / 0.5)
        text(ctx, "ADULTOS SIN EXPERIENCIA · 2 SESIONES/SEMANA", 540, 1000, F_MONO, 24, WH, kn, align="center", bold=True)
    elif i == 3:
        chart(ctx, k, (1 / 3) + (1 / 3) * ease((u - 0.4) / 2.6), 0, 1)
        kd = ease((u - 2.6) / 0.5)
        if kd > 0:
            x = CH["x0"] + CH["w"] * 0.62; yy = CH["y0"] + CH["h"] - prt(0.62) * CH["h"]
            arrow_dn(ctx, x + 40, yy - 120, yy - 30, PA, kd)
    elif i == 4:
        vbars(ctx, [("VUELVEN\n5 SEMANAS", 0.85, BK), ("NOVATOS\n5 SEMANAS", 0.48, NV)], 220, 920, 240, 160, 330, clamp((u - 0.3) / 2.4), 1, 26)
        kv = easeb((u - lt(4) - 2.8) / 0.5)
        if kv > 0:
            ctx.save(); ctx.translate(340, 565); ctx.scale(kv, kv)
            text(ctx, "MÁS RÁPIDO", 0, 0, F_BIG, 52, BK, 1, align="center"); ctx.restore()
    elif i == 5:
        chart(ctx, 1, 1 / 3 + (2 / 3) * ease((u - 0.2) / 1.6), ease((u - 0.2) / 1.6), 1)
        ke = easeb((u - 2.0) / 0.5)
        if ke > 0:
            x = CH["x0"] + CH["w"]; yy = CH["y0"] + CH["h"] - 0.75 * CH["h"]
            ctx.new_path(); ctx.arc(x, yy, 34 * ke, 0, 6.283); ctx.set_source_rgba(*WH, 0.9); ctx.set_line_width(5); ctx.stroke()
        kl = ease((u - 0.6) / 0.5)
        ctx.new_path(); ctx.move_to(250, 1010); ctx.line_to(310, 1010); ctx.set_source_rgba(*BK, kl); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "CON PAUSA", 325, 1020, F_MONO, 24, BK, kl, bold=True)
        ctx.new_path(); ctx.move_to(580, 1010); ctx.line_to(640, 1010); ctx.set_source_rgba(*NV, kl); ctx.set_line_width(6); ctx.stroke()
        text(ctx, "SIN PAUSA", 655, 1020, F_MONO, 24, NV, kl, bold=True)
    elif i == 6:
        cx, cy, L = 540, 740, 780
        th = 190 - 80 * ease((u - lt(6) - 3.6) / 1.4)
        rrect(ctx, cx - L / 2, cy - th / 2, L, th, th / 2)
        ctx.set_source_rgba(*CY, 0.13 * k); ctx.fill_preserve(); ctx.set_source_rgba(*CY, 0.95 * k); ctx.set_line_width(4); ctx.stroke()
        for j in range(5):
            xx = cx - L / 2 + 70 + j * (L - 140) / 4
            ctx.new_path(); ctx.save(); ctx.translate(xx, cy - th / 2 + 26); ctx.scale(1.6, 1); ctx.arc(0, 0, 11, 0, 6.283); ctx.restore()
            ctx.set_source_rgba(*NV, 0.9 * k); ctx.fill()
        n_new = int(clamp((u - 0.6) / 2.0) * 5)
        for j in range(5):
            if j >= n_new: continue
            xx = cx - L / 2 + 140 + j * (L - 280) / 4
            pul = 0.75 + 0.25 * math.sin(t * 5 + j)
            ctx.new_path(); ctx.save(); ctx.translate(xx, cy + th / 2 - 26); ctx.scale(1.6, 1); ctx.arc(0, 0, 13, 0, 6.283); ctx.restore()
            ctx.set_source_rgba(*AM, pul * k); ctx.fill()
        ph = "AL ENTRENAR: + NÚCLEOS" if u < lt(6) + 3.4 else "16 SEMANAS SIN ENTRENAR"
        pc = TR if u < lt(6) + 3.4 else PA
        text(ctx, ph, 540, 960, F_MONO, 30, pc, k, align="center", bold=True)
        ks = ease((u - lt(6) - 4.4) / 0.5)
        text(ctx, "LOS NÚCLEOS SIGUEN AHÍ", 540, 1012, F_MONO, 28, AM, ks, align="center", bold=True)
    elif i == 7:
        card(ctx, 330, 500, 400, 250, "2019", ["PIERNA YA ENTRENADA:", "SIN VENTAJA CLARA"], NV, k)
        card(ctx, 750, 500, 400, 250, "2024", ["NÚCLEOS:", "SE MANTIENEN"], BK, ease((u - 0.4) / 0.4))
        kc = easeb((u - lt(7) - 2.6) / 0.5)
        if kc > 0:
            ctx.save(); ctx.translate(540, 900); ctx.scale(kc, kc)
            ctx.new_path(); ctx.arc(0, 0, 80, 0, 6.283); ctx.set_source_rgba(*GR, 0.16); ctx.fill_preserve(); ctx.set_source_rgba(*GR, 1); ctx.set_line_width(6); ctx.stroke()
            ctx.move_to(-36, 2); ctx.line_to(-8, 30); ctx.line_to(40, -28); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            ctx.restore()
            text(ctx, "VUELVE", 540, 1040, F_BIG, 60, GR, kc, align="center")
    elif i == 8:
        muscle(ctx, 540, 640, 440, 120, BK, k, t)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 120, CY, 1, align="center"); ctx.restore()


def arrow_dn(ctx, x, y0, y1, col, a):
    ctx.move_to(x, y0); ctx.line_to(x, y1); ctx.set_source_rgba(*col, a); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.move_to(x - 22, y1 - 22); ctx.line_to(x, y1); ctx.line_to(x + 22, y1 - 22); ctx.stroke()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "TU CUERPO · MÚSCULO", W / 2, 214, CY, k, 30)
        title(ctx, "¿TU MÚSCULO RECUERDA?", WH, 380, 100, k)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿VUELVE MÁS RÁPIDO?", WH, 380, 100, k)
    elif i == 2:
        pill(ctx, "ENSAYO ALEATORIZADO · FINLANDIA", W / 2, 214, TR, k, 28, filled=True)
        title(ctx, "10 + 10 + 10 SEMANAS", WH, 380, 100, k)
        src(ctx, "Halonen et al., Scand J Med Sci Sports 2024 · doi:10.1111/sms.14739", k, 1110)
    elif i == 3:
        pill(ctx, "DURANTE LA PAUSA", W / 2, 214, PA, k, 30, filled=True)
        title(ctx, "PERDIERON PARTE", WH, 380, 100, k)
        note(ctx, "ESQUEMA · CURVA ILUSTRATIVA", k, 1072)
        src(ctx, "Fuerza y grosor muscular bajaron en la pausa · Halonen et al. 2024", k, 1110)
    elif i == 4:
        pill(ctx, "AL VOLVER", W / 2, 214, BK, k, 30, filled=True)
        title(ctx, "RECUPERARON RÁPIDO", WH, 380, 96, k)
        note(ctx, "ESQUEMA · ALTURAS ILUSTRATIVAS", k, 1072)
        src(ctx, "Semanas 1-5 de vuelta vs. semanas 1-5 de novatos · Halonen et al. 2024", k, 1110)
    elif i == 5:
        pill(ctx, "A LAS 30 SEMANAS", W / 2, 214, NV, k, 30, filled=True)
        title(ctx, "MISMO RESULTADO", WH, 380, 100, k)
        note(ctx, "ESQUEMA · 20 SEMANAS DE ENTRENAMIENTO EN AMBOS", k, 1072)
        src(ctx, "Halonen, Gabriel, Kelahaara, Ahtiainen y Hulmi · Scand J Med Sci Sports 2024", k, 1110)
    elif i == 6:
        pill(ctx, "FIBRA MUSCULAR", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "LOS NÚCLEOS SE QUEDAN", WH, 380, 92, k)
        note(ctx, "ESQUEMA", k, 1072)
        src(ctx, "Cumming et al., J Physiol 2024 · doi:10.1113/JP285675", k, 1110)
    elif i == 7:
        pill(ctx, "LA EVIDENCIA", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "AÚN SE DISCUTE", WH, 380, 100, k)
        src(ctx, "Psilander et al., J Appl Physiol 2019 · Cumming et al., J Physiol 2024", k, 1110)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 58 · MEMORIA MUSCULAR")
