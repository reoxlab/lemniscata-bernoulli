"""Modelo medido de la lemniscata de Bernoulli para Reox Lab.

Focos en (±C, 0) metros; la curva cumple (x²+y²)² = 2C²(x²−y²)
y el producto de distancias a los focos es constante e igual a C².
"""
import numpy as np

C = 2.0  # semidistancia focal, en metros


def curva(n=4000):
    """Puntos paramétricos de la lemniscata.

    Parámetro: n (número de muestras en t ∈ [0, 2π)). Devuelve
    (x, y) en metros, arrays de longitud n, recorriendo ambos lóbulos.
    """
    t = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False)
    d = 1.0 + np.sin(t) ** 2
    x = C * np.sqrt(2.0) * np.cos(t) / d
    y = C * np.sqrt(2.0) * np.sin(t) * np.cos(t) / d
    return x, y


def producto(x, y):
    """Producto de distancias a los dos focos.

    Parámetros: x, y (coordenadas en metros, escalares o arrays).
    Devuelve d1·d2 en m²; sobre la curva vale C² = 4 m².
    """
    return np.hypot(x - C, y) * np.hypot(x + C, y)


def mediciones():
    """Cifras medidas numéricamente para mostrar en pantalla.

    Sin parámetros. Devuelve dict con error máximo del producto
    constante (m²), alcance en x e y (m), área total (m², fórmula
    2C² verificada por integración polar de un lóbulo ×2) y
    longitud de arco (m, suma de segmentos con 200 000 muestras).
    """
    x, y = curva(200000)
    err = float(np.max(np.abs(producto(x, y) - C ** 2)))
    longitud = float(np.sum(np.hypot(np.diff(np.append(x, x[0])),
                                      np.diff(np.append(y, y[0])))))
    # Área: en polares r² = 2C²cos(2θ); un lóbulo integra C², total 2C².
    th = np.linspace(-np.pi / 4, np.pi / 4, 200001)
    area = float(2.0 * np.trapezoid(C ** 2 * np.cos(2.0 * th), th))
    return {"error_producto": err, "x_max": float(np.max(np.abs(x))),
            "y_max": float(np.max(np.abs(y))), "area": area,
            "longitud": longitud, "producto": C ** 2}
