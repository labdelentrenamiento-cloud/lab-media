"""v062 · ¿Por qué puedes bajar un peso que no puedes subir? Fuerza excéntrica vs. concéntrica (APUESTA 10/40/100 %,
serie TU CUERPO TE SORPRENDE / RÉCORDS DEL CUERPO · paleta chocolate noche + turquesa + coral subir + lima bajar + magenta titina + ámbar)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.25, 0.95, 0.85)   # turquesa


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.13, 0.08, 0.04], [0.025, 0.014, 0.008])
from engine_ext import *
CY = ACC
UP = (1.0, 0.45, 0.40)    # subir / concéntrico (coral)
DN = (0.62, 1.0, 0.40)    # bajar / excéntrico (lima)
TI = (1.0, 0.42, 0.85)    # titina (magenta)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def arm(ctx, sx, sy, s, th, col, a, shake=0.0, t=0.0, mcol=None):
    """brazo holográfico de perfil haciendo curl: th 0 = extendido, ~2.3 = flexionado"""
    if a <= 0: return
    L1, L2 = 230 * s, 210 * s
    ex, ey = sx, sy + L1
    jit = shake * math.sin(t * 55) * 0.05
    ang = th + jit
    hx, hy = ex + math.sin(ang) * L2, ey + math.cos(ang) * L2
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    # hombro
    ctx.new_path(); ctx.arc(sx, sy, 34 * s, 0, 6.283); ctx.set_source_rgba(*col, 0.15 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(5); ctx.stroke()
    # bíceps (elipse a lo largo del brazo)
    mc = mcol or col
    bulge = 1 + 0.35 * clamp(th / 2.3)
    ctx.save(); ctx.translate(sx + 30 * s, sy + L1 * 0.5); ctx.scale(34 * s * bulge, L1 * 0.42)
    ctx.new_path(); ctx.arc(0, 0, 1, 0, 6.283); ctx.restore()
    ctx.set_source_rgba(*mc, 0.28 * a); ctx.fill_preserve(); ctx.set_source_rgba(*mc, 0.95 * a); ctx.set_line_width(4); ctx.stroke()
    # huesos
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(18 * s)
    ctx.move_to(sx, sy); ctx.line_to(ex, ey); ctx.line_to(hx, hy); ctx.stroke()
    ctx.new_path(); ctx.arc(ex, ey, 16 * s, 0, 6.283); ctx.set_source_rgba(*WH, 0.8 * a); ctx.fill()
    # mancuerna
    px, py = math.cos(ang), -math.sin(ang)
    ctx.move_to(hx - px * 60 * s, hy - py * 60 * s); ctx.line_to(hx + px * 60 * s, hy + py * 60 * s)
    ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(10 * s); ctx.stroke()
    for sg in (-1, 1):
        cx, cy = hx + sg * px * 62 * s, hy + sg * py * 62 * s
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(-ang)
        rrect(ctx, -34 * s, -16 * s, 68 * s, 32 * s, 8 * s); ctx.restore()
        ctx.set_source_rgba(*AM, 0.35 * a); ctx.fill_preserve(); ctx.set_source_rgba(*AM, a); ctx.set_line_width(4); ctx.stroke()
    return hx, hy


def arrow_v(ctx, x, y0, y1, col, a, w=10):
    if a <= 0: return
    ctx.move_to(x, y0); ctx.line_to(x, y1); ctx.set_source_rgba(*col, a); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    sg = 1 if y1 > y0 else -1
    ctx.move_to(x - 24, y1 - sg * 26); ctx.line_to(x, y1); ctx.line_to(x + 24, y1 - sg * 26); ctx.stroke()


def mark(ctx, x, y, ok, a, r=34):
    if a <= 0: return
    col = DN if ok else UP
    ctx.new_path(); ctx.arc(x, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ok:
        ctx.move_to(x - 15, y + 2); ctx.line_to(x - 3, y + 15); ctx.line_to(x + 17, y - 13)
    else:
        ctx.move_to(x - 13, y - 13); ctx.line_to(x + 13, y + 13); ctx.move_to(x + 13, y - 13); ctx.line_to(x - 13, y + 13)
    ctx.stroke()


def hbar(ctx, x, y, w, h, v, col, a, lab, val):
    if a <= 0: return
    rrect(ctx, x, y, w, h, h / 2); ctx.set_source_rgba(*col, 0.08 * a); ctx.fill()
    ww = max(h, w * v)
    rrect(ctx, x, y, ww, h, h / 2); ctx.set_source_rgba(*col, 0.3 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    text(ctx, lab, x, y - 16, F_MONO, 26, col, a, bold=True)
    if ww < 260:
        text(ctx, val, x + ww + 20, y + h / 2 + 22, F_BIG, 60, col, a)
    else:
        text(ctx, val, x + ww - 18, y + h / 2 + 22, F_BIG, 60, WH, a, align="right")


def spring(ctx, x0, x1, y, n, amp, col, a, lw=6):
    ctx.new_path(); ctx.move_to(x0, y)
    seg = (x1 - x0) / (n * 2)
    for j in range(n * 2):
        ctx.line_to(x0 + seg * (j + 0.5), y + (amp if j % 2 == 0 else -amp))
    ctx.line_to(x1, y)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(lw); ctx.stroke()


def sarcomere(ctx, cx, cy, stretch, tense, a, t):
    """esquema: dos líneas Z, filamentos y la titina como resorte"""
    half = 250 + 90 * stretch
    for sg in (-1, 1):
        zx = cx + sg * half
        ctx.move_to(zx, cy - 170); ctx.line_to(zx, cy + 170); ctx.set_source_rgba(*CY, a); ctx.set_line_width(10); ctx.stroke()
        for row in (-110, -40, 40, 110):
            # actina desde la Z
            ctx.move_to(zx, cy + row); ctx.line_to(zx - sg * 190, cy + row)
            ctx.set_source_rgba(*CY, 0.7 * a); ctx.set_line_width(6); ctx.stroke()
    for row in (-75, 75):   # miosina al centro
        rrect(ctx, cx - 150, cy + row - 16, 300, 32, 14); ctx.set_source_rgba(*AM, 0.25 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*AM, 0.9 * a); ctx.set_line_width(4); ctx.stroke()
    # titina: de la Z al centro de la miosina
    amp = 22 - 10 * stretch
    glow = 0.55 + 0.45 * tense * (0.75 + 0.25 * math.sin(t * 9))
    for sg in (-1, 1):
        for row in (-75, 75):
            zx = cx + sg * half
            spring(ctx, min(zx, cx + sg * 150), max(zx, cx + sg * 150), cy + row, 5, amp, TI, glow * a, 5 + 4 * tense)


def pedal(ctx, cx, cy, r, t, col, a, back=False):
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283); ctx.set_source_rgba(*col, 0.10 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(5); ctx.stroke()
    ang = t * 3.2 * (-1 if back else 1)
    for k in range(2):
        aa = ang + k * math.pi
        px, py = cx + math.cos(aa) * r * 0.75, cy + math.sin(aa) * r * 0.75
        ctx.move_to(cx, cy); ctx.line_to(px, py); ctx.set_source_rgba(*WH, a); ctx.set_line_width(8); ctx.stroke()
        rrect(ctx, px - 26, py - 9, 52, 18, 6); ctx.set_source_rgba(*col, a); ctx.fill()
    # flecha de giro
    ctx.new_path()
    if back: ctx.arc_negative(cx, cy, r + 26, -0.4, -2.4)
    else: ctx.arc(cx, cy, r + 26, -2.4, -0.4)
    ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(6); ctx.stroke()


def dyno(ctx, cx, cy, a, t):
    """máquina isocinética (esquema): asiento, respaldo, brazo de palanca"""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    rrect(ctx, cx - 150, cy, 260, 40, 12); ctx.set_source_rgba(*CY, 0.2 * a); ctx.fill_preserve(); ctx.set_source_rgba(*CY, a); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, cx - 170, cy - 230, 40, 250, 12); ctx.set_source_rgba(*CY, 0.2 * a); ctx.fill_preserve(); ctx.set_source_rgba(*CY, a); ctx.stroke()
    ctx.move_to(cx - 60, cy + 40); ctx.line_to(cx - 60, cy + 180); ctx.move_to(cx + 60, cy + 40); ctx.line_to(cx + 60, cy + 180)
    ctx.set_source_rgba(*CY, 0.7 * a); ctx.set_line_width(8); ctx.stroke()
    # cabezal del motor
    hx, hy = cx + 170, cy - 10
    ctx.new_path(); ctx.arc(hx, hy, 46, 0, 6.283); ctx.set_source_rgba(*AM, 0.25 * a); ctx.fill_preserve(); ctx.set_source_rgba(*AM, a); ctx.set_line_width(5); ctx.stroke()
    ang = 0.25 + 0.55 * (0.5 + 0.5 * math.sin(t * 1.8))
    ex, ey = hx + math.sin(ang) * 210, hy + math.cos(ang) * 210
    ctx.move_to(hx, hy); ctx.line_to(ex, ey); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(12); ctx.stroke()
    rrect(ctx, ex - 30, ey - 20, 60, 40, 10); ctx.set_source_rgba(*AM, a); ctx.fill()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        # intenta subir (falla, tiembla) / baja controlado
        cyc = (u % 3.0) / 3.0
        if cyc < 0.5:
            th = 0.35 + 0.25 * math.sin(cyc / 0.5 * math.pi)
            arm(ctx, 380, 560, 1.0, th, CY, k, shake=1.0, t=t, mcol=UP)
            arrow_v(ctx, 720, 860, 640, UP, k)
            text(ctx, "SUBIR", 720, 920, F_BIG, 56, UP, k, align="center")
            mark(ctx, 720, 560, False, k)
        else:
            f = (cyc - 0.5) / 0.5
            th = 2.3 - 2.0 * ease(f)
            arm(ctx, 380, 560, 1.0, th, CY, k, mcol=DN)
            arrow_v(ctx, 720, 640, 860, DN, k)
            text(ctx, "BAJAR", 720, 920, F_BIG, 56, DN, k, align="center")
            mark(ctx, 720, 560, True, k)
        kq = easeb((u - lt(0) - 2.4) / 0.5)
        if kq > 0:
            ctx.save(); ctx.translate(900, 760); ctx.scale(kq, kq)
            text(ctx, "?", 0, 0, F_BIG, 220, AM, 0.95, align="center"); ctx.restore()
    elif i == 1:
        for j, (lab, col, x) in enumerate((("10 %", UP, 230), ("40 %", AM, 540), ("100 %", TI, 850))):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 720); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 130, 0, 6.283); ctx.set_source_rgba(*col, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            big(ctx, lab, 0, 30, 84, col, 1, 220); ctx.restore()
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL FINAL" + cur, 540, 960, F_MONO, 34, AM, ease((u - 0.8) / 0.4), align="center", bold=True)
    elif i == 2:
        kk = ease((u - 0.2) / 0.6)
        big(ctx, "335", 320, 610, 150, CY, kk)
        text(ctx, "ESTUDIOS", 320, 660, F_MONO, 28, WH, kk, align="center", bold=True)
        k2 = ease((u - 0.8) / 0.6)
        big(ctx, "12.546", 760, 610, 130, CY, k2)
        text(ctx, "PERSONAS", 760, 660, F_MONO, 28, WH, k2, align="center", bold=True)
        k3 = clamp((u - lt(2) - 3.2) / 1.4)
        if k3 > 0:
            hbar(ctx, 170, 770, 740, 70, 0.70 * ease(k3 / 0.5), UP, 1, "SUBIR", "100")
            v = 0.70 * (1 + 0.41 * ease((k3 - 0.35) / 0.65)) if k3 > 0.35 else 0.70 * ease(k3 / 0.5)
            val = f"{100 + int(41 * ease((k3 - 0.35) / 0.65)) if k3 > 0.35 else 100}"
            hbar(ctx, 170, 920, 740, 70, v, DN, 1, "BAJAR", val)
    elif i == 3:
        k1 = clamp((u - 0.2) / 1.4)
        hbar(ctx, 170, 600, 740, 70, 0.55 * (1 + 0.39 * ease(k1)), CY, k, "ADULTOS JÓVENES", "×1,39")
        k2 = clamp((u - lt(3) - 1.6) / 1.6)
        if k2 > 0:
            hbar(ctx, 170, 780, 740, 70, 0.55 * (1 + 0.62 * ease(k2)), AM, ease(k2 / 0.3), "ADULTOS MAYORES", "×1,62")
        text(ctx, "FUERZA AL BAJAR ÷ FUERZA AL SUBIR", 540, 940, F_MONO, 24, MU, k, align="center", bold=True)
    elif i == 4:
        st = 0.5 + 0.5 * math.sin(u * 1.6 - 1.57)
        sarcomere(ctx, 540, 720, st, clamp((u - 1.0) / 1.5), k, t)
        kl = ease((u - lt(4) - 1.8) / 0.5)
        text(ctx, "TITINA", 540, 560, F_BIG, 60, TI, kl, align="center")
        ctx.move_to(540, 572); ctx.line_to(470, 640); ctx.set_source_rgba(*TI, kl); ctx.set_line_width(4); ctx.stroke()
        ka = ease((u - 0.5) / 0.5)
        if ka > 0:
            for sg in (-1, 1):
                x0 = 540 + sg * (300 + 90 * st); x1 = x0 + sg * 70
                ctx.move_to(x0, 940); ctx.line_to(x1, 940); ctx.set_source_rgba(*DN, ka); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
                ctx.move_to(x1 - sg * 22, 918); ctx.line_to(x1, 940); ctx.line_to(x1 - sg * 22, 962); ctx.stroke()
            text(ctx, "SE ESTIRA CON CARGA", 540, 952, F_MONO, 26, DN, ka, align="center", bold=True)
    elif i == 5:
        pedal(ctx, 300, 590, 95, t, UP, k)
        text(ctx, "PEDALEAR", 300, 745, F_MONO, 26, UP, k, align="center", bold=True)
        k2 = ease((u - 0.8) / 0.5)
        pedal(ctx, 780, 590, 95, t, DN, k2, back=True)
        text(ctx, "FRENAR", 780, 745, F_MONO, 26, DN, k2, align="center", bold=True)
        k3 = clamp((u - lt(5) - 2.6) / 1.4)
        if k3 > 0:
            text(ctx, "CONSUMO DE OXÍGENO", 540, 808, F_MONO, 24, MU, ease(k3 / 0.3), align="center", bold=True)
            hbar(ctx, 170, 870, 740, 52, 0.9, UP, ease(k3 / 0.3), "", "100")
            hbar(ctx, 170, 950, 740, 52, 0.9 * (1 - 0.65 * ease((k3 - 0.3) / 0.7)), DN, ease(k3 / 0.3), "", "−65 %" if k3 > 0.5 else "")
    elif i == 6:
        dyno(ctx, 340, 700, k, t)
        k2 = ease((u - lt(6) - 1.4) / 0.5)
        big(ctx, "98 %", 820, 640, 96, AM, k2, 220)
        text(ctx, "EN MÁQUINAS", 820, 690, F_MONO, 24, WH, k2, align="center", bold=True)
        text(ctx, "ISOCINÉTICAS", 820, 722, F_MONO, 24, WH, k2, align="center", bold=True)
        k3 = ease((u - lt(6) - 3.0) / 0.5)
        big(ctx, "×1,32–2,61", 540, 990, 70, CY, k3, 700)
        text(ctx, "SEGÚN EL EJERCICIO", 540, 1030, F_MONO, 24, MU, k3, align="center", bold=True)
    elif i == 7:
        cyc = (u % 3.2) / 3.2
        if cyc < 0.3:
            th = 0.3 + 2.0 * ease(cyc / 0.3); col = UP; lab = "SUBE"
        else:
            th = 2.3 - 2.0 * clamp((cyc - 0.3) / 0.7); col = DN; lab = "BAJA CONTROLADO"
        arm(ctx, 380, 540, 1.0, th, CY, k, mcol=col)
        big(ctx, lab, 760, 760, 56, col, k, 400)
        mark(ctx, 760, 640, True, k * (1 if cyc >= 0.3 else 0.0))
    elif i == 8:
        th = 1.4 + 0.9 * (0.5 + 0.5 * math.sin(t * 2.2))
        arm(ctx, 440, 520, 0.75, th, CY, k, mcol=DN)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1010); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 110, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "TU CUERPO · RÉCORDS", W / 2, 214, CY, k, 30)
        title(ctx, "NO SUBE… PERO SÍ BAJA", WH, 380, 96, k)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿CUÁNTO MÁS FUERTE BAJANDO?", WH, 380, 86, k)
    elif i == 2:
        pill(ctx, "METAANÁLISIS 2023", W / 2, 214, DN, k, 30, filled=True)
        title(ctx, "CERCA DE UN 40 % MÁS", WH, 380, 96, k)
        note(ctx, "FUERZA MÁXIMA · SUBIR = 100", k, 1072)
        src(ctx, "Excéntrica:concéntrica 1,41 · Nuzzo, Pinto, Nosaka y Steele, Sports Med 2023", k, 1110)
    elif i == 3:
        pill(ctx, "CON LOS AÑOS", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "LA DIFERENCIA CRECE", WH, 380, 96, k)
        src(ctx, "Nuzzo et al., Sports Med 2023 · doi:10.1007/s40279-023-01851-y", k, 1110)
    elif i == 4:
        pill(ctx, "UNA EXPLICACIÓN", W / 2, 214, TI, k, 30, filled=True)
        title(ctx, "UN RESORTE DENTRO DEL MÚSCULO", WH, 380, 84, k)
        note(ctx, "ESQUEMA · SARCÓMERO SIMPLIFICADO", k, 1072)
        src(ctx, "Hessel, Lindstedt y Nishikawa, Front Physiol 2017 · doi:10.3389/fphys.2017.00070", k, 1110)
    elif i == 5:
        pill(ctx, "Y GASTA MENOS", W / 2, 214, DN, k, 30, filled=True)
        title(ctx, "MISMO TRABAJO, MENOS OXÍGENO", WH, 380, 84, k)
        note(ctx, "11 HOMBRES · BICICLETA EXCÉNTRICA VS. NORMAL", k, 1072)
        src(ctx, "Peñailillo, Blazevich y Nosaka, J Appl Physiol 2017 · doi:10.1152/japplphysiol.00536.2016", k, 1110)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "MEDIDO EN LABORATORIO", WH, 380, 96, k)
        note(ctx, "ESQUEMA · DINAMÓMETRO ISOCINÉTICO", k, 1072)
        src(ctx, "Nuzzo et al., Sports Med 2023 (1.516 comparaciones)", k, 1110)
    elif i == 7:
        pill(ctx, "EN EL GIMNASIO", W / 2, 214, DN, k, 30, filled=True)
        title(ctx, "NO DEJES CAER EL PESO", WH, 380, 96, k)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 62 · FUERZA AL BAJAR")
