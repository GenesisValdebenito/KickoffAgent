"""Pruebas de regresión para la calculadora determinista de proyectos."""
import math

import pytest
from src.tools import calcular_metricas_financieras


def ejecutar(inversion=100.0, flujos=None, tasa=0.10):
    return calcular_metricas_financieras.invoke({
        "inversion_inicial": inversion,
        "flujos_caja": [60.0, 60.0] if flujos is None else flujos,
        "tasa_descuento": tasa,
    })


@pytest.mark.parametrize("inversion", [0, -100, float("nan"), float("inf"), -float("inf")])
def test_inversion_debe_ser_finita_y_positiva(inversion):
    with pytest.raises(ValueError, match="inversión inicial"):
        ejecutar(inversion=inversion)


@pytest.mark.parametrize("flujos", [[], [float("nan")], [float("inf")], [1, -float("inf")]])
def test_flujos_deben_ser_validos(flujos):
    with pytest.raises(ValueError, match="flujos de caja"):
        ejecutar(flujos=flujos)


@pytest.mark.parametrize("tasa", [-1, -2, float("nan"), float("inf"), -float("inf")])
def test_tasa_debe_ser_finita_y_mayor_a_menos_uno(tasa):
    with pytest.raises(ValueError, match="tasa de descuento"):
        ejecutar(tasa=tasa)


def test_pri_fraccionario_y_compatibilidad():
    resultado = ejecutar()
    assert resultado["pri_estimado"] == "2 periodos"
    assert resultado["pri_fraccionario"] == pytest.approx(1.6667, abs=1e-4)
    assert resultado["roi_porcentual"] == "20.0%"
    assert math.isfinite(resultado["van"])


def test_sin_recuperacion_no_inventa_pri():
    resultado = ejecutar(flujos=[10, 10])
    assert resultado["pri_estimado"] == "Supera el horizonte evaluado"
    assert resultado["pri_fraccionario"] is None


def test_tir_no_calculable_no_devuelve_nan():
    resultado = ejecutar(flujos=[-10, -20])
    assert resultado["tir"] == "No calculable"


def test_inversion_nunca_se_normaliza_silenciosamente():
    with pytest.raises(ValueError):
        ejecutar(inversion=-100)
