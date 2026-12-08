"""Gráficas de sostenibilidad y equidad del Acuario Michin."""

import matplotlib.pyplot as plt

from datos_sociales import tabla_escala, tabla_accesibilidad, tabla_necesidades

# Colores que conservan el estilo del dashboard original.
TURQUESA = "#007C83"
AZUL_CLARO = "#68B8C2"
CORAL = "#C46258"
AZUL_GRIS = "#8BAABA"
NARANJA = "#D59458"
TEXTO = "#123C4B"


def estilo_social(eje, barras, horizontal=False):
    """Unifica la presentación de las gráficas sin cambiar los conteos."""
    eje.bar_label(barras, padding=4, color=TEXTO, fontweight="bold", fontsize=10)
    eje.set_axisbelow(True)
    eje.grid(axis="x" if horizontal else "y", alpha=0.2)
    for lado in ["top", "right"]:
        eje.spines[lado].set_visible(False)
    eje.tick_params(colors=TEXTO)
    eje.title.set_color(TEXTO)
    eje.xaxis.label.set_color(TEXTO)
    eje.yaxis.label.set_color(TEXTO)


def grafica_ocupacion(datos):
    """Muestra las frecuencias de percepción de ocupación del 1 al 5."""
    tabla = tabla_escala(datos, "ocupacion")
    figura, eje = plt.subplots(figsize=(8, 4.5), layout="constrained")

    # Destacamos los niveles 4 y 5, definidos como percepción elevada.
    colores = [AZUL_CLARO, AZUL_CLARO, TURQUESA, CORAL, CORAL]
    barras = eje.bar(tabla["Nivel"], tabla["Conteo"], color=colores)
    eje.set_title("Percepción de ocupación del acuario")
    eje.set_xlabel("Nivel de ocupación percibida")
    eje.set_ylabel("Respuestas")
    eje.set_xticks([1, 2, 3, 4, 5])
    eje.margins(y=0.2)
    estilo_social(eje, barras)
    return figura


def grafica_barras_sociales(tabla, titulo, color):
    """Dibuja barras horizontales a partir de una tabla de categorías."""
    figura, eje = plt.subplots(figsize=(9, 4.5), layout="constrained")

    # Las barras horizontales permiten leer categorías con nombres largos.
    barras = eje.barh(tabla["Categoría"], tabla["Conteo"], color=color)
    eje.invert_yaxis()
    eje.set_title(titulo)
    eje.set_xlabel("Respuestas")
    eje.margins(x=0.2)
    estilo_social(eje, barras, horizontal=True)
    return figura


def grafica_accesibilidad(datos):
    """Representa los grupos que reportaron necesidades específicas."""
    tabla = tabla_accesibilidad(datos)
    # Reutilizamos la función de barras para evitar repetir código.
    return grafica_barras_sociales(
        tabla, "Grupos con necesidades específicas", TURQUESA
    )


def grafica_necesidades(datos):
    """Representa las necesidades reportadas durante la espera."""
    tabla = tabla_necesidades(datos)
    colores = [TURQUESA if categoria == "Lugares para sentarse" else AZUL_GRIS
               for categoria in tabla["Categoría"]]
    return grafica_barras_sociales(
        tabla, "¿Qué hizo falta durante la espera?", colores
    )


def grafica_facilidad(datos):
    """Muestra la escala confirmada: 1 muy fácil y 5 muy difícil."""
    tabla = tabla_escala(datos, "facilidad")
    figura, eje = plt.subplots(figsize=(8, 4.5), layout="constrained")
    colores = [TURQUESA, AZUL_CLARO, AZUL_GRIS, NARANJA, CORAL]
    barras = eje.bar(tabla["Nivel"], tabla["Conteo"], color=colores)
    eje.set_title("Facilidad durante la espera")
    eje.set_xlabel("Nivel de facilidad (1 a 5)")
    eje.set_ylabel("Respuestas")
    eje.set_xticks([1, 2, 3, 4, 5], ["1\nMuy fácil", "2", "3", "4", "5\nMuy difícil"])
    eje.margins(y=0.2)
    estilo_social(eje, barras)
    return figura


# Prueba independiente: no se ejecuta al importar desde Streamlit.
if __name__ == "__main__":
    from datos_sociales import cargar_datos_sociales

    datos = cargar_datos_sociales()
    grafica_ocupacion(datos)
    grafica_accesibilidad(datos)
    grafica_necesidades(datos)
    grafica_facilidad(datos)
    plt.show()
