"""v066 · ¿Lo que te dices al entrenar cambia cuánto rindes? (diálogo interno / self-talk + APUESTA "¿TÚ o YO?",
serie TU CEREBRO EN EL GYM · paleta grafito azul + rosa voz + menta + ámbar)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.45, 0.74)   # rosa voz


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.055, 0.085, 0.125], [0.010, 0.016, 0.028])
from engine_ext import *
CY = ACC
VO = (1.0, 0.45, 0.74)    # voz "tú" (rosa)
MI = (0.42, 1.0, 0.74)    # menta ("yo" / mejora)
SB = (0.45, 0.78, 1.0)    # celeste (cerebro)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def head(ctx, cx, cy, s, col, a, fill=0.06):
    """cabeza de perfil mirando a la derecha; (cx, cy) = centro del cráneo"""
    if a <= 0: return
    ctx.new_path()
    ctx.move_to(cx - 40 * s, cy + 230 * s)                     # nuca/cuello
    ctx.curve_to(cx - 40 * s, cy + 170 * s, cx - 150 * s, cy + 130 * s, cx - 150 * s, cy)
    ctx.curve_to(cx - 150 * s, cy - 120 * s, cx - 60 * s, cy - 170 * s, cx + 20 * s, cy - 170 * s)
    ctx.curve_to(cx + 120 * s, cy - 170 * s, cx + 160 * s, cy - 90 * s, cx + 150 * s, cy - 20 * s)
    ctx.line_to(cx + 190 * s, cy + 50 * s)                       # nariz
    ctx.line_to(cx + 155 * s, cy + 62 * s)
    ctx.line_to(cx + 160 * s, cy + 92 * s)                       # boca
    ctx.line_to(cx + 150 * s, cy + 100 * s)
    ctx.curve_to(cx + 150 * s, cy + 140 * s, cx + 120 * s, cy + 150 * s, cx + 70 * s, cy + 150 * s)
    ctx.line_to(cx + 60 * s, cy + 230 * s)
    ctx.set_source_rgba(*col, fill * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()


def waves(ctx, x, y, t, col, a, n=3, r0=30, dr=34, rate=1.6, ang=0.6):
    """ondas de voz que salen de (x, y) hacia la derecha"""
    if a <= 0: return
    for j in range(n):
        ph = (t * rate + j / n) % 1.0
        r = r0 + ph * dr * n
        ctx.new_path(); ctx.arc(x, y, r, -ang, ang)
        ctx.set_source_rgba(*col, a * (1 - ph)); ctx.set_line_width(6); ctx.stroke()


def bubble(ctx, cx, cy, w, h, col, a, label, tail=-1, size=44, fill=0.12):
    if a <= 0: return
    x0 = cx - w / 2; y0 = cy - h / 2
    rrect(ctx, x0, y0, w, h, h / 2.6)
    ctx.set_source_rgba(*col, fill * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    tx = cx + tail * w * 0.28
    ctx.move_to(tx - 22, y0 + h - 2); ctx.line_to(tx + tail * 34, y0 + h + 46); ctx.line_to(tx + 22, y0 + h - 2)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    sz = fit_size(ctx, label, F_BIG, size, w - 50)
    text(ctx, label, cx, cy + sz * 0.36, F_BIG, sz, WH, a, align="center")


def bike(ctx, cx, cy, s, t, col, a, speed=1.0):
    """bicicleta estática esquemática con ruedas que giran"""
    if a <= 0: return
    r = 70 * s
    for wx in (cx - 105 * s, cx + 105 * s):
        ctx.new_path(); ctx.arc(wx, cy, r, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
        for k in range(4):
            an = t * 6 * speed + k * math.pi / 4
            ctx.move_to(wx - r * 0.9 * math.cos(an), cy - r * 0.9 * math.sin(an)); ctx.line_to(wx + r * 0.9 * math.cos(an), cy + r * 0.9 * math.sin(an))
        ctx.set_source_rgba(*col, 0.4 * a); ctx.set_line_width(2.5); ctx.stroke()
    px, py = cx - 10 * s, cy            # pedalier
    ctx.move_to(cx - 105 * s, cy); ctx.line_to(px, py); ctx.line_to(cx - 40 * s, cy - 110 * s); ctx.line_to(cx - 105 * s, cy)
    ctx.move_to(px, py); ctx.line_to(cx + 70 * s, cy - 100 * s); ctx.line_to(cx - 40 * s, cy - 110 * s)
    ctx.move_to(cx + 70 * s, cy - 100 * s); ctx.line_to(cx + 105 * s, cy)
    ctx.move_to(cx + 70 * s, cy - 100 * s); ctx.line_to(cx + 80 * s, cy - 140 * s); ctx.line_to(cx + 115 * s, cy - 140 * s)
    ctx.move_to(cx - 70 * s, cy - 118 * s); ctx.line_to(cx - 15 * s, cy - 118 * s)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    an = t * 6 * speed
    ctx.move_to(px - 34 * s * math.cos(an), py - 34 * s * math.sin(an)); ctx.line_to(px + 34 * s * math.cos(an), py + 34 * s * math.sin(an))
    ctx.set_source_rgba(*AM, a); ctx.set_line_width(6); ctx.stroke()


def hbar(ctx, x0, y, wmax, frac, col, a, label, val, h=54):
    if a <= 0: return
    text(ctx, label, x0, y - 14, F_MONO, 24, WH, a, bold=True)
    rrect(ctx, x0, y, wmax, h, 12); ctx.set_source_rgba(*col, 0.08 * a); ctx.fill()
    if frac > 0.01:
        rrect(ctx, x0, y, wmax * frac, h, 12); ctx.set_source_rgba(*col, 0.85 * a); ctx.fill()
    text(ctx, val, x0 + wmax * frac + 16, y + h * 0.72, F_MONO, 28, col, a, bold=True)


def check(ctx, x, y, a, col=MI, r=30):
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 13, y + 2); ctx.line_to(x - 3, y + 13); ctx.line_to(x + 15, y - 11); ctx.stroke()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        head(ctx, 470, 720, 1.25, SB, k)
        brain(ctx, 445, 650, 0.55, t, ease((u - 0.3) / 0.5), col=SB, fire=0.4 + 0.5 * clamp((u - 1.0) / 2))
        kw = ease((u - 0.8) / 0.5)
        waves(ctx, 690, 835, t, VO, kw, n=3, r0=30, dr=30)
        kb = easeb((u - 1.6) / 0.5)
        bubble(ctx, 760, 520, 300, 120, VO, kb, "¡VAMOS!", tail=-1, size=58)
    elif i == 1:
        kl = easeb((u - 0.2) / 0.5); kr = easeb((u - 0.9) / 0.5)
        bubble(ctx, 300, 640, 360, 150, VO, kl, "TÚ PUEDES", tail=1, size=62)
        bubble(ctx, 780, 640, 360, 150, MI, kr, "YO PUEDO", tail=-1, size=62)
        kv = ease((u - 1.4) / 0.4)
        big(ctx, "VS", 540, 870, 110, AM, kv, 200)
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA TÚ O YO" + cur, 540, 1040, F_MONO, 34, AM, ease((u - 1.8) / 0.4), align="center", bold=True)
    elif i == 2:
        bike(ctx, 540, 640, 1.1, t, SB, k, speed=1.4)
        kb = ease((u - lt(2) - 1.2) / 0.5)
        g = clamp((u - lt(2) - 1.6) / 1.4)
        hbar(ctx, 200, 800, 560, 0.75 * kb, MU, kb, "ANTES", "637 s")
        hbar(ctx, 200, 910, 560, (0.75 + 0.135 * ease(g)) * kb, MI, kb, "CON FRASES DE ÁNIMO", "750 s" if g > 0.95 else "")
        kp = easeb((u - lt(2) - 3.4) / 0.5)
        if kp > 0:
            ctx.save(); ctx.translate(790, 560); ctx.scale(kp, kp)
            text(ctx, "+18 %", 0, 0, F_BIG, 110, AM, 1, align="center"); ctx.restore()
    elif i == 3:
        kg = ease((u - 0.1) / 0.5)
        v = 0.73 - 0.09 * ease(clamp((u - lt(3) - 0.6) / 1.4))
        gauge(ctx, 540, 760, 230, v, kg, col=MI)
        text(ctx, "ESFUERZO PERCIBIDO", 540, 860, F_MONO, 28, WH, kg, align="center", bold=True)
        kn = ease((u - lt(3) - 1.6) / 0.5)
        big(ctx, "7,3 → 6,4", 540, 990, 78, AM, kn)
    elif i == 4:
        kk = ease((u - 0.1) / 0.6)
        big(ctx, "33", 320, 700, 220, CY, kk, 300)
        text(ctx, "ENSAYOS", 320, 770, F_MONO, 30, WH, kk, align="center", bold=True)
        text(ctx, "1.848 PERSONAS", 320, 812, F_MONO, 24, MU, kk, align="center", bold=True)
        k2 = ease((u - lt(4) - 0.9) / 0.5)
        rrect(ctx, 590, 560, 330, 120, 22); ctx.set_source_rgba(*MI, 0.10 * k2); ctx.fill_preserve(); ctx.set_source_rgba(*MI, k2); ctx.set_line_width(4); ctx.stroke()
        text(ctx, "RINDIERON MÁS", 755, 610, F_MONO, 26, MI, k2, align="center", bold=True)
        text(ctx, "efecto moderado", 755, 650, F_MONO, 22, WH, k2, align="center")
        k3 = ease((u - lt(4) - 2.4) / 0.5)
        rrect(ctx, 590, 720, 330, 120, 22); ctx.set_source_rgba(*AM, 0.10 * k3); ctx.fill_preserve(); ctx.set_source_rgba(*AM, k3); ctx.set_line_width(4); ctx.stroke()
        text(ctx, "CERTEZA: BAJA", 755, 770, F_MONO, 26, AM, k3, align="center", bold=True)
        text(ctx, "faltan más ensayos", 755, 810, F_MONO, 22, WH, k3, align="center")
    elif i == 5:
        kl = ease((u - 0.2) / 0.5)
        bubble(ctx, 310, 560, 340, 120, MI, kl, "CODOS PEGADOS", tail=1, size=44)
        kr = ease((u - lt(5) - 2.4) / 0.5)
        bubble(ctx, 770, 560, 300, 120, VO, kr, "¡VAMOS!", tail=-1, size=52)
        g = ease(clamp((u - lt(5) - 0.6) / 1.2))
        base = 1010; mh = 260
        for x, val, col, lab, kk in ((310, 0.59, MI, "INSTRUCCIÓN", kl), (770, 0.36, VO, "ÁNIMO", kr)):
            if kk <= 0: continue
            hh = mh * val / 0.6 * (g if col == MI else ease(clamp((u - lt(5) - 2.6) / 1.0)))
            rrect(ctx, x - 70, base - hh, 140, hh, 14); ctx.set_source_rgba(*col, 0.85 * kk); ctx.fill()
            text(ctx, f"{val:.2f}".replace(".", ","), x, base - hh - 18, F_MONO, 30, col, kk, align="center", bold=True)
            text(ctx, lab, x, base + 40, F_MONO, 26, WH, kk, align="center", bold=True)
    elif i == 6:
        kb = ease((u - 0.1) / 0.5)
        bike(ctx, 300, 640, 0.75, t, VO, kb, speed=1.8)
        bubble(ctx, 300, 470, 150, 90, VO, easeb((u - 0.4) / 0.5), "TÚ", tail=-1, size=52)
        text(ctx, "16 CICLISTAS · 10 KM", 300, 770, F_MONO, 24, WH, kb, align="center", bold=True)
        text(ctx, "MÁS RÁPIDOS", 300, 808, F_MONO, 26, VO, kb, align="center", bold=True)
        k2 = ease((u - lt(6) - 3.6) / 0.5)
        big(ctx, "33", 770, 620, 140, CY, k2, 200)
        text(ctx, "ENSAYOS", 770, 670, F_MONO, 26, WH, k2, align="center", bold=True)
        k3 = easeb((u - lt(6) - 4.6) / 0.5)
        if k3 > 0:
            ctx.save(); ctx.translate(770, 800); ctx.scale(k3, k3)
            text(ctx, "TÚ ≈ YO", 0, 0, F_BIG, 92, AM, 1, align="center"); ctx.restore()
        ctx.move_to(540, 470); ctx.line_to(540, 830); ctx.set_source_rgba(*MU, 0.4 * k2); ctx.set_line_width(2); ctx.stroke()
    elif i == 7:
        kk = ease((u - 0.1) / 0.5)
        bubble(ctx, 540, 560, 520, 140, MI, kk, "EMPUJA EL SUELO", tail=-1, size=58)
        for j, s in enumerate(("CORTA", "CONCRETA", "EN TU SERIE DIFÍCIL")):
            kj = ease((u - lt(7) - 0.8 - j * 0.7) / 0.5)
            check(ctx, 300, 760 + j * 90, kj)
            text(ctx, s, 350, 772 + j * 90, F_MONO, 32, WH, kj, bold=True)
    elif i == 8:
        head(ctx, 470, 660, 0.95, SB, k)
        waves(ctx, 640, 750, t, VO, k, n=3, r0=26, dr=26)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 100, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "TU CEREBRO EN EL GYM", W / 2, 214, SB, k, 30)
        title(ctx, "¿TE HABLAS AL ENTRENAR?", WH, 380, 92, k)
        note(ctx, "ESQUEMA · DIÁLOGO INTERNO", k, 1120)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿DE TÚ O DE YO?", WH, 380, 100, k)
    elif i == 2:
        pill(ctx, "ENSAYO ALEATORIZADO", W / 2, 214, MI, k, 30, filled=True)
        title(ctx, "2 SEMANAS DE FRASES DE ÁNIMO", WH, 380, 80, k)
        note(ctx, "24 PERSONAS · TIEMPO HASTA AGOTARSE · CONTROL SIN CAMBIO", k, 1072)
        src(ctx, "Blanchfield et al., Med Sci Sports Exerc 2014 · doi:10.1249/MSS.0000000000000184", k, 1110)
    elif i == 3:
        pill(ctx, "A MITAD DE LA PRUEBA", W / 2, 214, MI, k, 30, filled=True)
        title(ctx, "SE SINTIÓ MÁS LIVIANO", WH, 380, 92, k)
        note(ctx, "ESQUEMA · PUNTAJE PROMEDIO DE ESFUERZO PERCIBIDO", k, 1072)
        src(ctx, "Blanchfield et al., Med Sci Sports Exerc 2014", k, 1110)
    elif i == 4:
        pill(ctx, "METAANÁLISIS 2026", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "HABLARTE BIEN SÍ SUMA", WH, 380, 92, k)
        note(ctx, "33 ENSAYOS ALEATORIZADOS · g = 0,52 · CERTEZA BAJA (GRADE)", k, 1072)
        src(ctx, "Xiao et al., BMC Psychol 2026 · doi:10.1186/s40359-026-05674-0", k, 1110)
    elif i == 5:
        pill(ctx, "QUÉ TE DICES", W / 2, 214, MI, k, 30, filled=True)
        title(ctx, "INSTRUCCIÓN > PURO ÁNIMO", WH, 380, 88, k)
        note(ctx, "TAMAÑO DEL EFECTO (g) · PROMEDIO DE TODOS LOS DEPORTES", k, 1120)
        src(ctx, "Xiao et al., BMC Psychol 2026 · Hatzigeorgiadis et al., Perspect Psychol Sci 2011", k, 1158)
    elif i == 6:
        pill(ctx, "LA RESPUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "SÍ, PERO...", WH, 380, 100, k)
        note(ctx, "1 ESTUDIO: TÚ GANÓ · 33 ENSAYOS: SIN DIFERENCIA CLARA (p = 0,62)", k, 1072)
        src(ctx, "Hardy et al., J Sports Sci 2019 · doi:10.1080/02640414.2019.1622240 · Xiao et al. 2026", k, 1110)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, MI, k, 30, filled=True)
        title(ctx, "TU FRASE PARA LA SERIE DURA", WH, 380, 84, k)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 66 · DIÁLOGO INTERNO")
