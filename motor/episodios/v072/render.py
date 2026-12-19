"""v072 · ¿Levantar pesas te hace correr más lento? (mito vs. realidad: metaanálisis de 16 estudios, economía de
carrera ≈4 % mejor; metaanálisis 2024: cargas altas mejoran pruebas contrarreloj; revisión de 24 estudios: sin
cambios negativos en composición corporal; hipótesis músculo-tendón; cómo hacerlo) · serie CORRER + PESAS ·
paleta índigo noche + naranja pista + lima + lila
Uso: en la carpeta del episodio (con timeline.json):
  python3 render.py preview 2 8 ...   |   python3 render.py part 0 2
"""
import sys, math
sys.path.insert(0, "/home/claude/lab")
import numpy as np
import engine, engine_ext

ACC = (1.0, 0.55, 0.24)   # naranja pista


def _bg(c0, c1):
    y, x = np.mgrid[0:engine.H, 0:engine.W]
    d = np.sqrt(((x - engine.W / 2) / engine.W) ** 2 + ((y - engine.H * 0.42) / engine.H) ** 2)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    rgb = np.array(c0) * (1 - k) + np.array(c1) * k
    img = np.zeros((engine.H, engine.W, 4), np.float32)
    img[..., 2] = rgb[..., 0]; img[..., 1] = rgb[..., 1]; img[..., 0] = rgb[..., 2]; img[..., 3] = 1
    return img


engine.CY = engine_ext.CY = ACC
engine.BG = engine_ext.BG = _bg([0.055, 0.035, 0.105], [0.012, 0.008, 0.030])
from engine_ext import *
CY = ACC
OR = ACC
LI = (0.72, 1.0, 0.36)    # lima
LL = (0.74, 0.64, 1.0)    # lila
NO = (1.0, 0.40, 0.45)


def title(ctx, s, color=WH, y=380, size=90, a=1.0):
    sz = fit_size(ctx, s, F_BIG, size, W - 300)
    text(ctx, s, W / 2, y, F_BIG, sz, color, a, align="center")


def src(ctx, s, k, y=1110):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300)
    text(ctx, s, W / 2, y, F_MONO, sz, MU, k, align="center")


def note(ctx, s, k, y=1072, col=AM):
    sz = fit_size(ctx, s, F_MONO, 21, W - 300, True)
    text(ctx, s, W / 2, y, F_MONO, sz, col, k, align="center", bold=True)


def pop(ctx, s, x, y, size, col, k, sub=None, subcol=WH):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    text(ctx, s, 0, 0, F_BIG, size, col, 1, align="center")
    if sub: text(ctx, sub, 0, 56, F_MONO, 30, subcol, 1, align="center", bold=True)
    ctx.restore()


# ------------------------------------------------------------------ módulos del episodio
def runner(ctx, cx, cy, s, t, a, col=LL, load=0.0, speed=1.0):
    """corredor de perfil (mira a la derecha) con zancada animada; load>0 le pone una mochila de peso"""
    if a <= 0: return
    ph = t * 7.0 * speed
    ctx.save(); ctx.translate(cx, cy + 6 * abs(math.sin(ph)) ); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    hip = (0, 0); neck = (28, -150)

    def limb(base, a1, a2, l1, l2, w, alpha):
        kx = base[0] + l1 * math.sin(a1); ky = base[1] + l1 * math.cos(a1)
        fx = kx + l2 * math.sin(a2); fy = ky + l2 * math.cos(a2)
        ctx.move_to(*base); ctx.line_to(kx, ky); ctx.line_to(fx, fy)
        ctx.set_source_rgba(*col, alpha * a); ctx.set_line_width(w); ctx.stroke()

    for sgn, al in ((-1, 0.45), (1, 1.0)):      # pierna/brazo de atrás más tenue
        sw = sgn * math.sin(ph)
        limb(hip, 0.75 * sw, 0.75 * sw - 0.55 - 0.45 * max(0, -sw), 92, 96, 16, al)
        limb((neck[0] - 6, neck[1] + 18), -0.9 * sw, -0.9 * sw + 1.5, 62, 58, 12, al)
    ctx.move_to(*hip); ctx.line_to(*neck); ctx.set_source_rgba(*col, a); ctx.set_line_width(18); ctx.stroke()
    ctx.new_path(); ctx.arc(neck[0] + 12, neck[1] - 42, 30, 0, 6.283)
    ctx.set_source_rgba(*col, 0.18 * a); ctx.fill_preserve(); ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()
    if load > 0:
        rrect(ctx, -58, -140, 52, 96, 12); ctx.set_source_rgba(*NO, 0.3 * load * a); ctx.fill_preserve()
        ctx.set_source_rgba(*NO, load * a); ctx.set_line_width(5); ctx.stroke()
        text(ctx, "KG", -32, -82, F_MONO, 22, WH, load * a, align="center", bold=True)
    ctx.restore()


