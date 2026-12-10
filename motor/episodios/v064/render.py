"""v064 · Te da un calambre en plena serie… ¿es falta de agua? (MITO VS. REALIDAD + APUESTA agua / sal / historial,
serie MITO VS. REALIDAD · paleta granate noche + menta relajado + magenta calambre + ámbar)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.40, 1.0, 0.82)   # menta


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.13, 0.035, 0.075], [0.022, 0.006, 0.016])
from engine_ext import *
CY = ACC
CR = (1.0, 0.36, 0.62)    # calambre (magenta)
MN = (0.40, 1.0, 0.82)    # relajado (menta)
SA = (0.85, 0.88, 1.0)    # sal
WA = (0.45, 0.75, 1.0)    # agua


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def muscle(ctx, cx, cy, L, wd, col, a, t, cramp=0.0):
    """vientre muscular; cramp>0 = acortado, más grueso y temblando"""
    if a <= 0: return
    sh = cramp * 5 * math.sin(t * 47)
    cx += sh
    L = L * (1 - 0.28 * cramp); wd = wd * (1 + 0.35 * cramp)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    def outline():
        ctx.new_path()
        ctx.move_to(cx - L / 2, cy)
        ctx.curve_to(cx - L * 0.25, cy - wd * 0.75, cx + L * 0.25, cy - wd * 0.75, cx + L / 2, cy)
        ctx.curve_to(cx + L * 0.25, cy + wd * 0.75, cx - L * 0.25, cy + wd * 0.75, cx - L / 2, cy)
        ctx.close_path()
    outline(); ctx.set_source_rgba(*col, (0.12 + 0.12 * cramp * (0.5 + 0.5 * math.sin(t * 9))) * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); outline(); ctx.clip()
    for j in range(-4, 5):
        off = j * wd * 0.11
        wig = cramp * 10 * math.sin(t * 20 + j * 1.7)
        ctx.move_to(cx - L / 2, cy)
        ctx.curve_to(cx - L * 0.2, cy + off * 1.6 + wig, cx + L * 0.2, cy + off * 1.6 - wig, cx + L / 2, cy)
        ctx.set_source_rgba(*col, (0.35 + 0.15 * math.sin(t * 3 + j)) * a); ctx.set_line_width(2.5); ctx.stroke()
    ctx.restore()
    for sg in (-1, 1):
        ctx.move_to(cx + sg * L / 2, cy); ctx.line_to(cx + sg * (L / 2 + 60), cy)
        ctx.set_source_rgba(*WH, 0.8 * a); ctx.set_line_width(8); ctx.stroke()
    if cramp > 0.3:   # rayos de tensión
        for j in range(6):
            ang = j * 1.047 + t * 0.6
            rx, ry = L * 0.42, wd * 0.62; e = 1 + (0.22 + 0.06 * math.sin(t * 13 + j))
            ctx.move_to(cx + math.cos(ang) * rx * 1.08, cy + math.sin(ang) * ry * 1.08)
            ctx.line_to(cx + math.cos(ang) * rx * e, cy + math.sin(ang) * ry * e)
            ctx.set_source_rgba(*col, 0.8 * a * cramp); ctx.set_line_width(4); ctx.stroke()


def drop(ctx, cx, cy, s, col, a):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(0, -60); ctx.curve_to(18, -30, 42, 0, 42, 22); ctx.curve_to(42, 48, 22, 62, 0, 62)
    ctx.curve_to(-22, 62, -42, 48, -42, 22); ctx.curve_to(-42, 0, -18, -30, 0, -60); ctx.close_path(); ctx.restore()
    ctx.set_source_rgba(*col, 0.2 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()


def salt(ctx, cx, cy, s, col, a):
    """salero"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(-34, -20); ctx.line_to(-40, 60); ctx.line_to(40, 60); ctx.line_to(34, -20); ctx.close_path()
    ctx.restore(); ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(-34, -20); ctx.curve_to(-34, -62, 34, -62, 34, -20); ctx.restore()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    for dx in (-14, 0, 14):
        ctx.new_path(); ctx.arc(cx + dx * s, cy - 40 * s, 4 * s, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.fill()


def history(ctx, cx, cy, s, col, a, t):
    """calendario con marcas = calambres anteriores"""
    if a <= 0: return
    w, h = 110 * s, 100 * s
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, 12 * s); ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(cx - w / 2, cy - h / 2 + 26 * s); ctx.line_to(cx + w / 2, cy - h / 2 + 26 * s); ctx.stroke()
    for r in range(2):
        for c in range(3):
            x = cx - w / 2 + (22 + c * 33) * s; y = cy - h / 2 + (48 + r * 30) * s
            ctx.move_to(x - 8 * s, y - 8 * s); ctx.line_to(x + 8 * s, y + 8 * s)
            ctx.move_to(x + 8 * s, y - 8 * s); ctx.line_to(x - 8 * s, y + 8 * s)
            ctx.set_source_rgba(*(CR if (r * 3 + c) % 2 == 0 else col), a); ctx.set_line_width(4); ctx.stroke()


