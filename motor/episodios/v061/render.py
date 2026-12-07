"""v061 · El otro brazo, PARTE 2: brazo enyesado un mes, ¿entrenar el otro salva su fuerza? (APUESTA SÍ/NO,
serie FUERZA/SISTEMA NERVIOSO · continuación de v037 · paleta verde azulado noche + menta + coral + yeso + ámbar)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math, json
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (0.36, 0.96, 0.84)   # menta = brazo que entrena


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.03, 0.11, 0.13], [0.004, 0.025, 0.035])
from engine_ext import *
CY = ACC
CO = (1.0, 0.47, 0.40)    # coral = pérdida
YE = (0.93, 0.93, 0.88)   # yeso

_TL = json.load(open("timeline.json"))
_ST = [0.0] + [l["start"] - 0.12 for l in _TL["lines"][1:]]


def wu(i, word):
    for w in _TL["lines"][i]["words"]:
        if w["w"].lower().strip("¿?¡!.,").startswith(word):
            return w["s"] - _ST[i]
    return 0.0


def title(ctx, s, color=WH, y=380, size=96, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1150):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 22, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, AM, k, align="center", bold=True)


def check(ctx, x, y, s, col, a, ok=True):
    if a <= 0: return
    ctx.set_source_rgba(*col, a); ctx.set_line_width(12 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ok:
        ctx.move_to(x - 40 * s, y); ctx.line_to(x - 10 * s, y + 30 * s); ctx.line_to(x + 45 * s, y - 35 * s); ctx.stroke()
    else:
        ctx.move_to(x - 35 * s, y - 35 * s); ctx.line_to(x + 35 * s, y + 35 * s)
        ctx.move_to(x + 35 * s, y - 35 * s); ctx.line_to(x - 35 * s, y + 35 * s); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def arm(ctx, sx, sy, side, s, col, a, curl=0.0, fill=0.08, dumb=False, cast=False, glow=0.0):
    """brazo de perfil frontal: hombro (sx,sy), side=+1 derecha / -1 izquierda; curl 0..1 flexiona el codo"""
    if a <= 0: return
    ctx.save(); ctx.translate(sx, sy); ctx.scale(s * side, s)
    elb = (40, 230)
    ang = math.radians(90 - 135 * curl)          # antebrazo: hacia abajo (90°) → arriba
    hand = (elb[0] + math.cos(ang) * 220, elb[1] + math.sin(ang) * 220)
    # brazo (bíceps)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (p0, p1, wdt) in ((( 0, 0), elb, 78), (elb, hand, 60)):
        ctx.move_to(*p0); ctx.line_to(*p1)
        ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(wdt); ctx.stroke()
    for (p0, p1, wdt) in ((( 0, 0), elb, 78), (elb, hand, 60)):
        ctx.move_to(*p0); ctx.line_to(*p1); ctx.set_source_rgba(0.02, 0.02, 0.06, 0.9 * a); ctx.set_line_width(wdt - 10); ctx.stroke()
        ctx.move_to(*p0); ctx.line_to(*p1); ctx.set_source_rgba(*col, fill * a * 2); ctx.set_line_width(wdt - 10); ctx.stroke()
    if glow > 0:
        ctx.move_to(6, 40); ctx.line_to(36, 200); ctx.set_source_rgba(*GR, 0.8 * glow * a); ctx.set_line_width(36); ctx.stroke()
    ctx.new_path(); ctx.arc(*elb, 14, 0, 6.283); ctx.set_source_rgba(*col, 0.8 * a); ctx.fill()
    if cast:
        ctx.move_to(elb[0] + (hand[0] - elb[0]) * 0.1, elb[1] + (hand[1] - elb[1]) * 0.1)
        ctx.line_to(elb[0] + (hand[0] - elb[0]) * 0.9, elb[1] + (hand[1] - elb[1]) * 0.9)
        ctx.set_source_rgba(*WH, 0.85 * a); ctx.set_line_width(74); ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.stroke()
        for j in range(5):
            f = 0.2 + j * 0.15
            px = elb[0] + (hand[0] - elb[0]) * f; py = elb[1] + (hand[1] - elb[1]) * f
            ctx.move_to(px - 36, py - 6); ctx.line_to(px + 36, py + 6); ctx.set_source_rgba(*MU, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(*hand, 24, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    if dumb:
        ctx.save(); ctx.translate(*hand)
        ctx.move_to(-70, 0); ctx.line_to(70, 0); ctx.set_source_rgba(*AM, a); ctx.set_line_width(12); ctx.stroke()
        for xx in (-70, 70):
            rrect(ctx, xx - 16, -46, 32, 92, 8); ctx.set_source_rgba(*AM, 0.25 * a); ctx.fill_preserve(); ctx.set_source_rgba(*AM, a); ctx.set_line_width(4); ctx.stroke()
        ctx.restore()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    ctx.restore()


def torso(ctx, cx, top, col, a):
    ctx.new_path(); ctx.arc(cx, top - 60, 54, 0, 6.283); ctx.set_source_rgba(*col, 0.08 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    rrect(ctx, cx - 120, top + 10, 240, 330, 50); ctx.set_source_rgba(*col, 0.06 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(5); ctx.stroke()


def body(ctx, cx, top, t, a, curl_r=0.0, curl_l=0.0, glow_l=0.0, cast_l=False, dumb_l=False, col=None, dumb_r=True):
    col = col or CY
    torso(ctx, cx, top, col, a)
    arm(ctx, cx + 150, top + 40, +1, 1.0, col, a, curl=curl_r, dumb=dumb_r)   # derecha del espectador = brazo derecho de la figura
    arm(ctx, cx - 150, top + 40, -1, 1.0, col, a, curl=curl_l, glow=glow_l, cast=cast_l, dumb=dumb_l)


def fig(ctx, cx, cy, s, t, a, **kw):
    """cuerpo escalado s alrededor de (cx, cy): cy = centro aprox. del torso"""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.translate(-540, -800)
    body(ctx, 540, 640, t, a, **kw); ctx.restore()


def calendar(ctx, x0, y0, cw, ch, n, a, col):
    for j in range(28):
        r, c = divmod(j, 7)
        x = x0 + c * cw; y = y0 + r * ch
        rrect(ctx, x + 4, y + 4, cw - 8, ch - 8, 8)
        on = j < n
        ctx.set_source_rgba(*col, (0.55 if on else 0.08) * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, 0.8 * a); ctx.set_line_width(2); ctx.stroke()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    rep = 0.5 - 0.5 * math.cos(t * 3.2)
    if i == 0:
        fig(ctx, 540, 760, 0.74, t, k, curl_r=rep, cast_l=True)
        kq = easeb((u - wu(0, "salvar")) / 0.5)
        if kq > 0:
            ctx.save(); ctx.translate(190, 700); ctx.scale(kq, kq)
            text(ctx, "?", 0, 0, F_BIG, 180, AM, 0.95, align="center"); ctx.restore()
        text(ctx, "YESO · 1 MES", 330, 1080, F_MONO, 28, YE, k, align="center", bold=True)
        text(ctx, "ENTRENA", 770, 1080, F_MONO, 28, CY, ease((u - wu(0, "entrenando")) / 0.4), align="center", bold=True)
    elif i == 1:
        for j, (lab, col, x, ok) in enumerate((("SÍ", CY, 320, True), ("NO", CO, 760, False))):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 720); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 170, 0, 6.283); ctx.set_source_rgba(*col, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            check(ctx, 0, -40, 1.0, col, 1, ok)
            text(ctx, lab, 0, 110, F_BIG, 70, col, 1, align="center"); ctx.restore()
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL RESULTADO" + cur, 540, 1000, F_MONO, 32, AM, ease((u - 0.8) / 0.4), align="center", bold=True)
    elif i == 2:
        kk = easeb((u - wu(2, "dieciséis")) / 0.5)
        if kk > 0:
            ctx.save(); ctx.translate(290, 700); ctx.scale(kk, kk)
            big(ctx, "16", 0, 40, 220, CY, 1, maxw=360)
            text(ctx, "PERSONAS", 0, 110, F_MONO, 30, WH, 1, align="center", bold=True); ctx.restore()
        kc = ease((u - 0.3) / 0.5)
        n = int(28 * clamp((u - wu(2, "durante")) / 1.6))
        calendar(ctx, 540, 560, 64, 70, n, kc, YE)
        text(ctx, "4 SEMANAS CON YESO", 764, 900, F_MONO, 28, YE, kc, align="center", bold=True)
        text(ctx, "ANTEBRAZO NO DOMINANTE", 764, 945, F_MONO, 22, MU, kc, align="center")
    elif i == 3:
        ka = k
        kb = ease((u - wu(3, "otra")) / 0.4)
        rp = rep * ka
        fig(ctx, 300, 740, 0.5, t, ka, curl_r=rp, cast_l=True)
        fig(ctx, 780, 740, 0.5, t, kb * 0.75, curl_r=0.0, cast_l=True, col=MU, dumb_r=False)
        text(ctx, "GRUPO A", 300, 1020, F_BIG, 54, CY, ka, align="center")
        text(ctx, "ENTRENA EL LIBRE", 300, 1058, F_MONO, 24, CY, ka, align="center", bold=True)
        text(ctx, "GRUPO B", 780, 1020, F_BIG, 54, MU, kb, align="center")
        text(ctx, "NO ENTRENA", 780, 1058, F_MONO, 24, MU, kb, align="center", bold=True)
        k3 = easeb((u - wu(3, "tres")) / 0.4) * (1 - 0.0)
        if k3 > 0:
            ctx.save(); ctx.translate(300, 500); ctx.scale(k3, k3)
            rrect(ctx, -110, -36, 220, 64, 20); ctx.set_source_rgba(*AM, 0.2); ctx.fill_preserve(); ctx.set_source_rgba(*AM, 1); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "3×/SEMANA", 0, 10, F_MONO, 28, AM, 1, align="center", bold=True); ctx.restore()
    elif i == 4:
        base = 590
        ctx.move_to(170, base); ctx.line_to(910, base); ctx.set_source_rgba(*WH, 0.7 * k); ctx.set_line_width(4); ctx.stroke()
        text(ctx, "ANTES", 170, base - 20, F_MONO, 22, MU, k, bold=True)
        for (x, v, col, lab, num, t0) in ((350, 21.6, CO, "SIN ENTRENAR", "−21,6 %", 0.3),
                                          (730, 2.4, CY, "ENTRENANDO EL OTRO", "−2,4 %", wu(4, "entrenando"))):
            kk = ease((u - t0) / 1.0)
            if kk <= 0: continue
            h = 15.5 * v * kk
            rrect(ctx, x - 90, base + 6, 180, max(h, 2), 10); ctx.set_source_rgba(*col, 0.30); ctx.fill_preserve()
            ctx.set_source_rgba(*col, 1); ctx.set_line_width(4); ctx.stroke()
            text(ctx, lab, x, base - 70, F_MONO, 24, col, ease((u - t0) / 0.4), align="center", bold=True)
            kn = easeb((u - t0 - 0.8) / 0.4)
            if kn > 0:
                ctx.save(); ctx.translate(x, base + 6 + h + 85); ctx.scale(kn, kn)
                text(ctx, num, 0, 0, F_BIG, 84, col, 1, align="center"); ctx.restore()
    elif i == 5:
        ks = ease((u - wu(5, "pero") + 0.1) / 0.5)
        if ks < 1:
            a1 = k * (1 - ks)
            for (x, col, lab, num, r) in ((320, CY, "ENTRENANDO EL OTRO", "+1,3 %", 150), (760, CO, "SIN ENTRENAR", "−2,3 %", 140)):
                ctx.new_path(); ctx.arc(x, 700, r, 0, 6.283); ctx.set_source_rgba(*col, 0.16 * a1); ctx.fill_preserve()
                ctx.set_source_rgba(*col, a1); ctx.set_line_width(5); ctx.stroke()
                ctx.new_path(); ctx.arc(x - 20, 690, 22, 0, 6.283); ctx.set_source_rgba(*YE, 0.8 * a1); ctx.fill()
                ctx.new_path(); ctx.arc(x + 40, 720, 16, 0, 6.283); ctx.set_source_rgba(*YE, 0.8 * a1); ctx.fill()
                text(ctx, num, x, 940, F_BIG, 80, col, a1, align="center")
                text(ctx, lab, x, 990, F_MONO, 22, col, a1, align="center", bold=True)
            text(ctx, "ÁREA DEL MÚSCULO DEL ANTEBRAZO", 540, 500, F_MONO, 24, WH, a1, align="center", bold=True)
        if ks > 0:
            cx, cy, R = 540, 690, 200
            # extensores (arriba) y flexores (abajo)
            ctx.new_path(); ctx.arc(cx, cy, R, math.pi, 2 * math.pi); ctx.close_path()
            ctx.set_source_rgba(*MU, 0.18 * ks); ctx.fill_preserve(); ctx.set_source_rgba(*MU, ks); ctx.set_line_width(5); ctx.stroke()
            pulse = 0.5 + 0.5 * math.sin(t * 5)
            ctx.new_path(); ctx.arc(cx, cy, R, 0, math.pi); ctx.close_path()
            ctx.set_source_rgba(*CY, (0.30 + 0.2 * pulse) * ks); ctx.fill_preserve(); ctx.set_source_rgba(*CY, ks); ctx.set_line_width(6); ctx.stroke()
            for (px, py) in ((cx - 70, cy - 8), (cx + 60, cy + 8)):
                ctx.new_path(); ctx.arc(px, py, 22, 0, 6.283); ctx.set_source_rgba(*YE, 0.9 * ks); ctx.fill()
            text(ctx, "EXTENSORES", cx, cy - 90, F_BIG, 50, MU, ks, align="center")
            text(ctx, "FLEXORES", cx, cy + 270, F_BIG, 56, CY, ks, align="center")
            text(ctx, "(LOS QUE SE ENTRENARON DEL OTRO LADO)", cx, cy + 312, F_MONO, 22, CY, ks, align="center", bold=True)
            check(ctx, 830, cy + 100, 0.8, CY, ease((u - wu(5, "mismo")) / 0.3), True)
            check(ctx, 830, cy - 100, 0.8, CO, ease((u - wu(5, "mismo") - 0.3) / 0.3), False)
    elif i == 6:
        ka = ease((u - 0.2) / 0.5)
        text(ctx, "8 ESTUDIOS · 189 PERSONAS", 540, 540, F_BIG, 64, WH, ka, align="center")
        x0, x1 = 200, 880
        for (y, lab, g, col, word, verdict) in ((700, "FUERZA", 0.53, CY, "frena", "MODERADO"), (900, "TAMAÑO", 0.19, AM, "tamaño", "PEQUEÑO")):
            kk = ease((u - wu(6, word)) / 0.5)
            if kk <= 0: continue
            text(ctx, lab, x0, y - 30, F_MONO, 28, col, kk, bold=True)
            rrect(ctx, x0, y, x1 - x0, 46, 16); ctx.set_source_rgba(*col, 0.12 * kk); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.6 * kk); ctx.set_line_width(2); ctx.stroke()
            f = g / 0.9 * ease((u - wu(6, word) - 0.2) / 0.9)
            rrect(ctx, x0, y, (x1 - x0) * f, 46, 16); ctx.set_source_rgba(*col, 0.85 * kk); ctx.fill()
            text(ctx, f"g = {g:.2f}".replace(".", ",") + "  " + verdict, x1, y - 30, F_MONO, 26, WH, kk, align="right", bold=True)
            for gv, gl in ((0.2, "PEQ."), (0.5, "MOD."), (0.8, "GRANDE")):
                xx = x0 + (x1 - x0) * gv / 0.9
                ctx.move_to(xx, y + 52); ctx.line_to(xx, y + 66); ctx.set_source_rgba(*MU, kk); ctx.set_line_width(2); ctx.stroke()
                text(ctx, gl, xx, y + 90, F_MONO, 18, MU, kk, align="center")
    elif i == 7:
        kk = easeb((u - 0.1) / 0.5)
        if kk > 0:
            ctx.save(); ctx.translate(540, 720); ctx.scale(kk, kk)
            rrect(ctx, -170, -170, 340, 340, 50); ctx.set_source_rgba(*CY, 0.12); ctx.fill_preserve(); ctx.set_source_rgba(*CY, 1); ctx.set_line_width(6); ctx.stroke()
            rrect(ctx, -40, -120, 80, 240, 14); ctx.set_source_rgba(*CY, 0.9); ctx.fill()
            rrect(ctx, -120, -40, 240, 80, 14); ctx.set_source_rgba(*CY, 0.9); ctx.fill()
            ctx.restore()
        text(ctx, "NO REEMPLAZA LA REHABILITACIÓN", 540, 1000, F_MONO, 30, AM, ease((u - 1.0) / 0.4), align="center", bold=True)
    elif i == 8:
        fig(ctx, 540, 670, 0.45, t, k, curl_r=rep, curl_l=rep)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 110, CY, 1, align="center"); ctx.restore()


SRC_A = "Andrushko et al., J Appl Physiol 2018 · doi:10.1152/japplphysiol.00971.2017"
SRC_M = "Rodríguez-Coloma et al., J Appl Physiol 2026 · doi:10.1152/japplphysiol.00081.2026"


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "EL OTRO BRAZO · PARTE 2", W / 2, 214, CY, k, 30)
        title(ctx, "¿SALVAR EL BRAZO ENYESADO?", WH, 380, 96, k)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿FUNCIONA: SÍ O NO?", WH, 380, 100, k)
    elif i == 2:
        pill(ctx, "ENSAYO ALEATORIZADO · CANADÁ", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "UN MES CON YESO", WH, 380, 100, k)
        src(ctx, SRC_A, k)
    elif i == 3:
        pill(ctx, "DOS GRUPOS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "¿ENTRENAR EL OTRO BRAZO?", WH, 380, 92, k)
        note(ctx, "EJERCICIO EXCÉNTRICO DE MUÑECA (FLEXORES)", k, 1112)
        src(ctx, SRC_A, k)
    elif i == 4:
        pill(ctx, "RESULTADO", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "FUERZA DEL BRAZO ENYESADO", WH, 380, 90, k)
        note(ctx, "FLEXORES DE MUÑECA · CAMBIO EN 4 SEMANAS", k, 1080)
        src(ctx, SRC_A + " · 16 personas", k, 1120)
    elif i == 5:
        pill(ctx, "¿Y EL MÚSCULO?", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "TAMAÑO DEL BRAZO ENYESADO", WH, 380, 90, k)
        note(ctx, "ESQUEMA · CORTE TRANSVERSAL DEL ANTEBRAZO", k, 1080)
        src(ctx, SRC_A, k, 1120)
    elif i == 6:
        pill(ctx, "METAANÁLISIS 2026 · CON U. DE LA FRONTERA (CHILE)", W / 2, 214, CY, k, 26, filled=True)
        title(ctx, "FRENA LA PÉRDIDA", WH, 380, 100, k)
        note(ctx, "INMOVILIZACIÓN DEL BRAZO · PERSONAS SANAS", k, 1080)
        src(ctx, SRC_M, k, 1120)
    elif i == 7:
        pill(ctx, "OJO", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "PRIMERO, TU KINESIÓLOGO", WH, 380, 92, k)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 61 · EL OTRO BRAZO II")