def track(ctx, x0, x1, y, t, a, speed=1.0, col=OR):
    """pista: líneas de carril que se desplazan"""
    if a <= 0: return
    for j, yy in enumerate((y, y + 26)):
        ctx.move_to(x0, yy); ctx.line_to(x1, yy); ctx.set_source_rgba(*col, (0.7 - 0.35 * j) * a); ctx.set_line_width(4); ctx.stroke()
    off = (t * speed * 260) % 80
    x = x0 - 80 + (80 - off)
    while x < x1:
        if x > x0:
            fa = clamp((x - x0) / 100) * clamp((x1 - x) / 100)
            ctx.move_to(x, y + 13); ctx.line_to(min(x + 40, x1), y + 13)
            ctx.set_source_rgba(*WH, 0.4 * a * fa); ctx.set_line_width(4); ctx.stroke()
        x += 80


def small_bar(ctx, cx, cy, s, a, col=OR, bob=0.0):
    """barra con discos (pequeña)"""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy + bob); ctx.scale(s, s)
    ctx.move_to(-170, 0); ctx.line_to(170, 0); ctx.set_source_rgba(*WH, 0.9 * a); ctx.set_line_width(9); ctx.stroke()
    for sg in (-1, 1):
        for k, (h, w) in enumerate([(130, 30), (96, 22)]):
            x = sg * (112 + k * 34)
            rrect(ctx, x - w / 2, -h / 2, w, h, 7); ctx.set_source_rgba(*col, 0.2 * a); ctx.fill_preserve()
            ctx.set_source_rgba(*col, a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def tank(ctx, x, y, w, h, lvl, a, col=LI, label=None):
    """estanque/depósito con nivel"""
    if a <= 0: return
    rrect(ctx, x, y, w, h, 22); ctx.set_source_rgba(*WH, 0.05 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*WH, 0.6 * a); ctx.set_line_width(4); ctx.stroke()
    hh = (h - 16) * clamp(lvl)
    if hh > 2:
        rrect(ctx, x + 8, y + h - 8 - hh, w - 16, hh, 14); ctx.set_source_rgba(*col, 0.35 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*col, a); ctx.set_line_width(3); ctx.stroke()
    if label: text(ctx, label, x + w / 2, y + h + 46, F_MONO, 26, WH, a, align="center", bold=True)


def spring(ctx, x, y0, y1, n, a, col=LI, w=34):
    """resorte vertical (tendón) entre y0 y y1"""
    if a <= 0: return
    ctx.move_to(x, y0)
    for j in range(1, 2 * n + 1):
        yy = y0 + (y1 - y0) * j / (2 * n + 1)
        ctx.line_to(x + (w if j % 2 else -w), yy)
    ctx.line_to(x, y1); ctx.set_source_rgba(*col, a); ctx.set_line_width(6); ctx.stroke()


def card(ctx, x, y, w, h, col, k, head, sub):
    if k <= 0: return
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*col, 0.10 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*col, 0.9 * k); ctx.set_line_width(4); ctx.stroke()
    sz = fit_size(ctx, head, F_BIG, 58, w - 40)
    text(ctx, head, x + w / 2, y + 74, F_BIG, sz, WH, k, align="center")
    text(ctx, sub, x + w / 2, y + 122, F_MONO, 24, col, k, align="center", bold=True)


