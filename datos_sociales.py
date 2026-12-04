"""Lectura y análisis de las variables sociales del Acuario Michin."""

import pandas as pd

# Reutilizamos la ubicación del Excel y la hoja del módulo original.
from datos import ARCHIVO, HOJA

# Diccionario: encabezado original del Excel y nombre corto en Python.
COLUMNAS_SOCIALES = {
    "¿En que día fue tu visita?": "día",
    "¿A qué hora llegaste al acuario?": "hora",
    "¿Qué tan lleno percibiste el acuario durante tu recorrido?": "ocupacion",
    "¿Tú o alguien de tu grupo es persona mayor (60 años o más), "
    "tiene alguna discapacidad o movilidad reducida, o iba con bebé "
    "en brazos o en carriola?": "accesibilidad",
    "¿Qué tan fácil fue esperar para entrar?": "facilidad",
    "¿Qué hizo falta durante la espera?": "necesidades",
}

NO_APLICA = "La pregunta se agrego durante el trabajo de campo"
SIN_ACCESIBILIDAD = "Ninguna de las anteriores"
SIN_NECESIDADES = "Nada hizo falta"
ASIENTOS = "Lugares para sentarse (bancas o sillas)"


def cargar_datos_sociales(archivo=ARCHIVO):
    """Lee y prepara las seis columnas sociales sin modificar el Excel."""
    datos = pd.read_excel(archivo, sheet_name=HOJA)
    datos.columns = datos.columns.str.strip()

    # Comprobamos que todos los encabezados necesarios existan.
    faltantes = []
    for columna in COLUMNAS_SOCIALES:
        if columna not in datos.columns:
            faltantes.append(columna)
    if faltantes:
        raise ValueError(f"Faltan columnas sociales: {faltantes}")

    sociales = datos[list(COLUMNAS_SOCIALES)].rename(
        columns=COLUMNAS_SOCIALES
    ).copy()

    # Las escalas solo admiten números del 1 al 5.
    for columna in ["ocupacion", "facilidad"]:
        valores = pd.to_numeric(sociales[columna], errors="coerce")
        sociales[columna] = valores.where(valores.isin([1, 2, 3, 4, 5]))

    # Limpiamos textos sin convertir los valores vacíos en respuestas.
    for columna in ["día", "hora", "accesibilidad", "necesidades"]:
        sociales[columna] = sociales[columna].str.strip()
        sociales[columna] = sociales[columna].replace(
            [NO_APLICA, ""], float("nan")
        )
    return sociales


def calcular_porcentaje(conteo, total):
    """Calcula un porcentaje; devuelve NaN si no hay respuestas válidas."""
    if total == 0:
        return float("nan")
    return 100 * conteo / total


def calcular_indicadores(datos):
    """Devuelve conteos, denominadores y porcentajes de cuatro indicadores."""
    ocupacion = datos["ocupacion"].dropna()
    acceso = datos["accesibilidad"].dropna()
    necesidades = datos["necesidades"].dropna()

    # Cada pregunta utiliza su propio total de respuestas aplicables.
    conteos = {
        "ocupacion_alta": [int(ocupacion.isin([4, 5]).sum()), len(ocupacion)],
        "grupos_especificos": [int((acceso != SIN_ACCESIBILIDAD).sum()), len(acceso)],
        "alguna_necesidad": [int((necesidades != SIN_NECESIDADES).sum()), len(necesidades)],
        "asientos": [int((necesidades == ASIENTOS).sum()), len(necesidades)],
    }
    indicadores = {}
    for nombre, valores in conteos.items():
        conteo, total = valores
        indicadores[nombre] = {
            "conteo": conteo,
            "total": total,
            "porcentaje": calcular_porcentaje(conteo, total),
        }
    return indicadores


def tabla_escala(datos, columna):
    """Cuenta respuestas de cada nivel de ocupación o facilidad."""
    conteos = datos[columna].value_counts().reindex(
        [1, 2, 3, 4, 5], fill_value=0
    )
    return conteos.rename_axis("Nivel").reset_index(name="Conteo")


def tabla_accesibilidad(datos):
    """Agrupa necesidades específicas sin mostrar respuestas individuales."""
    respuestas = datos["accesibilidad"].dropna()
    categorias = {
        "Persona mayor (60 años o más)": "Personas mayores",
        "Carriola o bebé en brazos": "Bebé o carriola",
        "Movilidad reducida o discapacidad motriz (silla de ruedas, bastón, andadera)": "Movilidad reducida",
    }
    conteos = {"Personas mayores": 0, "Bebé o carriola": 0,
               "Movilidad reducida": 0, "Otras necesidades de accesibilidad": 0}
    for respuesta in respuestas:
        if respuesta != SIN_ACCESIBILIDAD:
            categoria = categorias.get(respuesta, "Otras necesidades de accesibilidad")
            conteos[categoria] += 1
    return pd.DataFrame({"Categoría": list(conteos), "Conteo": list(conteos.values())})


def tabla_necesidades(datos):
    """Clasifica las necesidades según las categorías del diagnóstico."""
    categorias = {
        ASIENTOS: "Lugares para sentarse",
        "Información clara sobre cuánto falta (señalización, apoyo en LSM o por voz)": "Información clara",
        "Baños o agua cerca": "Baños o agua cerca",
        "Menos ruido o menos gente alrededor (música, tránsito de la plaza)": "Menos ruido o gente",
        "Mejor trato del personal": "Mejor trato del personal",
        "Fila o acceso preferente": "Fila o acceso preferente",
    }
    conteos = {}
    for categoria in categorias.values():
        conteos[categoria] = 0
    conteos["Otras necesidades"] = 0
    for respuesta in datos["necesidades"].dropna():
        if respuesta != SIN_NECESIDADES:
            categoria = categorias.get(respuesta, "Otras necesidades")
            conteos[categoria] += 1
    return pd.DataFrame({"Categoría": list(conteos), "Conteo": list(conteos.values())})


# Prueba independiente: no se ejecuta al importar el módulo en Streamlit.
if __name__ == "__main__":
    try:
        datos = cargar_datos_sociales()
        print(f"Encuestas leídas: {len(datos)}")
        for nombre, resultado in calcular_indicadores(datos).items():
            print(f"{nombre}: {resultado['conteo']} de {resultado['total']} "
                  f"({resultado['porcentaje']:.2f} %)")
        print("\nAccesibilidad:")
        print(tabla_accesibilidad(datos).to_string(index=False))
        print("\nNecesidades:")
        print(tabla_necesidades(datos).to_string(index=False))
    except (OSError, ValueError, ImportError) as error:
        print(f"No se pudo analizar la base: {error}")
