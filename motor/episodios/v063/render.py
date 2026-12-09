"""v063 · ¿Por qué la segunda vez duele mucho menos? Efecto de la sesión repetida (APUESTA 1 semana / 1 mes / 6 meses,
serie TU CUERPO TE SORPRENDE · paleta oliva noche + celeste escudo + rojo daño + ámbar + lima)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.55, 0.86, 1.0)   # celeste escudo


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.08, 0.11, 0.035], [0.014, 0.02, 0.006])
from engine_ext import *
CY = ACC
DMG = (1.0, 0.38, 0.40)   # daño / dolor (rojo)
LI = (0.70, 1.0, 0.35)    # protegido (lima)
SH = (0.55, 0.86, 1.0)    # escudo


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def muscle(ctx, cx, cy, L, wd, col, a, t, pulse=0.0):
    """vientre muscular fusiforme con fibras (holograma)"""
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    def outline():
        ctx.new_path()
        ctx.move_to(cx - L / 2, cy)
        ctx.curve_to(cx - L * 0.25, cy - wd * 0.75, cx + L * 0.25, cy - wd * 0.75, cx + L / 2, cy)
        ctx.curve_to(cx + L * 0.25, cy + wd * 0.75, cx - L * 0.25, cy + wd * 0.75, cx - L / 2, cy)
        ctx.close_path()
    outline(); ctx.set_source_rgba(*col, (0.12 + 0.06 * pulse) * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); outline(); ctx.clip()
    for j in range(-4, 5):
        off = j * wd * 0.11
        ctx.move_to(cx - L / 2, cy); ctx.curve_to(cx - L * 0.2, cy + off * 1.6, cx + L * 0.2, cy + off * 1.6, cx + L / 2, cy)
        ctx.set_source_rgba(*col, (0.35 + 0.15 * math.sin(t * 3 + j)) * a); ctx.set_line_width(2.5); ctx.stroke()
    ctx.restore()
    # tendones
    for sg in (-1, 1):
        ctx.move_to(cx + sg * L / 2, cy); ctx.line_to(cx + sg * (L / 2 + 60), cy)
        ctx.set_source_rgba(*WH, 0.8 * a); ctx.set_line_width(8); ctx.stroke()


def shield(ctx, cx, cy, s, col, a, fill=0.18):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(0, -70); ctx.curve_to(30, -52, 52, -50, 62, -50)
    ctx.curve_to(62, 10, 44, 52, 0, 78); ctx.curve_to(-44, 52, -62, 10, -62, -50)
    ctx.curve_to(-52, -50, -30, -52, 0, -70); ctx.close_path(); ctx.restore()
    ctx.set_source_rgba(*col, fill * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.move_to(-24, 2); ctx.line_to(-6, 22); ctx.line_to(28, -18); ctx.restore()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def mark(ctx, x, y, ok, a, r=34, part=False):
    if a <= 0: return
    col = AM if part else (LI if ok else DMG)
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if part:
        ctx.move_to(x - 15, y); ctx.line_to(x + 15, y)
    elif ok:
        ctx.move_to(x - 15, y + 2); ctx.line_to(x - 3, y + 15); ctx.line_to(x + 17, y - 13)
    else:
        ctx.move_to(x - 13, y - 13); ctx.line_to(x + 13, y + 13); ctx.move_to(x + 13, y - 13); ctx.line_to(x - 13, y + 13)
    ctx.stroke()


def dumbbell(ctx, cx, cy, s, col, a):
    if a <= 0: return
    ctx.move_to(cx - 70 * s, cy); ctx.line_to(cx + 70 * s, cy); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(max(4, 12 * s)); ctx.stroke()
    for sg in (-1, 1):
        rrect(ctx, cx + sg * 70 * s - 22 * s, cy - 48 * s, 44 * s, 96 * s, 10 * s)
        ctx.set_source_rgba(*col, 0.3 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()


def flame(ctx, cx, cy, s, col, a, t):
    if a <= 0: return
    fl = 1 + 0.08 * math.sin(t * 11)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s * fl)
    ctx.new_path(); ctx.move_to(0, -70); ctx.curve_to(40, -20, 50, 20, 30, 50); ctx.curve_to(15, 70, -15, 70, -30, 50)
    ctx.curve_to(-50, 20, -30, -10, -10, -20); ctx.curve_to(-5, -40, -5, -55, 0, -70); ctx.close_path(); ctx.restore()
    ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()


def mesh(ctx, cx, cy, r, col, a, t):
    """tejido de sostén (matriz) como malla"""
    if a <= 0: return
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283); ctx.set_source_rgba(*col, 0.1 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.save(); ctx.new_path(); ctx.arc(cx, cy, r - 4, 0, 6.283); ctx.clip()
    for j in range(-5, 6):
        o = j * r / 5 + 6 * math.sin(t * 2 + j)
        ctx.move_to(cx - r, cy + o - r * 0.5); ctx.line_to(cx + r, cy + o + r * 0.5)
        ctx.move_to(cx - r, cy + o + r * 0.5); ctx.line_to(cx + r, cy + o - r * 0.5)
    ctx.set_source_rgba(*col, 0.55 * a); ctx.set_line_width(2.5); ctx.stroke(); ctx.restore()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        muscle(ctx, 280, 640, 300, 180, DMG, k, t, pulse=0.5 + 0.5 * math.sin(t * 6))
        tears(ctx, 150, 565, 260, 150, 6, clamp((u - 0.4) / 1.4), t, seed=5)
        text(ctx, "1.ª VEZ", 280, 855, F_BIG, 54, DMG, k, align="center")
        k2 = ease((u - lt(0) - 2.0) / 0.5)
        muscle(ctx, 740, 640, 300, 180, LI, k2, t)
        tears(ctx, 610, 565, 260, 150, 6, clamp((u - lt(0) - 2.4) / 1.4) * 0.22, t, seed=8)
        text(ctx, "2.ª VEZ", 740, 855, F_BIG, 54, LI, k2, align="center")
        kq = easeb((u - lt(0) - 3.6) / 0.5)
        if kq > 0:
            ctx.save(); ctx.translate(540, 980); ctx.scale(kq, kq)
            text(ctx, "?", 0, 0, F_BIG, 200, AM, 0.95, align="center"); ctx.restore()
    elif i == 1:
        for j, (lab, col, x) in enumerate((("1 SEM", DMG, 215), ("1 MES", AM, 505), ("6 MESES", LI, 795))):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 720); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 125, 0, 6.283); ctx.set_source_rgba(*col, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            big(ctx, lab, 0, 28, 70, col, 1, 210); ctx.restore()
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL FINAL" + cur, 505, 960, F_MONO, 34, AM, ease((u - 0.8) / 0.4), align="center", bold=True)
    elif i == 2:
        muscle(ctx, 540, 700, 440, 230, CY, k, t)
        ks = easeb((u - lt(2) - 2.6) / 0.6)
        if ks > 0:
            ctx.save(); ctx.translate(540, 700); ctx.scale(ks, ks); ctx.translate(-540, -700)
            shield(ctx, 540, 700, 1.6, SH, 1, fill=0.22); ctx.restore()
            for j in range(3):
                rr = 230 + j * 40 + 20 * math.sin(t * 3 + j)
                ctx.new_path(); ctx.arc(540, 700, rr, 0, 6.283); ctx.set_source_rgba(*SH, 0.25 * ks / (j + 1)); ctx.set_line_width(4); ctx.stroke()
        text(ctx, "1 SOLA SESIÓN", 540, 1000, F_MONO, 32, AM, ease((u - lt(2) - 2.2) / 0.5), align="center", bold=True)
    elif i == 3:
        kk = ease((u - 0.1) / 0.6)
        big(ctx, "20", 540, 600, 150, CY, kk)
        text(ctx, "ESTUDIOS", 540, 650, F_MONO, 28, WH, kk, align="center", bold=True)
        k3 = clamp((u - lt(3) - 1.0) / 2.0)
        items = [("DOLOR\n1.ª", 0.95, DMG), ("DOLOR\n2.ª", 0.45, LI), ("FUERZA\nPERDIDA 1.ª", 0.8, DMG), ("FUERZA\nPERDIDA 2.ª", 0.55, LI)]
        if k3 > 0:
            vbars(ctx, items, 175, 960, 150, 32, 260, k3, 1, label_size=21)
    elif i == 4:
        x0, x1, y = 170, 870, 760
        k1 = clamp((u - 0.1) / 1.0)
        ctx.move_to(x0, y); ctx.line_to(x0 + (x1 - x0) * ease(k1), y); ctx.set_source_rgba(*WH, 0.8 * k); ctx.set_line_width(6); ctx.stroke()
        pts = [(0, "0", None), (6, "6 MESES", "ok"), (9, "9 MESES", "part"), (12, "1 AÑO", "no")]
        for j, (m, lab, st) in enumerate(pts):
            x = x0 + (x1 - x0) * m / 12
            kk = ease((u - lt(4) - 1.0 - j * 0.6) / 0.4) if j else k
            if kk <= 0: continue
            ctx.new_path(); ctx.arc(x, y, 12, 0, 6.283); ctx.set_source_rgba(*WH, kk); ctx.fill()
            text(ctx, lab, x, y + 60, F_MONO, 24, WH, kk, align="center", bold=True)
            if st == "ok": shield(ctx, x, y - 110, 0.9, LI, kk); mark(ctx, x, y + 120, True, kk, 26)
            elif st == "part": shield(ctx, x, y - 110, 0.7, AM, kk * 0.6, fill=0.08); mark(ctx, x, y + 120, False, kk, 26, part=True)
            elif st == "no": mark(ctx, x, y - 110, False, kk, 40)
        # tramo protegido
        kp = ease((u - lt(4) - 1.6) / 0.6)
        if kp > 0:
            xa, xb = x0, x0 + (x1 - x0) * 6 / 12
            rrect(ctx, xa, y - 22, (xb - xa) * kp, 44, 22); ctx.set_source_rgba(*LI, 0.25); ctx.fill()
    elif i == 5:
        rows = [("100 %", 1.0, DMG, "ok", "MÁS PROTECCIÓN"), ("20 %", 0.55, AM, "ok", "ALGO DE PROTECCIÓN"), ("10 %", 0.35, MU, "no", "NO ALCANZÓ")]
        for j, (lab, s, col, st, desc) in enumerate(rows):
            kk = ease((u - 0.2 - j * 0.7) / 0.5)
            yy = 570 + j * 170
            dumbbell(ctx, 260, yy, s * 1.1, col, kk)
            big(ctx, lab, 470, yy + 26, 64, col, kk, 200)
            text(ctx, desc, 590, yy + 10, F_MONO, 22, WH, kk, bold=True)
            mark(ctx, 885, yy, st == "ok", kk * ease((u - 1.4 - j * 0.7) / 0.4), 28)
    elif i == 6:
        kk = [ease((u - 0.3 - j * 0.5) / 0.5) for j in range(3)]
        nerve(ctx, [(130, 720), (190, 650), (260, 700), (320, 640)], t, kk[0], col=CY)
        text(ctx, "NERVIOS", 225, 860, F_MONO, 28, CY, kk[0], align="center", bold=True)
        mesh(ctx, 525, 690, 95, LI, kk[1], t)
        text(ctx, "TEJIDO", 525, 860, F_MONO, 28, LI, kk[1], align="center", bold=True)
        flame(ctx, 815, 690, 1.25, DMG, kk[2], t)
        text(ctx, "INFLAMACIÓN", 815, 860, F_MONO, 28, DMG, kk[2], align="center", bold=True)
    elif i == 7:
        items = [("SESIÓN\n1", 0.35, LI), ("SESIÓN\n2", 0.55, LI), ("SESIÓN\n3", 0.75, AM), ("SESIÓN\n4", 0.95, AM)]
        vbars(ctx, items, 175, 920, 150, 32, 330, clamp((u - 0.2) / 2.2), 1, label_size=22)
        kk = ease((u - 0.6) / 0.5)
        ctx.move_to(220, 640); ctx.line_to(880, 500); ctx.set_source_rgba(*WH, 0.7 * kk); ctx.set_line_width(5); ctx.stroke()
        ctx.move_to(852, 488); ctx.line_to(880, 500); ctx.line_to(858, 522); ctx.stroke()
    elif i == 8:
        muscle(ctx, 540, 640, 380, 200, LI, k, t)
        shield(ctx, 540, 640, 1.0, SH, k)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1010); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 110, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "TU CUERPO TE SORPRENDE", W / 2, 214, CY, k, 30)
        title(ctx, "LA 2.ª VEZ DUELE MENOS", WH, 380, 96, k)
        note(ctx, "ESQUEMA · MICROLESIONES DEL MÚSCULO", k, 1072)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿CUÁNTO DURA LA PROTECCIÓN?", WH, 380, 86, k)
    elif i == 2:
        pill(ctx, "EFECTO DE LA SESIÓN REPETIDA", W / 2, 214, LI, k, 28, filled=True)
        title(ctx, "EL MÚSCULO SE ADAPTA", WH, 380, 96, k)
        src(ctx, "Hyldahl, Chen y Nosaka, Exerc Sport Sci Rev 2017 · doi:10.1249/JES.0000000000000095", k, 1110)
    elif i == 3:
        pill(ctx, "METAANÁLISIS 2023", W / 2, 214, LI, k, 30, filled=True)
        title(ctx, "MENOS DOLOR, MENOS PÉRDIDA", WH, 380, 86, k)
        note(ctx, "ESQUEMA · BARRAS SIN ESCALA · 24–48 H DESPUÉS", k, 1072)
        src(ctx, "Doma et al., J Strength Cond Res 2023 · doi:10.1519/JSC.0000000000004628", k, 1110)
    elif i == 4:
        pill(ctx, "LA RESPUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "AL MENOS 6 MESES", WH, 380, 100, k)
        note(ctx, "35 HOMBRES · FLEXORES DEL CODO · 9 MESES: SOLO EN PARTE", k, 1072)
        src(ctx, "Nosaka et al., Med Sci Sports Exerc 2001 · doi:10.1097/00005768-200109000-00011", k, 1110)
    elif i == 5:
        pill(ctx, "SIN SUFRIR", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "UNA SESIÓN SUAVE YA AYUDA", WH, 380, 88, k)
        note(ctx, "% DE TU FUERZA MÁXIMA · 30 BAJADAS DE BÍCEPS", k, 1072)
        src(ctx, "Chen, Chen, Pearce y Nosaka, Med Sci Sports Exerc 2012 · doi:10.1249/MSS.0b013e31825f69f3", k, 1110)
    elif i == 6:
        pill(ctx, "¿CÓMO LO HACE?", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "AÚN SE INVESTIGA", WH, 380, 100, k)
        note(ctx, "HIPÓTESIS · NINGUNA EXPLICA TODO POR SÍ SOLA", k, 1072)
        src(ctx, "Calvo-Rubio et al., Free Radic Biol Med 2024 · doi:10.1016/j.freeradbiomed.2024.09.047", k, 1110)
    elif i == 7:
        pill(ctx, "EN EL GIMNASIO", W / 2, 214, LI, k, 30, filled=True)
        title(ctx, "RUTINA NUEVA: EMPIEZA SUAVE", WH, 380, 88, k)
        note(ctx, "ESQUEMA · SUBE LA CARGA DE A POCO", k, 1072)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 63 · LA 2.ª VEZ")