# ------------------------------------------------------------------ escenas
def neon(ctx, i, u, d, t, lt):
    k = ease(u / 0.35)
    if i == 0:
        track(ctx, 160, 920, 860, t, k)
        runner(ctx, 470, 660, 1.0, t, k)
        kb = ease((u - 0.9) / 0.5)
        small_bar(ctx, 760, 560, 0.75, kb, bob=-18 * abs(math.sin(t * 2.4)))
        pop(ctx, "¿MÁS LENTO?", 540, 1010, 92, AM, easeb((u - 1.6) / 0.5))
    elif i == 1:
        track(ctx, 160, 920, 860, t, k, speed=0.6)
        kl = ease((u - lt(1) - 1.6) / 0.5)
        runner(ctx, 420, 660, 1.0, t, k, col=LL, load=kl, speed=0.6)
        text(ctx, "+ MÚSCULO", 760, 560, F_MONO, 40, LI, ease((u - lt(1) - 1.2) / 0.5), align="center", bold=True)
        text(ctx, "= + PESO ?", 760, 630, F_MONO, 40, NO, kl, align="center", bold=True)
    elif i == 2:
        kd = ease((u - 0.1) / 0.5)
        n = int(16 * clamp((u - 0.2) / 1.8))
        for j in range(n):
            r, c = divmod(j, 4)
            x = 330 + c * 140; y = 480 + r * 92
            ctx.new_path(); ctx.arc(x, y, 30, 0, 6.283)
            ctx.set_source_rgba(*OR, 0.22 * kd); ctx.fill_preserve(); ctx.set_source_rgba(*OR, 0.95 * kd); ctx.set_line_width(4); ctx.stroke()
        pop(ctx, "≈ 4 %", 540, 930, 140, LI, easeb((u - lt(2) - 5.4) / 0.5), "MEJOR ECONOMÍA DE CARRERA")
    elif i == 3:
        kt = ease((u - 0.1) / 0.5)
        drain = clamp((u - lt(3) - 1.0) / 3.5)
        tank(ctx, 230, 480, 220, 340, 1 - 0.55 * drain, kt, LL, "SIN PESAS")
        tank(ctx, 630, 480, 220, 340, 1 - 0.53 * drain * 0.96, kt, LI, "CON PESAS")
        text(ctx, "MISMA VELOCIDAD · ≈4 % MENOS O₂", 540, 960, F_MONO, 28, AM, ease((u - lt(3) - 2.6) / 0.5), align="center", bold=True)
        # gotas de O2 saliendo (más en SIN PESAS)
        for j in range(6):
            ph = (t * 0.9 + j / 6) % 1
            for (x, kk) in ((340, 1.0), (740, 0.78)):
                if j / 6 > kk: continue
                ctx.new_path(); ctx.arc(x + 30 * math.sin(j * 2.1), 470 - ph * 70, 9, 0, 6.283)
                ctx.set_source_rgba(*WH, 0.5 * (1 - ph) * kt); ctx.fill()
    elif i == 4:
        kc = ease((u - 0.1) / 0.5)
        clk_t = t
        ctx.new_path(); ctx.arc(540, 640, 170, 0, 6.283); ctx.set_source_rgba(*OR, 0.08 * kc); ctx.fill_preserve()
        ctx.set_source_rgba(*OR, 0.9 * kc); ctx.set_line_width(7); ctx.stroke()
        rrect(ctx, 515, 440, 50, 34, 8); ctx.set_source_rgba(*OR, kc); ctx.fill()
        for j in range(12):
            ang = j / 12 * 6.283
            ctx.move_to(540 + math.cos(ang) * 140, 640 + math.sin(ang) * 140); ctx.line_to(540 + math.cos(ang) * 160, 640 + math.sin(ang) * 160)
            ctx.set_source_rgba(*WH, 0.7 * kc); ctx.set_line_width(4); ctx.stroke()
        ang = -math.pi / 2 + clk_t * 2.2
        ctx.move_to(540, 640); ctx.line_to(540 + math.cos(ang) * 130, 640 + math.sin(ang) * 130)
        ctx.set_source_rgba(*WH, kc); ctx.set_line_width(7); ctx.stroke()
        ctx.new_path(); ctx.arc(540, 640, 12, 0, 6.283); ctx.set_source_rgba(*WH, kc); ctx.fill()
        pop(ctx, "MEJORES TIEMPOS", 540, 950, 84, LI, easeb((u - lt(4) - 3.6) / 0.5), "CON CARGAS ALTAS (≥80 % 1RM)")
    elif i == 5:
        ks = ease((u - 0.1) / 0.5)
        rrect(ctx, 410, 500, 260, 220, 40); ctx.set_source_rgba(*LL, 0.10 * ks); ctx.fill_preserve()
        ctx.set_source_rgba(*LL, 0.95 * ks); ctx.set_line_width(4); ctx.stroke()
        rrect(ctx, 460, 530, 160, 64, 12); ctx.set_source_rgba(0, 0, 0, 0.4 * ks); ctx.fill_preserve()
        ctx.set_source_rgba(*LL, 0.7 * ks); ctx.set_line_width(2); ctx.stroke()
        kq = ease((u - lt(5) - 2.4) / 0.5)
        text(ctx, "?? KG" if kq < 0.5 else "≈ IGUAL", 540, 576, F_MONO, 32, WH, ks, align="center", bold=True)
        for sx in (-55, 55):
            rrect(ctx, 540 + sx - 32, 620, 64, 80, 28); ctx.set_source_rgba(*LL, 0.35 * ks); ctx.fill()
        kc = easeb((u - lt(5) - 3.0) / 0.5)
        if kc > 0:
            ctx.save(); ctx.translate(780, 600); ctx.scale(kc, kc)
            ctx.new_path(); ctx.arc(0, 0, 56, 0, 6.283); ctx.set_source_rgba(*LI, 0.2); ctx.fill_preserve()
            ctx.set_source_rgba(*LI, 1); ctx.set_line_width(5); ctx.stroke()
            ctx.move_to(-24, 2); ctx.line_to(-6, 22); ctx.line_to(28, -20); ctx.set_line_width(9); ctx.stroke()
            ctx.restore()
        text(ctx, "SIN CAMBIOS NEGATIVOS EN", 540, 830, F_MONO, 30, WH, ease((u - lt(5) - 3.4) / 0.5), align="center", bold=True)
        text(ctx, "COMPOSICIÓN CORPORAL", 540, 875, F_MONO, 30, LI, ease((u - lt(5) - 3.4) / 0.5), align="center", bold=True)
    elif i == 6:
        kl = ease((u - 0.1) / 0.5)
        leg(ctx, 420, 430, 0.95, kl, LL, 0.06)
        comp = 0.5 + 0.5 * math.sin(t * 5)
        y0 = 650; y1 = 930 - 60 * comp
        y0 = 770; y1 = 950 - 40 * comp
        spring(ctx, 418, y0, y1, 6, ease((u - 0.6) / 0.5), LI, w=20)
        ka = ease((u - lt(6) - 2.2) / 0.5)
        text(ctx, "ENERGÍA", 620, 800, F_MONO, 30, AM, ka, align="left", bold=True)
        text(ctx, "QUE VUELVE", 620, 842, F_MONO, 30, AM, ka, align="left", bold=True)
        text(ctx, "EN CADA PASO", 620, 884, F_MONO, 30, AM, ka, align="left", bold=True)
        ctx.move_to(570, 930); ctx.line_to(570, 760); ctx.set_source_rgba(*AM, ka); ctx.set_line_width(5); ctx.stroke()
        ctx.move_to(552, 784); ctx.line_to(570, 756); ctx.line_to(588, 784); ctx.stroke()
    elif i == 7:
        c1 = ease((u - 0.2) / 0.5); c2 = ease((u - lt(7) - 2.0) / 0.5); c3 = ease((u - lt(7) - 3.4) / 0.5)
        small_bar(ctx, 540, 470, 0.7, c1, OR, bob=-12 * abs(math.sin(t * 2.4)))
        card(ctx, 170, 540, 360, 150, OR, c1, "CARGAS PESADAS", "≥80 % DE TU 1RM")
        card(ctx, 550, 540, 360, 150, LI, c2, "+ SALTOS", "PLIOMETRÍA")
        card(ctx, 170, 720, 740, 150, LL, c3, "2–3 VECES POR SEMANA", "POR 2 MESES O MÁS")
    elif i == 8:
        track(ctx, 160, 920, 800, t, k)
        runner(ctx, 540, 640, 0.85, t, k, col=LI)
        pop(ctx, "SÍGUEME", 540, 940, 100, AM, easeb((u - 0.3) / 0.5))