def banana(ctx, cx, cy, s, col, a):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(-90, -40)
    ctx.curve_to(-60, 60, 60, 70, 100, -20)
    ctx.curve_to(70, 30, -40, 30, -70, -50); ctx.close_path(); ctx.restore()
    ctx.set_source_rgba(*col, 0.22 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(cx - 90 * s, cy - 40 * s); ctx.line_to(cx - 98 * s, cy - 62 * s); ctx.set_line_width(8); ctx.stroke()


def eq_mark(ctx, x, y, col, a):
    if a <= 0: return
    ctx.set_source_rgba(*col, a); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 22, y - 10); ctx.line_to(x + 22, y - 10); ctx.move_to(x - 22, y + 10); ctx.line_to(x + 22, y + 10); ctx.stroke()


def check(ctx, x, y, ok, a, r=30):
    if a <= 0: return
    col = MN if ok else CR
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ok:
        ctx.move_to(x - 13, y + 2); ctx.line_to(x - 3, y + 13); ctx.line_to(x + 15, y - 11)
    else:
        ctx.move_to(x - 11, y - 11); ctx.line_to(x + 11, y + 11); ctx.move_to(x + 11, y - 11); ctx.line_to(x - 11, y + 11)
    ctx.stroke()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        cr = clamp((u - 0.3) / 0.8)
        muscle(ctx, 540, 640, 460, 200, CR, k, t, cramp=cr)
        kd = easeb((u - lt(0) - 2.4) / 0.5)
        if kd > 0:
            drop(ctx, 250, 930, 0.9 * kd, WA, 1)
            text(ctx, "¿AGUA?", 250, 1030, F_MONO, 30, WA, kd, align="center", bold=True)
        kk = easeb((u - lt(0) - 3.4) / 0.5)
        if kk > 0:
            ctx.new_path(); ctx.arc(830, 930, 62 * kk, 0, 6.283); ctx.set_source_rgba(*AM, 0.18); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 1); ctx.set_line_width(5); ctx.stroke()
            big(ctx, "K+", 830, 958, 70 * kk, AM, 1, 200)
            text(ctx, "¿POTASIO?", 830, 1030, F_MONO, 30, AM, kk, align="center", bold=True)
    elif i == 1:
        opts = (("POCA AGUA", WA, 215, "drop"), ("POCA SAL", SA, 505, "salt"), ("HABERLOS\nTENIDO ANTES", CR, 795, "hist"))
        for j, (lab, col, x, ic) in enumerate(opts):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 690); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 125, 0, 6.283); ctx.set_source_rgba(*col, 0.12); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            if ic == "drop": drop(ctx, 0, -5, 1.1, col, 1)
            elif ic == "salt": salt(ctx, 0, -5, 1.1, col, 1)
            else: history(ctx, 0, 0, 1.3, col, 1, t)
            ctx.restore()
            for li, part in enumerate(lab.split("\n")):
                text(ctx, part, x, 870 + li * 34, F_MONO, 26, col, kk, align="center", bold=True)
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL FINAL" + cur, 505, 1000, F_MONO, 34, AM, ease((u - 0.8) / 0.4), align="center", bold=True)
    elif i == 2:
        kk = ease((u - 0.1) / 0.6)
        big(ctx, "210", 540, 590, 140, CY, kk)
        text(ctx, "TRIATLETAS · IRONMAN", 540, 640, F_MONO, 28, WH, kk, align="center", bold=True)
        k2 = ease((u - lt(2) - 1.6) / 0.6)
        text(ctx, "CON CALAMBRE", 330, 730, F_MONO, 26, CR, k2, align="center", bold=True)
        text(ctx, "SIN CALAMBRE", 750, 730, F_MONO, 26, MN, k2, align="center", bold=True)
        rows = (("SODIO EN SANGRE", 3.0), ("PESO PERDIDO", 4.2))
        for j, (lab, tt) in enumerate(rows):
            kr = ease((u - lt(2) - tt) / 0.5)
            y = 820 + j * 120
            rrect(ctx, 200, y - 40, 260, 70, 20); ctx.set_source_rgba(*CR, 0.15 * kr); ctx.fill_preserve(); ctx.set_source_rgba(*CR, kr); ctx.set_line_width(3); ctx.stroke()
            rrect(ctx, 620, y - 40, 260, 70, 20); ctx.set_source_rgba(*MN, 0.15 * kr); ctx.fill_preserve(); ctx.set_source_rgba(*MN, kr); ctx.set_line_width(3); ctx.stroke()
            text(ctx, lab, 540, y - 54, F_MONO, 22, WH, kr, align="center", bold=True)
            eq_mark(ctx, 540, y - 5, AM, kr)
            text(ctx, "≈", 330, y + 14, F_BIG, 54, CR, kr, align="center")
            text(ctx, "≈", 750, y + 14, F_BIG, 54, MN, kr, align="center")
    elif i == 3:
        kf = ease((u - 0.1) / 0.5)
        text(ctx, "MÁS RÁPIDO", 300, 560, F_MONO, 30, CR, kf, align="center", bold=True)
        footprints(ctx, 130, 470, 640, t, 2.6, kf, col=CR)
        text(ctx, "MÁS LENTO", 780, 560, F_MONO, 30, MN, kf, align="center", bold=True)
        footprints(ctx, 610, 950, 640, t, 0.8, kf, col=MN)
        kg = ease((u - lt(3) - 2.0) / 0.5)
        v = 0.25 + 0.6 * clamp((u - lt(3) - 2.2) / 1.6)
        gauge(ctx, 540, 900, 130, v, kg, col=CR)
        text(ctx, "FATIGA DEL MÚSCULO", 540, 1010, F_MONO, 26, WH, kg, align="center", bold=True)
    elif i == 4:
        muscle(ctx, 540, 640, 380, 170, CR, k, t, cramp=0.55)
        ka = ease((u - lt(4) - 1.0) / 0.5)
        nerve(ctx, [(150, 920), (260, 840), (380, 760), (470, 690)], t, ka, col=CR, rate=2.4, n=7)
        text(ctx, "CONTRÁETE ↑", 230, 990, F_MONO, 28, CR, ka, align="center", bold=True)
        kb = ease((u - lt(4) - 2.6) / 0.5)
        nerve(ctx, [(930, 920), (820, 840), (700, 760), (610, 690)], t, kb * 0.55, col=MN, rate=0.5, n=2)
        text(ctx, "FRENA ↓", 850, 990, F_MONO, 28, MN, kb, align="center", bold=True)
    elif i == 5:
        kk = ease((u - lt(5) - 1.4) / 0.6)
        rows = ((WA, "POCA AGUA", "drop", False), (SA, "POCA SAL", "salt", False), (CR, "HABERLOS TENIDO ANTES", "hist", True))
        for j, (col, lab, ic, ok) in enumerate(rows):
            kr = ease((u - lt(5) - 1.4 - j * 0.5) / 0.5) if j < 2 else ease((u - lt(5) - 3.2) / 0.5)
            y = 560 + j * 150
            if kr <= 0: continue
            if ic == "drop": drop(ctx, 200, y, 0.6, col, kr)
            elif ic == "salt": salt(ctx, 200, y, 0.6, col, kr)
            else: history(ctx, 200, y, 0.85, col, kr, t)
            text(ctx, lab, 290, y + 12, F_MONO, 28 if ok else 26, WH if ok else MU, kr, bold=True)
            if ok:
                big(ctx, "×4,4", 800, y + 120, 96, AM, kr, 300)
                check(ctx, 960, y, True, kr)
            else:
                text(ctx, "SIN RELACIÓN CLARA", 290, y + 50, F_MONO, 22, MU, kr, bold=True)
    elif i == 6:
        kb = easeb((u - 0.1) / 0.5)
        banana(ctx, 270, 600, 1.2 * max(kb, 0.01), AM, 1 if kb > 0 else 0)
        kc = clamp((u - lt(6) - 1.2) / 2.2)
        # potasio en sangre: 4,4 → 4,6 mmol/L en 60 min (2 porciones); escala completa 0–6 mmol/L
        def kfun(x): return (4.4 + 0.2 * clamp(x / 1.0) ** 1.6) / 6.0
        line_chart(ctx, 470, 470, 480, 380, [(kfun, CY, max(kc, 0.02), True)],
                   [(0, "0"), (0.5, "30"), (1, "60 MIN")], "", "POTASIO EN SANGRE (ESCALA 0–6 mmol/L)", ease((u - 0.6) / 0.4))
        kt = ease((u - lt(6) - 3.0) / 0.5)
        text(ctx, "+0,2 mmol/L · TARDE", 710, 990, F_MONO, 28, AM, kt, align="center", bold=True)
    elif i == 7:
        kl = ease((u - 0.1) / 0.5)
        rel = clamp((u - lt(7) - 1.0) / 2.2)
        cr = 1 - rel
        col = tuple(CR[c] * cr + MN[c] * rel for c in range(3))
        muscle(ctx, 540, 600, 460, 180, col, kl, t, cramp=cr)
        # flechas de estiramiento hacia afuera
        ka = ease((u - lt(7) - 0.6) / 0.5)
        if ka > 0:
            for sg in (-1, 1):
                x0 = 540 + sg * 300; x1 = x0 + sg * 110 * ka
                ctx.move_to(x0, 600); ctx.line_to(x1, 600); ctx.set_source_rgba(*WH, ka); ctx.set_line_width(8); ctx.stroke()
                ctx.move_to(x1 - sg * 24, 580); ctx.line_to(x1, 600); ctx.line_to(x1 - sg * 24, 620); ctx.stroke()
        kt = ease((u - lt(7) - 2.4) / 0.5)
        text(ctx, "SUAVE · SIN REBOTES", 540, 880, F_MONO, 32, MN, kt, align="center", bold=True)
        text(ctx, "HASTA QUE SE SUELTE", 540, 940, F_MONO, 32, WH, kt, align="center", bold=True)
    elif i == 8:
        muscle(ctx, 540, 640, 400, 190, MN, k, t, cramp=0.0)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1010); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 110, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "MITO VS. REALIDAD", W / 2, 214, CR, k, 30)
        title(ctx, "CALAMBRE EN PLENA SERIE", WH, 380, 92, k)
        note(ctx, "ESQUEMA · MÚSCULO CONTRAÍDO SIN QUERER", k, 1120)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿QUÉ LO PREDICE MEJOR?", WH, 380, 90, k)
    elif i == 2:
        pill(ctx, "ESTUDIO EN CARRERA", W / 2, 214, CR, k, 30, filled=True)
        title(ctx, "NO LES FALTABA SAL NI AGUA", WH, 380, 84, k)
        note(ctx, "43 CON CALAMBRE VS. 166 SIN · SIN DIFERENCIAS", k, 1072)
        src(ctx, "Schwellnus, Drew y Collins, Br J Sports Med 2011 · doi:10.1136/bjsm.2010.078535", k, 1110)
    elif i == 3:
        pill(ctx, "LO QUE SÍ PESÓ", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "IR MÁS RÁPIDO", WH, 380, 100, k)
        note(ctx, "ESQUEMA · ASOCIACIÓN, NO PRUEBA DE CAUSA", k, 1072)
        src(ctx, "Schwellnus, Drew y Collins, Br J Sports Med 2011 · doi:10.1136/bjsm.2010.078535", k, 1110)
    elif i == 4:
        pill(ctx, "HIPÓTESIS PRINCIPAL", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "MÁS ACELERADOR, MENOS FRENO", WH, 380, 84, k)
        note(ctx, "ESQUEMA · REFLEJOS DEL MÚSCULO FATIGADO", k, 1072)
        src(ctx, "Schwellnus, Br J Sports Med 2009 · doi:10.1136/bjsm.2008.050401", k, 1110)
    elif i == 5:
        pill(ctx, "LA RESPUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "HABERLOS TENIDO ANTES", WH, 380, 92, k)
        note(ctx, "METAANÁLISIS 2026 · 9 ESTUDIOS · 11.274 PERSONAS · ODDS ≈4,4", k, 1072)
        src(ctx, "Costa et al., Muscle Nerve 2026 · doi:10.1002/mus.70389", k, 1110)
    elif i == 6:
        pill(ctx, "¿Y EL PLÁTANO?", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "SUBE POCO Y TARDE", WH, 380, 100, k)
        note(ctx, "9 HOMBRES · 1–2 PLÁTANOS TRAS EJERCICIO · SIGUE NORMAL", k, 1072)
        src(ctx, "Miller, J Athl Train 2012 · doi:10.4085/1062-6050-47.6.05", k, 1110)
    elif i == 7:
        pill(ctx, "EN EL MOMENTO", W / 2, 214, MN, k, 30, filled=True)
        title(ctx, "ESTIRA SUAVE", WH, 380, 100, k)
        note(ctx, "SI SE REPITEN MUCHO, CONSULTA A UN PROFESIONAL", k, 1072)
        src(ctx, "Miller et al., J Athl Train 2022 · doi:10.4085/1062-6050-0696.20", k, 1110)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 64 · CALAMBRES")
