"""v060 · ¿Enjuagarte con bebida deportiva y escupirla te hace rendir más? (APUESTA ANTES DE LA RESPUESTA,
serie TU CUERPO TE SORPRENDE / BOCA-CEREBRO · paleta azul tinta + rosa azúcar + menta + ámbar + celeste placebo)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math, json
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.45, 0.72)   # rosa azúcar


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.05, 0.07, 0.19], [0.008, 0.012, 0.05])
from engine_ext import *
CY = ACC
SU = ACC                  # azúcar / glucosa (rosa)
MI = (0.45, 1.0, 0.80)    # menta (cerebro / comer)
PL = (0.45, 0.80, 1.0)    # placebo (celeste)

_TL = json.load(open("timeline.json"))
_ST = [0.0] + [l["start"] - 0.12 for l in _TL["lines"][1:]]


def wu(i, word):
    """tiempo (u) de la escena i en que empieza la palabra"""
    for w in _TL["lines"][i]["words"]:
        if w["w"].lower().startswith(word):
            return w["s"] - _ST[i]
    return 0.0


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, AM, k, align="center", bold=True)


def head(ctx, cx, cy, s, col, a):
    """perfil holográfico mirando a la derecha"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.move_to(-70, 230)
    ctx.curve_to(-60, 160, -150, 120, -150, 0)
    ctx.curve_to(-150, -120, -70, -190, 20, -190)
    ctx.curve_to(100, -190, 150, -130, 150, -60)
    ctx.line_to(150, -30)
    ctx.line_to(182, 20); ctx.line_to(152, 38)
    ctx.curve_to(160, 50, 158, 60, 146, 66)
    ctx.curve_to(156, 74, 156, 86, 144, 92)
    ctx.curve_to(146, 130, 120, 150, 80, 150)
    ctx.curve_to(60, 150, 50, 170, 50, 230)
    ctx.set_source_rgba(*col, 0.08 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(5); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    ctx.new_path(); ctx.arc(80, -40, 12, 0, 6.283); ctx.set_source_rgba(*col, 0.8 * a); ctx.fill()
    ctx.restore()


def bottle(ctx, x, y, ang, col, a):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -55, -120, 110, 240, 30); ctx.set_source_rgba(*col, 0.14 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.95 * a); ctx.set_line_width(5); ctx.stroke()
    rrect(ctx, -26, -170, 52, 55, 10); ctx.set_source_rgba(*col, 0.95 * a); ctx.stroke()
    rrect(ctx, -45, -30, 90, 120, 18); ctx.set_source_rgba(*col, 0.35 * a); ctx.fill()
    ctx.restore()


def bike(ctx, x, y, col, a, t):
    r = 30
    for dx in (-42, 42):
        ctx.new_path(); ctx.arc(x + dx, y, r, 0, 6.283); ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(4); ctx.stroke()
        sp = t * 9
        ctx.move_to(x + dx, y); ctx.line_to(x + dx + math.cos(sp) * r, y + math.sin(sp) * r); ctx.stroke()
    ctx.move_to(x - 42, y); ctx.line_to(x - 6, y - 40); ctx.line_to(x + 30, y - 40); ctx.line_to(x + 42, y)
    ctx.move_to(x - 6, y - 40); ctx.line_to(x, y); ctx.line_to(x + 30, y - 40)
    ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.arc(x + 4, y - 100, 14, 0, 6.283); ctx.set_source_rgba(*col, a); ctx.fill()
    ctx.move_to(x - 8, y - 46); ctx.line_to(x + 8, y - 86); ctx.line_to(x + 34, y - 52); ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()


def track(ctx, y, prog, col, lab, a, t, done_lab=None, done_a=0):
    x0, x1 = 190, 760
    text(ctx, lab, x0, y - 120, F_MONO, 24, col, a, bold=True)
    ctx.move_to(x0, y + 34); ctx.line_to(x1, y + 34); ctx.set_source_rgba(*col, 0.35 * a); ctx.set_line_width(4); ctx.stroke()
    ctx.move_to(x0, y + 34); ctx.line_to(x0 + (x1 - x0) * prog, y + 34); ctx.set_source_rgba(*col, a); ctx.set_line_width(8); ctx.stroke()
    bike(ctx, x0 + (x1 - x0) * prog, y, col, a, t)
    if done_lab and done_a > 0:
        text(ctx, done_lab, x1 + 92, y + 14, F_BIG, 46, col, done_a)


