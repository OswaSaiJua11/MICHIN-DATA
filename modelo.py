"""Modelo lineal de tiempos de espera en minutos, sin logaritmo."""

from pathlib import Path

import numpy as np
import pandas as pd

from datos import cargar_datos, preparar_esperas

ARCHIVO_MODELO = Path(__file__).with_name("MATRIZ_X MODELO 2.xlsx")

REFERENCIAS = {
    "día": "Lunes",
    "hora": "Antes de las 11:00",
    "canal": "En taquilla, el mismo día",
}

COLUMNAS_X = [
    "Intercepto",
    "dia_Domingo",
    "dia_Jueves",
    "dia_Martes",
    "dia_Miércoles",
    "dia_Sábado",
    "dia_Viernes",
    "hora_11:00 a 12:59",
    "hora_13:00 a 14:59",
    "hora_15:00 a 16:59",
    "hora_17:00 o después",
    "canal_En línea, con anticipación",
]


def ajustar_modelo(esperas):
    """Lee la matriz X de Excel y ajusta el modelo en minutos."""
    # A:L contiene X; M contiene G (tiempos de espera).
    tabla = pd.read_excel(
        ARCHIVO_MODELO, sheet_name="Sheet1", usecols="A:M"
    ).dropna(how="all")

    if list(tabla.columns) != COLUMNAS_X + ["G"]:
        raise ValueError("Revisa los encabezados A:M de la matriz del modelo 2.")

    if len(tabla) != len(esperas):
        raise ValueError(
            f"Matriz X: {len(tabla)} registros. "
            f"Base de datos: {len(esperas)} esperas válidas."
        )

    # El vector Y contiene los minutos directamente.
    y = pd.to_numeric(tabla["G"], errors="raise").to_numpy(dtype=float)
    if not np.isfinite(y).all() or (y < 0).any():
        raise ValueError("Hay tiempos de espera no válidos.")

    if not np.array_equal(y, esperas["minutos"].to_numpy(dtype=float)):
        raise ValueError("Los minutos de la matriz y la base no coinciden en el mismo orden.")

    # Utilizamos la matriz guardada en Excel, sin modificar sus datos.
    matriz = tabla[COLUMNAS_X].apply(pd.to_numeric, errors="raise")
    x = matriz.to_numpy(dtype=float)

    if not np.isin(x, [0, 1]).all() or not (x[:, 0] == 1).all():
        raise ValueError("Revisa los indicadores de la matriz y el intercepto.")

    # Verificamos que los indicadores coincidan con los registros de la base.
    for columna in COLUMNAS_X[1:]:
        grupo, categoria = columna.split("_", 1)
        if grupo == "dia":
            grupo = "día"
        esperado = (esperas[grupo] == categoria).astype(int).to_numpy()
        if not np.array_equal(matriz[columna].to_numpy(), esperado):
            raise ValueError(f"El indicador {columna} no coincide con la base.")

    # Mínimos cuadrados: beta = (X^T X)^(-1) X^T Y.
    # lstsq resuelve el mismo problema de forma numéricamente estable.
    valores, _, rango, _ = np.linalg.lstsq(x, y, rcond=None)
    if rango < x.shape[1]:
        raise ValueError("La matriz tiene columnas linealmente dependientes.")

    # Conservamos los nombres que utilizan los demás módulos.
    matriz.columns = matriz.columns.str.replace("dia_", "día_", regex=False)
    coeficientes = pd.Series(valores, index=matriz.columns, name="β")
    return matriz, coeficientes


# Prueba independiente: no ejecuta el dashboard.
if __name__ == "__main__":
    esperas = preparar_esperas(cargar_datos())
    matriz, coeficientes = ajustar_modelo(esperas)

    print(f"Matriz X: {matriz.shape[0]} filas y {matriz.shape[1]} columnas")
    print("\nCoeficientes sin logaritmo (minutos):")
    print(coeficientes.to_string(float_format="{:.4f}".format))

    espera_base = coeficientes["Intercepto"]
    print(f"\nEspera estimada para la combinación de referencia: {espera_base:.4f} min")

    # Evaluación de las predicciones del modelo lineal sin recortar.
    y = esperas["minutos"].to_numpy(dtype=float)
    y_estimado = matriz.to_numpy() @ coeficientes.to_numpy()
    residuos = y - y_estimado
    n, k = matriz.shape
    sse = np.sum(residuos ** 2)
    sst = np.sum((y - y.mean()) ** 2)
    print(f"MSE residual: {sse / (n - k):.4f} min²")
    print(f"RMSE: {np.sqrt(sse / n):.4f} min")
    if sst > 0:
        print(f"R²: {1 - sse / sst:.4f}")
    print(f"Predicciones negativas observadas: {np.count_nonzero(y_estimado < 0)}")
