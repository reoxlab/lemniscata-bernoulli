"""Pruebas del modelo de la lemniscata (valores analíticos conocidos)."""
import numpy as np

from modelo import C, curva, mediciones, producto


def test_producto_constante():
    """El producto de distancias vale C² en toda la curva."""
    x, y = curva(20000)
    assert np.max(np.abs(producto(x, y) - C ** 2)) < 1e-9


def test_ecuacion_implicita():
    """Los puntos cumplen (x²+y²)² = 2C²(x²−y²)."""
    x, y = curva(20000)
    lhs = (x ** 2 + y ** 2) ** 2
    rhs = 2.0 * C ** 2 * (x ** 2 - y ** 2)
    assert np.max(np.abs(lhs - rhs)) < 1e-8


def test_mediciones():
    """Área 2C², alcance x = C√2 e y = C/2, longitud positiva."""
    m = mediciones()
    assert abs(m["area"] - 2.0 * C ** 2) < 1e-6
    assert abs(m["x_max"] - C * np.sqrt(2.0)) < 1e-3
    assert abs(m["y_max"] - C / 2.0) < 1e-3
    assert 14.0 < m["longitud"] < 15.5