def txt(ctx, i, u, d, t, lt):
    k = ease(u / 0.3)
    if i == 0:
        pill(ctx, "MITO VS. REALIDAD", W / 2, 214, OR, k, 30)
        title(ctx, "¿LAS PESAS FRENAN AL CORREDOR?", WH, 380, 84, k)
    elif i == 1:
        pill(ctx, "EL MITO", W / 2, 214, NO, k, 30, filled=True)
        title(ctx, "MÁS MÚSCULO, MÁS LASTRE", WH, 380, 88, k)
    elif i == 2:
        pill(ctx, "METAANÁLISIS", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "16 ESTUDIOS EN CORREDORES", WH, 380, 88, k)
        note(ctx, "PESAS + CARRERA VS. SOLO CARRERA · ECONOMÍA DE CARRERA ≈3,9 % MEJOR (PROMEDIO)", k, 1072)
        src(ctx, "Denadai et al., Sports Med 2017 · doi:10.1007/s40279-016-0604-z", k, 1110)
    elif i == 3:
        pill(ctx, "QUÉ ES LA ECONOMÍA", W / 2, 214, LI, k, 30, filled=True)
        title(ctx, "EL RENDIMIENTO DEL MOTOR", WH, 380, 88, k)
        note(ctx, "ESQUEMA · OXÍGENO QUE GASTAS A UNA VELOCIDAD SUBMÁXIMA (MENOS = MÁS ECONÓMICO)", k, 1072)
        src(ctx, "Blagrove et al., Sports Med 2018 · revisión de 24 estudios: mejoras de 2–8 %", k, 1110)
    elif i == 4:
        pill(ctx, "METAANÁLISIS 2024", W / 2, 214, AM, k, 30, filled=True)
        title(ctx, "¿Y EN LA CARRERA?", WH, 380, 90, k)
        note(ctx, "CARGAS ALTAS: EFECTO MODERADO EN CONTRARRELOJ Y TIEMPO HASTA EL AGOTAMIENTO", k, 1072)
        src(ctx, "Llanos-Lagos et al., Sports Med 2024 · doi:10.1007/s40279-024-02018-z", k, 1110)
    elif i == 5:
        pill(ctx, "EL PESO", W / 2, 214, LL, k, 30, filled=True)
        title(ctx, "¿TE PONES MÁS PESADO?", WH, 380, 90, k)
        note(ctx, "24 ESTUDIOS CON CORREDORES · LA COMPOSICIÓN CORPORAL NO EMPEORÓ CON LAS PESAS", k, 1072)
        src(ctx, "Blagrove et al., Sports Med 2018 · doi:10.1007/s40279-017-0835-7", k, 1110)
    elif i == 6:
        pill(ctx, "HIPÓTESIS", W / 2, 214, LI, k, 30, filled=True)
        title(ctx, "¿POR QUÉ FUNCIONA?", WH, 380, 90, k)
        note(ctx, "ESQUEMA · EXPLICACIÓN PROPUESTA: MEJORAS NEUROMUSCULARES Y DE RIGIDEZ MÚSCULO-TENDÓN", k, 1072)
        src(ctx, "Blagrove et al., Sports Med 2018", k, 1110)
    elif i == 7:
        pill(ctx, "EN LA PRÁCTICA", W / 2, 214, OR, k, 30, filled=True)
        title(ctx, "LO QUE MÁS FUNCIONÓ", WH, 380, 90, k)
        note(ctx, "COMBINAR MÉTODOS DIO EL MAYOR EFECTO · PROGRAMAS MÁS LARGOS, MÁS MEJORA", k, 1072)
        src(ctx, "Llanos-Lagos et al. 2024 · Denadai et al. 2017 · Balsalobre-Fernández et al., JSCR 2016", k, 1110)
    elif i == 8:
        title(ctx, "MÁS CIENCIA DEL ENTRENAMIENTO", WH, 380, 80, k)


run_episode(neon, txt, "EXPEDIENTE 72 · CORRER + PESAS")
