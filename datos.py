from pathlib import Path

import pandas as pd

ARCHIVO = Path(__file__).with_name("BASE DE DATOS LIMPIA FINAL.xlsx")
HOJA = "DATOS ORDENADOS"

# Acortamos los encabezados para usarlos en los demás módulos.
COLUMNAS = {
    "¿En que día fue tu visita?": "día",
    "¿A qué hora llegaste al acuario?": "hora",
    "¿Cómo compraste tu boleto?": "canal",
    "¿Cuántos minutos esperaste aproximadamente para entrar? (Si no esperaste, escribe 0)": "minutos",
    "¿Pudiste entrar en el horario indicado en tu boleto?": "puntualidad",
}

RESPUESTAS_VALIDAS = [
    "Sí, a tiempo",
    "Sí, pero con retraso",
    "No pude entrar en ese horario",
]


def cargar_datos(archivo=ARCHIVO):
    """Lee la hoja y devuelve las cinco columnas del análisis."""
    datos = pd.read_excel(archivo, sheet_name=HOJA)
    datos.columns = datos.columns.str.strip()

    faltantes = [columna for columna in COLUMNAS if columna not in datos]
    if faltantes:
        raise ValueError(f"Faltan columnas en el Excel: {faltantes}")

    return datos[list(COLUMNAS)].rename(columns=COLUMNAS)


def resumir_puntualidad(datos):
    """Devuelve una tabla con el conteo y porcentaje de cada respuesta."""
    respuestas = datos["puntualidad"].str.strip()
    conteos = respuestas.value_counts().reindex(RESPUESTAS_VALIDAS, fill_value=0)
    total_aplicable = conteos.sum()

    tabla = conteos.rename_axis("Respuesta").reset_index(name="Conteo")
    tabla["Porcentaje"] = float("nan")
    if total_aplicable:
        tabla["Porcentaje"] = 100 * tabla["Conteo"] / total_aplicable

    return tabla


def preparar_esperas(datos):
    """Conserva las filas con tiempos de espera numéricos y válidos."""
    esperas = datos[["día", "hora", "canal", "minutos"]].copy()
    esperas["minutos"] = pd.to_numeric(esperas["minutos"], errors="coerce")
    minutos = esperas["minutos"]
    return esperas.loc[minutos.ge(0) & minutos.lt(float("inf"))].copy()


if __name__ == "__main__":
    try:
        datos = cargar_datos()
        tabla = resumir_puntualidad(datos)
        esperas = preparar_esperas(datos)

        print(f"Encuestas leídas: {len(datos)}")
        print(f"Respuestas aplicables de puntualidad: {tabla['Conteo'].sum()}")
        print(f"Filas con minutos de espera válidos: {len(esperas)}")
        print(tabla.round({"Porcentaje": 2}).to_string(index=False))
    except (OSError, ValueError, ImportError) as error:
        raise SystemExit(f"No se pudo leer la base: {error}")