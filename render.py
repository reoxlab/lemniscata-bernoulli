#!/usr/bin/env python3
"""Render «lemniscata-bernoulli» (Reox Lab, 45,0 s, 1080x1920, 30 fps).

Esqueleto maestro: gancho (0-3 s), focos y producto (3-20 s),
código breve (20-24 s), contraste elipse/lemniscata (24-36 s),
veredicto con área y longitud (36-42 s), tarjeta (42-45 s).
Logo v2 en cabecera, español, SI, una cifra por plano.
Música: clásica techno famosa por slug MD5%10 = 6 (Nachtmusik).
"""
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from modelo import C, curva, mediciones, producto

W, H, FPS, DUR = 1080, 1920, 30, 45.0
CARBON = (19, 19, 21); VINO = (128, 0, 30); DORADO = (204, 167, 87)
CREMA = (245, 238, 225); GRIS = (170, 165, 155); ROSA = (232, 116, 133)
CIAN = (94, 200, 216)
MED = mediciones(); X, Y = curva(3000)
AQUI = Path(__file__).parent
CX, CY, ESC = 540, 900, 172.0  # centro y px por metro


def fuente(tam, mono=False):
    """Carga Montserrat (o mono) del tamaño dado; devuelve ImageFont."""
    rutas = ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",) if mono else (
        str(Path.home() / ".fonts" / "Montserrat-Variable.ttf"),
        "/usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    for r in rutas:
        if Path(r).exists():
            f = ImageFont.truetype(r, tam)
            try:
                f.set_variation_by_name("Bold")
            except Exception:
                pass
            return f
    return ImageFont.load_default()


def logo(tam):
    """Logo v2 en círculo de lado tam px, RGBA transparente fuera."""
    img = Image.open(AQUI / "assets" / "logo-v2.png").convert("RGB").resize((tam, tam), Image.LANCZOS)
    m = Image.new("L", (tam, tam), 0)
    ImageDraw.Draw(m).ellipse((0, 0, tam - 1, tam - 1), fill=255)
    out = Image.new("RGBA", (tam, tam), (0, 0, 0, 0)); out.paste(img, (0, 0), m)
    return out


LOGO = logo(108); LOGO_GRANDE = logo(430)


def px(x, y):
    """Convierte metros a píxeles del lienzo; devuelve (px, py)."""
    return (CX + x * ESC, CY - y * ESC)


def texto(d, s, y, tam, color=CREMA, mono=False):
    """Dibuja texto centrado en horizontal a la altura y (px)."""
    f = fuente(tam, mono)
    d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=color)


def cabecera(img, d):
    """Pega logo v2, nombre y pastilla de herramienta en cabecera."""
    img.paste(LOGO, (36, 36), LOGO)
    d.text((164, 52), "REOX LAB", font=fuente(54), fill=CREMA)
    d.rounded_rectangle((164, 122, 164 + 430, 122 + 52), 26, fill=VINO)
    d.text((164 + 28, 122 + 8), "Python · NumPy", font=fuente(34), fill=CREMA)


def dibuja_curva(d, frac, color=DORADO, ancho=10, elipse=False):
    """Traza la fracción frac de la curva (o elipse de contraste).

    Parámetros: d (ImageDraw), frac en [0,1], color, ancho (px),
    elipse (True: elipse a=2,83 m, b=2 m con los mismos focos).
    """
    n = max(2, int(len(X) * frac))
    if elipse:
        t = np.linspace(0, 2 * np.pi, 3000)
        xs, ys = 2.828 * np.cos(t), 2.0 * np.sin(t)
        pts = [px(float(a), float(b)) for a, b in zip(xs[:n], ys[:n])]
    else:
        pts = [px(float(a), float(b)) for a, b in zip(X[:n], Y[:n])]
    d.line(pts, fill=color, width=ancho, joint="curve")


def focos(d, punto=None):
    """Marca los focos (±2,0) y, si se da, el punto y sus segmentos."""
    for fx in (-C, C):
        p = px(fx, 0)
        d.ellipse((p[0] - 16, p[1] - 16, p[0] + 16, p[1] + 16), fill=ROSA)
    if punto is not None:
        p = px(*punto)
        d.line([px(-C, 0), p], fill=CIAN, width=6)
        d.line([px(C, 0), p], fill=ROSA, width=6)
        d.ellipse((p[0] - 20, p[1] - 20, p[0] + 20, p[1] + 20), fill=CREMA)


