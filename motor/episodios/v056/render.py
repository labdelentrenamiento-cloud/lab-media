"""v056 · ¿Pesas en la mañana o en la tarde: cuál te da más músculo? (APUESTA ANTES DE LA RESPUESTA,
serie HORARIO / DECISIONES DE GIMNASIO · paleta índigo + ámbar amanecer + violeta atardecer)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.45, 0.85, 1.0)   # celeste cielo


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.07, 0.07, 0.19], [0.012, 0.010, 0.04])
from engine_ext import *
CY = ACC
SUN = (1.0, 0.68, 0.28)   # mañana
DUSK = (0.86, 0.48, 1.0)  # tarde


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def sun(ctx, cx, cy, r, t, a, col=SUN):
    if a <= 0: return
    for j in range(12):
        ang = j / 12 * 6.283 + t * 0.4
        r0, r1 = r * 1.25, r * (1.55 + 0.08 * math.sin(t * 3 + j))
        ctx.move_to(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0); ctx.line_to(cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)
        ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()


def moon(ctx, cx, cy, r, t, a, col=DUSK):
    if a <= 0: return
    ctx.save()
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283); ctx.arc_negative(cx + r * 0.45, cy - r * 0.25, r * 0.85, 6.283, 0)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.set_source_rgba(*col, 0.20 * a); ctx.fill()
    ctx.restore()
    # contorno de la medialuna
    ctx.new_path()
    ctx.arc(cx, cy, r, 0, 6.283); ctx.set_source_rgba(*col, 0.35 * a); ctx.set_line_width(2); ctx.stroke()
    ctx.new_path()
    a1 = math.atan2(-0.25, 0.45)
    ctx.arc(cx, cy, r, a1 + 1.35, a1 - 1.35 + 6.283)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()
    for j, (dx, dy) in enumerate(((1.3, -1.1), (1.7, 0.2), (1.1, 0.9))):
        tw = 0.5 + 0.5 * math.sin(t * 3 + j * 2)
        ctx.new_path(); ctx.arc(cx + dx * r, cy + dy * r, 6, 0, 6.283); ctx.set_source_rgba(*WH, a * (0.4 + 0.6 * tw)); ctx.fill()


def dumbbell(ctx, cx, cy, s, a, col=CY):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.move_to(-110, 0); ctx.line_to(110, 0); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(12); ctx.stroke()
    for sx in (-1, 1):
        for q, (hh, ww) in enumerate(((120, 30), (90, 24))):
            x = sx * (95 + q * 34)
            rrect(ctx, x - ww / 2, -hh / 2, ww, hh, 8); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve()
            ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def bar(ctx, x, base, w, h, col, a, lab, lab_size=26, val=None):
    if a <= 0: return
    rrect(ctx, x - w / 2, base - h, w, max(h, 1), 14); ctx.set_source_rgba(*col, 0.22 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(3); ctx.stroke()
    sz = fit_size(ctx, lab, F_MONO, lab_size, w + 120, True)
    text(ctx, lab, x, base + 40, F_MONO, sz, col, a, align="center", bold=True)
    if val: text(ctx, val, x, base - h - 22, F_BIG, 54, col, a, align="center")


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        sun(ctx, 290, 700, 95, t, k)
        moon(ctx, 790, 700, 105, t, ease((u - 0.25) / 0.4))
        text(ctx, "VS", 540, 735, F_BIG, 96, WH, ease((u - 0.5) / 0.4), align="center")
        dumbbell(ctx, 540, 930, 1.0, ease((u - 0.8) / 0.4))
        kq = easeb((u - lt(0) - 2.2) / 0.5)
        if kq > 0:
            ctx.save(); ctx.translate(540, 1085); ctx.scale(kq, kq)
            text(ctx, "¿MÁS MÚSCULO?", 0, 0, F_BIG, 96, SUN, 1, align="center"); ctx.restore()
    elif i == 1:
        up = ease((u - 0.2) / 2.6)
        f = lambda x: 0.30 + 0.48 * math.sin(min(1, x / 0.78) * math.pi / 2) ** 1.3 - 0.10 * max(0, (x - 0.78) / 0.22)
        line_chart(ctx, 200, 560, 680, 400, [(f, DUSK, up, True)],
                   [(0.0, "7 H"), (0.33, "12 H"), (0.66, "17 H"), (1.0, "21 H")], "HORA DEL DÍA", "FUERZA", k)
        kp = easeb((u - lt(1) - 3.0) / 0.5)
        if kp > 0:
            px = 200 + 0.78 * 680; py = 560 + 400 - f(0.78) * 400
            ctx.new_path(); ctx.arc(px, py, 22 + 6 * math.sin(t * 5), 0, 6.283); ctx.set_source_rgba(*AM, kp); ctx.set_line_width(4); ctx.stroke()
            rrect(ctx, px - 120, py - 110, 240, 62, 31); ctx.set_source_rgba(0.03, 0.03, 0.10, 0.85 * kp); ctx.fill_preserve(); ctx.set_source_rgba(*AM, kp); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "PICO: TARDE", px, py - 68, F_MONO, 28, WH, kp, align="center", bold=True)
    elif i == 2:
        for j, (lab, col, x) in enumerate((("SÍ", DUSK, 330), ("NO", GR, 750))):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 760); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 150, 0, 6.283); ctx.set_source_rgba(*col, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            text(ctx, lab, 0, 55, F_BIG, 150, col, 1, align="center"); ctx.restore()
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL FINAL" + cur, 540, 1010, F_MONO, 34, AM, ease((u - 1.0) / 0.4), align="center", bold=True)
    elif i == 3:
        n = int(clamp((u - 0.1) / 1.4) * 11)
        for j in range(n):
            x = 540 + (j - 5) * 72
            rrect(ctx, x - 24, 500, 48, 62, 6); ctx.set_source_rgba(*CY, 0.18 * k); ctx.fill_preserve(); ctx.set_source_rgba(*CY, 0.9 * k); ctx.set_line_width(2); ctx.stroke()
            for q in range(3):
                ctx.move_to(x - 14, 518 + q * 13); ctx.line_to(x + 14, 518 + q * 13); ctx.set_source_rgba(*WH, 0.6 * k); ctx.set_line_width(2); ctx.stroke()
        kv = ease((u - lt(3) - 2.2) / 1.0)
        hh = 300 * kv
        bar(ctx, 360, 990, 200, hh, SUN, ease((u - lt(3) - 2.2) / 0.3), "MAÑANA")
        bar(ctx, 720, 990, 200, hh, DUSK, ease((u - lt(3) - 2.2) / 0.3), "TARDE")
        sun(ctx, 360, 990 - hh - 60, 26, t, ease((kv - 0.8) / 0.2))
        moon(ctx, 720, 990 - hh - 60, 28, t, ease((kv - 0.8) / 0.2))
        ke = easeb((kv - 0.7) / 0.3)
        if ke > 0:
            ctx.save(); ctx.translate(540, 850); ctx.scale(ke, ke)
            text(ctx, "=", 0, 40, F_BIG, 150, GR, 1, align="center"); ctx.restore()
    elif i == 4:
        kv = ease((u - 0.4) / 1.6)
        bar(ctx, 270, 990, 170, 150 * kv, MU, k, "CONTROL")
        bar(ctx, 540, 990, 170, 330 * kv, SUN, k, "MAÑANA")
        bar(ctx, 810, 990, 170, 330 * kv, DUSK, k, "TARDE")
        kt = easeb((u - lt(4) - 3.0) / 0.5)
        if kt > 0:
            rrect(ctx, 250, 540, 580, 70, 35); ctx.set_source_rgba(*GR, 0.12 * kt); ctx.fill_preserve(); ctx.set_source_rgba(*GR, kt); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "MAÑANA ≈ TARDE", 540, 588, F_MONO, 34, WH, kt, align="center", bold=True)
    elif i == 5:
        clock(ctx, 540, 610, 120, t, 0.0, k, col=SUN)
        kv = ease((u - 1.0) / 2.6)
        bar(ctx, 380, 1010, 200, 120 + 120 * kv, SUN, ease((u - 0.4) / 0.4), "FUERZA 8 H")
        bar(ctx, 700, 1010, 200, 240, DUSK, ease((u - 0.4) / 0.4), "FUERZA 18 H")
        ka = ease((u - 1.0) / 0.4) * (1 - ease((kv - 0.9) / 0.1))
        if ka > 0:
            yy = 1010 - 120 - 120 * kv - 40
            ctx.move_to(380, yy + 30); ctx.line_to(380, yy - 30); ctx.set_source_rgba(*GR, ka); ctx.set_line_width(7); ctx.stroke()
            ctx.move_to(355, yy - 5); ctx.line_to(380, yy - 30); ctx.line_to(405, yy - 5); ctx.stroke()
    elif i == 6:
        clock(ctx, 330, 760, 130, t, 0.0, k, col=DUSK)
        kt = easeb((u - 0.6) / 0.5)
        if kt > 0:
            rrect(ctx, 520, 650, 400, 90, 20); ctx.set_source_rgba(*AM, 0.12 * kt); ctx.fill_preserve(); ctx.set_source_rgba(*AM, kt); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "COMPITES:", 720, 690, F_MONO, 26, AM, kt, align="center", bold=True)
            text(ctx, "MISMA HORA", 720, 726, F_MONO, 30, WH, kt, align="center", bold=True)
        k2 = easeb((u - lt(6) - 2.4) / 0.5)
        if k2 > 0:
            rrect(ctx, 520, 790, 400, 90, 20); ctx.set_source_rgba(*GR, 0.12 * k2); ctx.fill_preserve(); ctx.set_source_rgba(*GR, k2); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "SI NO:", 720, 830, F_MONO, 26, GR, k2, align="center", bold=True)
            text(ctx, "LA QUE REPITAS", 720, 866, F_MONO, 30, WH, k2, align="center", bold=True)
        k3 = easeb((u - lt(6) - 3.2) / 0.5)
        if k3 > 0:
            ctx.save(); ctx.translate(540, 1040); ctx.scale(k3, k3)
            text(ctx, "CONSTANCIA > HORA", 0, 0, F_BIG, 78, SUN, 1, align="center"); ctx.restore()
    elif i == 7:
        sun(ctx, 400, 640, 70, t, k)
        moon(ctx, 690, 640, 78, t, k)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 130, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "HORARIO · PESAS", W / 2, 214, SUN, k, 30)
        title(ctx, "¿MAÑANA O TARDE?", WH, 380, 104, k)
    elif i == 1:
        pill(ctx, "RITMO DEL DÍA", W / 2, 214, DUSK, k, 30, filled=True)
        title(ctx, "TU FUERZA CAMBIA", WH, 380, 100, k)
        text(ctx, "ESQUEMA · CURVA ILUSTRATIVA", W / 2, 1105, F_MONO, 21, AM, k, align="center", bold=True)
        src(ctx, "Grgic et al., Chronobiol Int 2019 · doi:10.1080/07420528.2019.1567524", k, 1145)
    elif i == 2:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿TARDE = MÁS MÚSCULO?", WH, 380, 96, k)
    elif i == 3:
        pill(ctx, "METAANÁLISIS · 11 ESTUDIOS", W / 2, 214, CY, k, 28, filled=True)
        title(ctx, "CRECIÓ IGUAL", WH, 380, 110, k)
        src(ctx, "Grgic, Lazinica, Garofolini, Schoenfeld et al. · Chronobiol Int 2019", k, 1110)
    elif i == 4:
        pill(ctx, "ENSAYO ALEATORIZADO · 2026", W / 2, 214, GR, k, 28, filled=True)
        title(ctx, "6 SEMANAS, 36 PERSONAS", WH, 380, 92, k)
        text(ctx, "ESQUEMA · ALTURAS ILUSTRATIVAS", W / 2, 1105, F_MONO, 21, AM, k, align="center", bold=True)
        src(ctx, "Dighriri et al., Exp Physiol 2026 · doi:10.1113/EP093020", k, 1145)
    elif i == 5:
        pill(ctx, "EL GIRO", W / 2, 214, SUN, k, 32, filled=True)
        title(ctx, "ENTRENAS TEMPRANO…", WH, 380, 100, k)
        text(ctx, "ESQUEMA", W / 2, 1110, F_MONO, 21, AM, k, align="center", bold=True)
        src(ctx, "Grgic et al., Chronobiol Int 2019 · la brecha mañana-tarde se acorta", k, 1145)
    elif i == 6:
        pill(ctx, "REGLA PRÁCTICA", W / 2, 214, GR, k, 30, filled=True)
        title(ctx, "¿A QUÉ HORA ENTRENO?", WH, 380, 96, k)
        src(ctx, "Bruggisser et al., Sports Med Open 2023 · doi:10.1186/s40798-023-00577-5", k, 1130)
    elif i == 7:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 56 · HORARIO")
