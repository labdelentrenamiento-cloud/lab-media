"""v055 · Creatina, parte 2: empiezas creatina y la balanza sube… ¿es grasa? (APUESTA ANTES DE LA RESPUESTA,
continuación de v030, serie SUPLEMENTOS-RENDIMIENTO · paleta azul acero + oro + coral, la misma de v030)
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.80, 0.30)   # oro


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.04, 0.10, 0.15], [0.005, 0.015, 0.028])
from engine_ext import *
CY = ACC
CO = (1.0, 0.45, 0.42)    # coral
IC = (0.55, 0.92, 1.0)    # hielo / agua


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def jar(ctx, cx, cy, s, col, a, label="CREATINA"):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    rrect(ctx, -95, -150, 190, 50, 12); ctx.set_source_rgba(*col, 0.25 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, -115, -95, 230, 260, 34); ctx.set_source_rgba(*col, 0.10 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    rrect(ctx, -95, -20, 190, 90, 10); ctx.set_source_rgba(*col, 0.25 * a); ctx.fill()
    text(ctx, label, 0, 40, F_MONO, 30, WH, a, align="center", bold=True)
    ctx.restore()


def scale_icon(ctx, cx, cy, s, v, a, col=IC, label=None):
    """balanza de baño; v = 0..1 posición de la aguja"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    rrect(ctx, -210, -170, 420, 340, 60); ctx.set_source_rgba(*col, 0.08 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()
    # visor
    ctx.new_path(); ctx.arc(0, -40, 110, math.pi, 2 * math.pi); ctx.close_path()
    ctx.set_source_rgba(*col, 0.12 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    for j in range(11):
        ang = math.pi + j * math.pi / 10
        r0 = 88 if j % 5 else 76
        ctx.move_to(math.cos(ang) * r0, -40 + math.sin(ang) * r0); ctx.line_to(math.cos(ang) * 104, -40 + math.sin(ang) * 104)
        ctx.set_source_rgba(*WH, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    ang = math.pi + clamp(v) * math.pi
    ctx.move_to(0, -40); ctx.line_to(math.cos(ang) * 95, -40 + math.sin(ang) * 95)
    ctx.set_source_rgba(*CO, a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ctx.arc(0, -40, 10, 0, 6.283); ctx.set_source_rgba(*CO, a); ctx.fill()
    # pies
    for sx in (-1, 1):
        rrect(ctx, sx * 95 - 55, 40, 110, 100, 40); ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.7 * a); ctx.set_line_width(3); ctx.stroke()
    if label:
        text(ctx, label, 0, 0, F_MONO, 30, WH, a, align="center", bold=True)
    ctx.restore()


def drop(ctx, x, y, r, col, a):
    if a <= 0: return
    ctx.new_path(); ctx.move_to(x, y - r * 1.8)
    ctx.curve_to(x + r * 0.2, y - r * 1.2, x + r, y - r * 0.6, x + r, y)
    ctx.arc(x, y, r, 0, math.pi)
    ctx.curve_to(x - r, y - r * 0.6, x - r * 0.2, y - r * 1.2, x, y - r * 1.8); ctx.close_path()
    ctx.set_source_rgba(*col, 0.3 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(3); ctx.stroke()


def warn(ctx, cx, cy, s, a):
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.move_to(0, -110); ctx.line_to(125, 100); ctx.line_to(-125, 100); ctx.close_path()
    ctx.set_source_rgba(*AM, 0.15 * a); ctx.fill_preserve(); ctx.set_source_rgba(*AM, a); ctx.set_line_width(7); ctx.stroke()
    text(ctx, "!", 0, 75, F_BIG, 130, AM, a, align="center"); ctx.restore()


def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        jar(ctx, 270, 760, 0.85, CY, k)
        scale_icon(ctx, 720, 760, 0.8, 0.15 + 0.45 * ease((u - 0.6) / 1.6), ease((u - 0.2) / 0.4))
        ku = easeb((u - 1.2) / 0.4)
        if ku > 0:
            ctx.move_to(720, 600); ctx.line_to(720, 500); ctx.set_source_rgba(*CO, ku); ctx.set_line_width(7); ctx.stroke()
            ctx.move_to(690, 535); ctx.line_to(720, 500); ctx.line_to(750, 535); ctx.stroke()
        kq = easeb((u - lt(0) - 2.4) / 0.5)
        if kq > 0:
            ctx.save(); ctx.translate(540, 1085); ctx.scale(kq, kq)
            text(ctx, "¿ES GRASA?", 0, 0, F_BIG, 100, CO, 1, align="center"); ctx.restore()
    elif i == 1:
        n = int(clamp((u - 0.1) / 2.4) * 143)
        for j in range(n):
            c = j % 13; r = j // 13
            x = 210 + c * 55; y = 530 + r * 34
            ctx.new_path(); ctx.arc(x, y, 11, 0, 6.283); ctx.set_source_rgba(*IC, 0.25 * k); ctx.fill_preserve(); ctx.set_source_rgba(*IC, 0.9 * k); ctx.set_line_width(2); ctx.stroke()
        kb = easeb((u - lt(1) - 3.4) / 0.5)
        if kb > 0:
            rrect(ctx, 270, 920, 540, 150, 30); ctx.set_source_rgba(0.02, 0.05, 0.09, 0.85 * kb); ctx.fill_preserve(); ctx.set_source_rgba(*CO, kb); ctx.set_line_width(4); ctx.stroke()
            ctx.save(); ctx.translate(540, 1030); ctx.scale(kb, kb)
            text(ctx, "+0,86 KG", 0, 0, F_BIG, 104, CO, 1, align="center"); ctx.restore()
    elif i == 2:
        for j, (lab, col, x) in enumerate((("SÍ", CO, 330), ("NO", GR, 750))):
            kk = easeb((u - 0.2 - j * 0.25) / 0.5)
            if kk <= 0: continue
            ctx.save(); ctx.translate(x, 760); ctx.scale(kk, kk)
            ctx.new_path(); ctx.arc(0, 0, 150, 0, 6.283); ctx.set_source_rgba(*col, 0.14); ctx.fill_preserve(); ctx.set_source_rgba(*col, 1); ctx.set_line_width(6); ctx.stroke()
            text(ctx, lab, 0, 55, F_BIG, 150, col, 1, align="center"); ctx.restore()
        cur = "▌" if int(t * 2.5) % 2 == 0 else " "
        text(ctx, "COMENTA ANTES DEL FINAL" + cur, 540, 1010, F_MONO, 34, AM, ease((u - 1.0) / 0.4), align="center", bold=True)
    elif i == 3:
        kv = ease((u - 0.2) / 1.4)
        vbars(ctx, [("PESO\nTOTAL", 0.86, CO), ("MASA LIBRE\nDE GRASA", 0.82, GR)], 230, 930, 240, 140, 380, kv, k, label_size=26)
        for j, (s, x, col) in enumerate((("+0,86 KG", 350, CO), ("+0,82 KG", 730, GR))):
            kk = ease((kv - 0.6 - j * 0.15) / 0.3)
            if kk > 0: text(ctx, s, x, 930 - 380 * [0.86, 0.82][j] - 24, F_BIG, 58, col, kk, align="center")
        kf = easeb((u - lt(3) - 3.6) / 0.5)
        if kf > 0:
            rrect(ctx, 220, 1030, 640, 66, 33); ctx.set_source_rgba(*GR, 0.12 * kf); ctx.fill_preserve(); ctx.set_source_rgba(*GR, kf); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "% DE GRASA: −0,28 PUNTOS", 540, 1075, F_MONO, 30, WH, kf, align="center", bold=True)
    elif i == 4:
        fiber_bundle(ctx, 240, 640, 600, 300, 6, ease((u - 1.0) / 2.5), t, k, col_on=IC, col_off=CY)
        for j in range(9):
            ph = ((u * 0.55 + j / 9) % 1)
            x = 260 + (j * 67) % 560
            y = 520 + ph * 250
            a = k * (1 - ph) * clamp(u / 0.6)
            drop(ctx, x, y, 14, IC, a)
        kt = easeb((u - lt(4) - 2.6) / 0.5)
        if kt > 0:
            rrect(ctx, 230, 990, 620, 70, 35); ctx.set_source_rgba(*IC, 0.12 * kt); ctx.fill_preserve(); ctx.set_source_rgba(*IC, kt); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "AGUA → DENTRO DEL MÚSCULO", 540, 1037, F_MONO, 30, WH, kt, align="center", bold=True)
    elif i == 5:
        bob = -abs(math.sin(t * 2.4)) * 30
        y = 600 + bob
        ctx.move_to(250, y); ctx.line_to(830, y); ctx.set_source_rgba(*WH, 0.9 * k); ctx.set_line_width(10); ctx.stroke()
        for sx in (-1, 1):
            for q, (hh0, ww) in enumerate([(170, 34), (130, 26)]):
                x = 540 + sx * (215 + q * 40)
                rrect(ctx, x - ww / 2, y - hh0 / 2, ww, hh0, 8); ctx.set_source_rgba(*CY, 0.15 * k); ctx.fill_preserve()
                ctx.set_source_rgba(*CY, k); ctx.set_line_width(4); ctx.stroke()
        kj = ease((u - 0.3) / 0.4)
        if kj > 0:
            rrect(ctx, 400, 680, 280, 60, 30); ctx.set_source_rgba(*CY, 0.15 * kj); ctx.fill_preserve(); ctx.set_source_rgba(*CY, kj); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "+ CREATINA", 540, 722, F_MONO, 28, WH, kj, align="center", bold=True)
        kb = ease((u - lt(5) - 2.4) / 0.5)
        if kb > 0:
            for j, (lab, col, x) in enumerate((("SOLO PESAS", MU, 340), ("PESAS + CREATINA", GR, 740))):
                kk = ease((kb - j * 0.3) / 0.7)
                hh = [110, 190][j] * kk
                rrect(ctx, x - 90, 1050 - hh, 180, hh, 14); ctx.set_source_rgba(*col, 0.22); ctx.fill_preserve(); ctx.set_source_rgba(*col, 0.95); ctx.set_line_width(3); ctx.stroke()
                sz = fit_size(ctx, lab, F_MONO, 24, 300, True)
                text(ctx, lab, x, 1050 + 36, F_MONO, sz, col, kk, align="center", bold=True)
            text(ctx, "MASA MAGRA", 540, 820, F_BIG, 50, WH, kb, align="center")
    elif i == 6:
        warn(ctx, 300, 760, 1.0, easeb((u - 0.1) / 0.5))
        scale_icon(ctx, 740, 780, 0.75, 0.62, ease((u - 0.4) / 0.4), col=AM)
        kt = easeb((u - 1.0) / 0.5)
        if kt > 0:
            rrect(ctx, 220, 990, 640, 76, 38); ctx.set_source_rgba(*AM, 0.12 * kt); ctx.fill_preserve(); ctx.set_source_rgba(*AM, kt); ctx.set_line_width(3); ctx.stroke()
            text(ctx, "CATEGORÍA DE PESO: ~1 KG CUENTA", 540, 1040, F_MONO, 28, WH, kt, align="center", bold=True)
    elif i == 7:
        jar(ctx, 540, 640, 0.95, CY, k)
        k2 = easeb((u - 0.3) / 0.5)
        if k2 > 0:
            ctx.save(); ctx.translate(540, 1000); ctx.scale(k2, k2)
            text(ctx, "SÍGUEME", 0, 0, F_BIG, 130, CY, 1, align="center"); ctx.restore()


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "CREATINA · PARTE 2", W / 2, 214, CY, k, 30)
        title(ctx, "LA BALANZA SUBE…", WH, 380, 100, k)
    elif i == 1:
        pill(ctx, "METAANÁLISIS · 143 ENSAYOS", W / 2, 214, CY, k, 28, filled=True)
        title(ctx, "¿CUÁNTO SUBE EL PESO?", WH, 380, 94, k)
        src(ctx, "Pashayee-Khamene et al., J Int Soc Sports Nutr 2024 · doi:10.1080/15502783.2024.2380058", k, 1130)
    elif i == 2:
        pill(ctx, "TU APUESTA", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "¿ESE KILO ES GRASA?", WH, 380, 100, k)
    elif i == 3:
        pill(ctx, "RESULTADO · PROMEDIO", W / 2, 214, GR, k, 30, filled=True)
        title(ctx, "NO ES GRASA", WH, 380, 110, k)
        src(ctx, "Pashayee-Khamene et al., JISSN 2024 · 143 ensayos aleatorizados", k, 1140)
    elif i == 4:
        pill(ctx, "POR QUÉ SUBE", W / 2, 214, IC, k, 30, filled=True)
        title(ctx, "AGUA EN EL MÚSCULO", WH, 380, 100, k)
        text(ctx, "ESQUEMA", W / 2, 1110, F_MONO, 22, AM, k, align="center", bold=True)
        src(ctx, "Antonio et al., J Int Soc Sports Nutr 2021 · doi:10.1186/s12970-021-00412-w", k, 1145)
    elif i == 5:
        pill(ctx, "CON PESAS · 63 ESTUDIOS", W / 2, 214, CY, k, 28, filled=True)
        title(ctx, "MÁS MASA MAGRA", WH, 380, 104, k)
        text(ctx, "ESQUEMA · ALTURAS ILUSTRATIVAS", W / 2, 1150, F_MONO, 20, AM, ease((u - lt(5) - 2.4) / 0.5), align="center", bold=True)
        src(ctx, "Wang et al., J Int Soc Sports Nutr 2026 · 1.489 personas · doi:10.1080/15502783.2026.2718316", k, 1185)
    elif i == 6:
        pill(ctx, "OJO", W / 2, 214, AM, k, 32, filled=True)
        title(ctx, "SI COMPITES POR PESO", WH, 380, 98, k)
        src(ctx, "Australian Institute of Sport · creatina: consideraciones", k, 1110)
    elif i == 7:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 55 · SUPLEMENTOS")