def finish(ctx, x, y0, y1, a):
    for j in range(int((y1 - y0) / 24)):
        for c in range(2):
            if (j + c) % 2 == 0:
                ctx.rectangle(x + c * 12, y0 + j * 24, 12, 24)
    ctx.set_source_rgba(*WH, 0.8 * a); ctx.fill()


def check(ctx, x, y, s, col, a, ok=True):
    ctx.set_source_rgba(*col, a); ctx.set_line_width(12 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ok:
        ctx.move_to(x - 40 * s, y); ctx.line_to(x - 10 * s, y + 30 * s); ctx.line_to(x + 45 * s, y - 35 * s); ctx.stroke()
    else:
        ctx.move_to(x - 35 * s, y - 35 * s); ctx.line_to(x + 35 * s, y + 35 * s)
        ctx.move_to(x + 35 * s, y - 35 * s); ctx.line_to(x - 35 * s, y + 35 * s); ctx.stroke()


def mini_clock(ctx, cx, cy, r, frac, col, a):
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 6.283); ctx.set_source_rgba(*col, 0.10 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * a); ctx.set_line_width(5); ctx.stroke()
    if frac > 0:
        ctx.new_path(); ctx.move_to(cx, cy); ctx.arc(cx, cy, r - 12, -math.pi / 2, -math.pi / 2 + 6.283 * min(frac, 1)); ctx.close_path()
        ctx.set_source_rgba(*col, 0.35 * a); ctx.fill()
    ang = -math.pi / 2 + 6.283 * frac
    ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(ang) * (r - 18), cy + math.sin(ang) * (r - 18))
    ctx.set_source_rgba(*WH, a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        head(ctx, 380, 760, 1.25, MI, k)
        mx, my = 380 + 120, 760 + 95
        t_spit = wu(0, "escupes")
        if u < t_spit:
            ka = ease((u - 0.3) / 0.6)
            ang = -1.9 + 0.5 * ease((u - 0.3) / 1.2)
            bottle(ctx, 760, 640, ang, SU, ka)
            # chorrito hacia la boca
            kf = clamp((u - 1.0) / 0.4) * (1 - clamp((u - t_spit + 0.4) / 0.3))
            for j in range(8):
                ph = (t * 2.2 + j / 8) % 1
                px = lerp(640, mx + 10, ph); py = lerp(680, my, ph) - math.sin(ph * math.pi) * 40
                ctx.new_path(); ctx.arc(px, py, 9, 0, 6.283); ctx.set_source_rgba(*SU, 0.9 * kf); ctx.fill()
            # remolino en la boca
            kw = clamp((u - 1.3) / 0.4)
            for j in range(10):
                an = t * 8 + j * 0.63
                ctx.new_path(); ctx.arc(mx - 40 + math.cos(an) * 34, my + math.sin(an) * 14, 7, 0, 6.283)
                ctx.set_source_rgba(*SU, 0.9 * kw); ctx.fill()
            text(ctx, "ENJUAGAS", 760, 900, F_MONO, 30, SU, ka, align="center", bold=True)
        else:
            uu = u - t_spit
            for j in range(14):
                ph = clamp((uu - j * 0.03) / 0.7)
                if ph <= 0: continue
                px = mx + 20 + ph * (300 + (j % 5) * 30); py = my + ph * ph * 260 - ph * 120 + (j % 3) * 12
                ctx.new_path(); ctx.arc(px, py, 10 - (j % 3) * 2, 0, 6.283); ctx.set_source_rgba(*SU, 0.9 * (1 - 0.5 * ph)); ctx.fill()
            text(ctx, "Y ESCUPES", 780, 760, F_MONO, 30, SU, ease(uu / 0.3), align="center", bold=True)
            kq = easeb((u - wu(0, "¿rindes")) / 0.5)
            if kq > 0:
                ctx.save(); ctx.translate(820, 640); ctx.scale(kq, kq)
                text(ctx, "?", 0, 0, F_BIG, 220, AM, 0.95, align="center"); ctx.restore()
    elif i == 1:
        for j, (lab, col, x, ok) in enumerate((("SÍ", MI, 320, True), ("NO", RD, 760, False))):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 720); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 170, 0, 6.283); ctx.set_source_rgba(*col, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            check(ctx, 0, -40, 1.0, col, 1, ok)
            text(ctx, lab, 0, 110, F_BIG, 70, col, 1, align="center"); ctx.restore()
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL FINAL" + cur, 540, 1000, F_MONO, 34, AM, ease((u - 0.8) / 0.4), align="center", bold=True)
    elif i == 2:
        finish(ctx, 800, 520, 940, k)
        pg = clamp((u - 0.6) / 5.2)
        pp = pg * 60.4 / 61.6
        kd = ease((u - 5.9) / 0.4)
        track(ctx, 640, pp, PL, "PLACEBO DULCE", k, t, "61,6", kd * 0.9)
        track(ctx, 880, pg, SU, "ENJUAGUE CON GLUCOSA", k, t, "60,4", kd)
        kb = easeb((u - wu(2, "más") - 0.2) / 0.5) if u > 6.3 else 0
        if kb > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(kb, kb)
            text(ctx, "−1,2 MIN  (≈2 %)", 0, 0, F_BIG, 64, AM, 1, align="center"); ctx.restore()
    elif i == 3:
        t_no = wu(3, "el") if False else None
        tn = 0.0
        for w in _TL["lines"][3]["words"]:
            if w["w"].lower().startswith("endulzante"): tn = w["s"] - _ST[3] - 0.25
        ks = ease((u - tn) / 0.6)   # paso a comparación
        if ks < 1:
            a1 = k * (1 - ks)
            brain(ctx, 540, 760, 1.6, t, a1, MI, fire=clamp((u - 0.6) / 0.8))
            kc = ease((u - wu(3, "recompensa")) / 0.4) * (1 - ks)
            callout(ctx, 480, 760, 380, 480, "RECOMPENSA", SU, kc)
            km = ease((u - wu(3, "movimiento")) / 0.4) * (1 - ks)
            callout(ctx, 600, 640, 680, 480, "MOVIMIENTO", AM, km)
            # gotas de azúcar subiendo desde la boca
            for j in range(6):
                ph = (t * 0.9 + j / 6) % 1
                ctx.new_path(); ctx.arc(330 + j * 18, 1000 - ph * 220, 7, 0, 6.283); ctx.set_source_rgba(*SU, 0.8 * a1 * (1 - ph)); ctx.fill()
        if ks > 0:
            brain(ctx, 300, 720, 1.05, t, ks, MI, fire=1.0)
            brain(ctx, 780, 720, 1.05, t, ks * 0.55, MU, fire=0.0)
            text(ctx, "AZÚCAR", 300, 930, F_BIG, 56, SU, ks, align="center")
            text(ctx, "ENDULZANTE", 780, 930, F_BIG, 56, MU, ks, align="center")
            check(ctx, 300, 520, 0.8, MI, ease((u - tn - 0.3) / 0.3), True)
            check(ctx, 780, 520, 0.8, RD, ease((u - tn - 0.9) / 0.3), False)
    elif i == 4:
        kk = ease((u - 0.2) / 0.6)
        big(ctx, "90", 540, 700, 260, CY, kk)
        text(ctx, "ENSAYOS CONTROLADOS", 540, 765, F_MONO, 30, WH, kk, align="center", bold=True)
        k3 = ease((u - wu(4, "pero")) / 0.5)
        if k3 > 0:
            x0, x1, y = 190, 890, 860
            labs = (("TRIVIAL", MU), ("PEQUEÑO", MI), ("MODERADO", AM), ("GRANDE", RD))
            sw = (x1 - x0) / 4
            for j, (lab, col) in enumerate(labs):
                rrect(ctx, x0 + j * sw + 4, y, sw - 8, 40, 12); ctx.set_source_rgba(*col, (0.55 if j == 1 else 0.15) * k3); ctx.fill()
                text(ctx, lab, x0 + j * sw + sw / 2, y + 86, F_MONO, 22, col, k3 * (1 if j == 1 else 0.6), align="center", bold=True)
            mx = x0 + sw * 1.1
            ctx.move_to(mx, y - 8); ctx.line_to(mx - 18, y - 38); ctx.line_to(mx + 18, y - 38); ctx.close_path(); ctx.set_source_rgba(*WH, k3); ctx.fill()
    elif i == 5:
        y = 580 - abs(math.sin(t * 2.4)) * 25
        ctx.move_to(240, y); ctx.line_to(840, y); ctx.set_source_rgba(*WH, 0.9 * k); ctx.set_line_width(10); ctx.stroke()
        for sg in (-1, 1):
            for kk_, (hh, ww) in enumerate([(170, 34), (130, 26)]):
                x = 540 + sg * (215 + kk_ * 40)
                rrect(ctx, x - ww / 2, y - hh / 2, ww, hh, 8); ctx.set_source_rgba(*SU, 0.15 * k); ctx.fill_preserve()
                ctx.set_source_rgba(*SU, k); ctx.set_line_width(4); ctx.stroke()
        vbars(ctx, [("PLACEBO", 0.80, PL), ("ENJUAGUE", 0.81, SU)], 300, 980, 200, 80, 220, clamp((u - 0.4) / 1.4), 1, 26)
        ke = easeb((u - wu(5, "casi")) / 0.4)
        if ke > 0:
            ctx.save(); ctx.translate(540, 880); ctx.scale(ke, ke)
            text(ctx, "≈", 0, 0, F_BIG, 120, AM, 1, align="center"); ctx.restore()
    elif i == 6:
        ka = ease((u - 0.2) / 0.5)
        kb = ease((u - wu(6, "lo")) / 0.5)
        for (x, kk, frac, col, head_s, l1, l2) in ((300, ka, 1.0, SU, "≈ 1 HORA", "UN ENJUAGUE", "PUEDE AYUDAR"),
                                                  (780, kb, 1.6, MI, "MÁS DE 1 HORA", "COME O BEBE", "CARBOHIDRATOS")):
            if kk <= 0: continue
            rrect(ctx, x - 210, 500, 420, 480, 26); ctx.set_source_rgba(*col, 0.10 * kk); ctx.fill_preserve()
            ctx.set_source_rgba(*col, 0.9 * kk); ctx.set_line_width(3); ctx.stroke()
            mini_clock(ctx, x, 640, 95, frac * ease((u - 0.3) / 1.5) if frac <= 1 else 1 + (frac - 1) * ease((u - wu(6, "lo")) / 1.2), col, kk)
            sz = fit_size(ctx, head_s, F_BIG, 54, 380)
            text(ctx, head_s, x, 815, F_BIG, sz, WH, kk, align="center")
            text(ctx, l1, x, 880, F_MONO, 28, col, kk, align="center", bold=True)
            text(ctx, l2, x, 920, F_MONO, 28, col, kk, align="center", bold=True)
    elif i == 7:
        brain(ctx, 540, 700, 1.1, t, k, MI, fire=0.8)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 990); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 120, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "TU CUERPO TE SORPRENDE", W / 2, 214, CY, k, 30)
        title(ctx, "¿ENJUAGAR Y ESCUPIR?", WH, 380, 100, k)
    elif i == 1:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿RINDES MÁS: SÍ O NO?", WH, 380, 100, k)
    elif i == 2:
        pill(ctx, "ESTUDIO · 8 CICLISTAS", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "LLEGARON ANTES", WH, 380, 100, k)
        note(ctx, "MINUTOS EN UNA CONTRARRELOJ DE ~1 HORA", k, 1072)
        src(ctx, "Chambers, Bridge y Jones, J Physiol 2009 · doi:10.1113/jphysiol.2008.164285", k, 1110)
    elif i == 3:
        pill(ctx, "POR QUÉ PASA", W / 2, 214, MI, k, 30, filled=True)
        title(ctx, "TU CEREBRO LO DETECTA", WH, 380, 96, k)
        note(ctx, "ESQUEMA · RESONANCIA FUNCIONAL, ZONAS ILUSTRATIVAS", k, 1072)
        src(ctx, "Glucosa vs. sacarina · Chambers et al., J Physiol 2009", k, 1110)
    elif i == 4:
        pill(ctx, "METAANÁLISIS 2026", W / 2, 214, CY, k, 30, filled=True)
        title(ctx, "FUNCIONA… POCO", WH, 380, 100, k)
        note(ctx, "TIEMPO, DISTANCIA Y VELOCIDAD: g ≈ 0,15–0,17", k, 1072)
        src(ctx, "Zalagkitis et al., Nutrients 2026 · doi:10.3390/nu18183099", k, 1110)
    elif i == 5:
        pill(ctx, "OJO", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "PESAS: FUERZA MÁXIMA", WH, 380, 96, k)
        note(ctx, "13 ENSAYOS: +0,25 KG, SIN DIFERENCIA REAL", k, 1072)
        src(ctx, "Rodrigues Oliveira-Silva et al., Crit Rev Food Sci Nutr 2023 · doi:10.1080/10408398.2022.2057417", k, 1110)
    elif i == 6:
        pill(ctx, "LO PRÁCTICO", W / 2, 214, MI, k, 30, filled=True)
        title(ctx, "¿CUÁNTO DURA TU SESIÓN?", WH, 380, 92, k)
        src(ctx, "Jeukendrup, Sports Med 2014 · doi:10.1007/s40279-014-0148-z", k, 1110)
    elif i == 7:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 60 · BOCA Y CEREBRO")