def fotograma(t):
    """Genera el fotograma del instante t (s); devuelve imagen RGB."""
    img = Image.new("RGB", (W, H), CARBON); d = ImageDraw.Draw(img)
    cabecera(img, d)
    # Ejes suaves
    d.line([(60, CY), (1020, CY)], fill=(60, 58, 62), width=3)
    d.line([(CX, 360), (CX, 1480)], fill=(60, 58, 62), width=3)
    if t < 3:  # gancho
        dibuja_curva(d, min(1.0, t / 2.4))
        texto(d, "¿Un ocho perfecto?", 240, 72)
        texto(d, "Lo dibuja una sola regla", 1520, 52, GRIS)
    elif t < 10:  # focos
        dibuja_curva(d, 1.0); focos(d)
        texto(d, "Dos focos, a 4 m", 240, 68)
        texto(d, "F₁ y F₂ en (±2, 0) m", 1520, 52, GRIS)
    elif t < 20:  # punto recorriendo, producto constante
        dibuja_curva(d, 1.0)
        i = int(((t - 10) / 10.0) * len(X)) % len(X)
        focos(d, (float(X[i]), float(Y[i])))
        texto(d, "El producto no cambia", 240, 64)
        texto(d, "d₁ · d₂ = 4,00 m²", 1520, 76, DORADO)
    elif t < 24:  # núcleo técnico
        dibuja_curva(d, 1.0, color=(90, 80, 60), ancho=6); focos(d)
        d.rounded_rectangle((70, 1380, 1010, 1620), 24, fill=(32, 30, 34))
        for j, linea in enumerate(["d = 1 + sin(t)**2",
                                   "x = c·√2·cos(t)/d",
                                   "y = c·√2·sin(t)·cos(t)/d"]):
            d.text((110, 1410 + j * 64), linea, font=fuente(44, mono=True), fill=CIAN)
        texto(d, "(x²+y²)² = 2c²(x²−y²)", 240, 60)
    elif t < 36:  # contraste elipse vs lemniscata
        u = (t - 24) / 12.0
        if u < 0.5:
            dibuja_curva(d, 1.0, color=CIAN, elipse=True); focos(d)
            texto(d, "Elipse: la SUMA es constante", 240, 56)
            texto(d, "d₁ + d₂ = 5,66 m", 1520, 72, CIAN)
        else:
            dibuja_curva(d, 1.0); focos(d)
            texto(d, "Lemniscata: el PRODUCTO", 240, 60)
            texto(d, "d₁ · d₂ = 4,00 m²", 1520, 72, DORADO)
    elif t < 42:  # veredicto
        dibuja_curva(d, 1.0); focos(d)
        texto(d, "Bernoulli, 1694", 240, 68)
        if t < 39:
            texto(d, "Área total: 8,00 m²", 1520, 68, DORADO)
        else:
            texto(d, f"Recorrido: {MED['longitud']:.2f} m".replace(".", ","), 1520, 68, DORADO)
    else:  # tarjeta final
        img.paste(LOGO_GRANDE, ((W - 430) // 2, 430), LOGO_GRANDE)
        texto(d, "Ciencia y tecnología sin humo", 960, 58)
        texto(d, "@reoxlab", 1080, 72, DORADO)
    if t < 42:
        texto(d, "Música clásica de dominio público, sintetizada en código", 1820, 30, GRIS)
    return img


def main():
    """Renderiza los 1350 fotogramas y muxea con la música techno."""
    salida = AQUI / "video" / "lemniscata-bernoulli-9x16-v100.mp4"
    salida.parent.mkdir(exist_ok=True)
    musica = Path.home() / "musica-clasica-sintetizada" / "techno" / "mozart-nachtmusik-techno-45s.wav"
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(musica), "-t", str(DUR), "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
           "-c:a", "aac", "-b:a", "192k", "-shortest", str(salida)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i in range(int(FPS * DUR)):
        proc.stdin.write(fotograma(i / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    # Portada t=30 s
    fotograma(30.0).save(AQUI / "video" / "lemniscata-bernoulli-portada.png")
    print(salida, MED)


if __name__ == "__main__":
    main()
