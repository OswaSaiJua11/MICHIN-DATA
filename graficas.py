import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def grafica_puntualidad(tabla):
    """Dibuja la distribución de las respuestas aplicables."""
    figura, eje = plt.subplots(figsize=(7, 4.4), layout="constrained")
    etiquetas = []
    for respuesta, porcentaje in zip(tabla["Respuesta"], tabla["Porcentaje"]):
        etiquetas.append(f"{respuesta} ({porcentaje:.2f} %)")

    porciones, _ = eje.pie(
        tabla["Conteo"],
        startangle=90,
        colors=["#007C83", "#E9A345", "#C46258"],
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
    )
    eje.set_title("Entrada en el horario del boleto")
    eje.legend(
        porciones,
        etiquetas,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.04),
        frameon=False,
    )

    return figura

def grafica_espera(esperas, columna, vista_detalle=False, orden=None):
    """Compara los minutos de espera por día, hora o canal de compra."""
    etiquetas = {
        "día": "Día de visita",
        "hora": "Hora de llegada",
        "canal": "Canal de compra",
    }
    figura, eje = plt.subplots(figsize=(9, 5), layout="constrained")

    sns.boxplot(
        order=orden,
        data=esperas,
        x=columna,
        y="minutos",
        color="#68B8C2",
        ax=eje,
    )

    titulo = f"Tiempo de espera por {etiquetas[columna].lower()}"
    if vista_detalle:
        eje.set_ylim(0, 60)
        titulo += " · Vista de 0 a 60 min"

    eje.set_title(titulo)
    eje.set_xlabel(etiquetas[columna])
    eje.set_ylabel("Minutos de espera")
    eje.tick_params(axis="x", labelrotation=25)
    eje.grid(axis="y", alpha=0.25)

    return figura

# Categorías en orden natural y etiquetas cortas para las gráficas.
ORDEN_FACTORES = {
    "día": ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes",
            "Sábado", "Domingo"],
    "hora": ["Antes de las 11:00", "11:00 a 12:59", "13:00 a 14:59",
             "15:00 a 16:59", "17:00 o después"],
    "canal": ["En línea, con anticipación", "En taquilla, el mismo día"],
}

TITULOS = {
    "día": "día de visita",
    "hora": "hora de llegada",
    "canal": "canal de compra",
}

ETIQUETAS_CORTAS = {
    "Antes de las 11:00": "Antes de\nlas 11:00",
    "11:00 a 12:59": "11:00 a\n12:59",
    "13:00 a 14:59": "13:00 a\n14:59",
    "15:00 a 16:59": "15:00 a\n16:59",
    "17:00 o después": "17:00 o\ndespués",
    "En línea, con anticipación": "En línea,\ncon anticipación",
    "En taquilla, el mismo día": "En taquilla,\nel mismo día",
}

REFERENCIA_FACTOR = {
    "día": "Lunes",
    "hora": "Antes de las 11:00",
    "canal": "En taquilla, el mismo día",
}

# Diez respuestas es una alerta visual de tamaño pequeño, no una
# prueba de significancia ni una garantía de representatividad.
MIN_RESPUESTAS = 10


def resumir_esperas(esperas, factor):
    """Calcula frecuencias, promedios y medianas sin cambiar los datos."""
    resumen = esperas.groupby(factor)["minutos"].agg(
        Respuestas="count", Promedio="mean", Mediana="median",
        Mínimo="min", Máximo="max"
    )
    orden = [c for c in ORDEN_FACTORES[factor] if c in resumen.index]
    orden += [c for c in resumen.index if c not in orden]
    return resumen.reindex(orden)


def _grafica_barras_verticales(etiquetas, valores, titulo, subtitulo,
                               eje_y, colores, pocas=None):
    """Dibuja barras con etiquetas de minutos y escala desde cero."""
    figura, eje = plt.subplots(figsize=(9, 4.9), layout="constrained")
    posiciones = np.arange(len(valores))
    barras = eje.bar(posiciones, valores, width=0.60, color=colores, zorder=3)
    if pocas is not None:
        for barra, es_poca in zip(barras, pocas):
            if es_poca:
                barra.set_facecolor("#D5E4E8")
                barra.set_edgecolor("#8AA6B1")
                barra.set_hatch("///")
                barra.set_linewidth(0.8)

    for barra, valor in zip(barras, valores):
        eje.annotate(
            f"{valor:.2f} min",
            (barra.get_x() + barra.get_width() / 2, valor),
            xytext=(0, 6 if valor >= 0 else -6), textcoords="offset points",
            ha="center", va="bottom" if valor >= 0 else "top",
            fontweight="bold", fontsize=11, color="#123C4B"
        )

    eje.set_xticks(posiciones, etiquetas)
    eje.tick_params(axis="x", labelsize=10, length=0, pad=8)
    eje.set_ylim(min(0, min(valores) * 1.28),
                 max(1, max(valores) * 1.26))
    eje.set_ylabel(eje_y)
    eje.set_title(titulo + "\n" + subtitulo, loc="left", pad=14,
                  fontsize=13, color="#123C4B")
    eje.grid(axis="y", alpha=0.23, zorder=0)
    eje.set_axisbelow(True)
    for borde in ["top", "right", "left"]:
        eje.spines[borde].set_visible(False)
    eje.spines["bottom"].set_color("#91A6AD")
    eje.axhline(0, color="#91A6AD", linewidth=0.8)
    return figura


def grafica_promedio_espera(esperas, factor):
    """Grafica medias observadas y el número de respuestas por categoría."""
    tabla = resumir_esperas(esperas, factor)
    valores = tabla["Promedio"].to_numpy()
    pocas = tabla["Respuestas"].to_numpy() < MIN_RESPUESTAS
    etiquetas = [
        ETIQUETAS_CORTAS.get(c, c) + f"\n({n} respuestas)"
        for c, n in zip(tabla.index, tabla["Respuestas"])
    ]
    colores = ["#87A9BA"] * len(tabla)
    # El canal conserva ambos colores iguales. Para días y horas se
    # destacan los extremos entre los grupos con al menos 10 registros.
    validos = np.flatnonzero(~pocas)
    if factor != "canal" and len(validos) >= 2:
        menor = validos[np.argmin(valores[validos])]
        mayor = validos[np.argmax(valores[validos])]
        if valores[menor] != valores[mayor]:
            colores[menor] = "#007C83"
            colores[mayor] = "#C46B3A"
    return _grafica_barras_verticales(
        etiquetas, valores,
        "Tiempo promedio de espera por " + TITULOS[factor],
        "Datos de la encuesta · " + str(int(tabla["Respuestas"].sum()))
        + " tiempos válidos",
        "Minutos de espera (promedio)", colores, pocas
    )


def estimaciones_por_factor(coeficientes, factor):
    """Calcula tiempos estimados usando las otras dos referencias."""
    base = float(coeficientes["Intercepto"])
    valores = {}
    for categoria in ORDEN_FACTORES[factor]:
        diferencia = (0.0 if categoria == REFERENCIA_FACTOR[factor]
                      else float(coeficientes[factor + "_" + categoria]))
        valores[categoria] = base + diferencia
    return valores


def grafica_estimaciones(coeficientes, factor):
    """Compara predicciones en minutos, sin logaritmo ni recortes."""
    estimaciones = estimaciones_por_factor(coeficientes, factor)
    etiquetas = [ETIQUETAS_CORTAS.get(c, c) for c in estimaciones]
    otras = {
        "día": "Antes de las 11:00 · En taquilla, el mismo día",
        "hora": "Lunes · En taquilla, el mismo día",
        "canal": "Lunes · Antes de las 11:00",
    }
    colores = [
        "#527D99" if c == REFERENCIA_FACTOR[factor] else "#007C83"
        for c in estimaciones
    ]
    if factor == "canal":
        colores = ["#87A9BA"] * len(estimaciones)
    return _grafica_barras_verticales(
        etiquetas, list(estimaciones.values()),
        "Tiempo de espera estimado por " + TITULOS[factor],
        otras[factor],
        "Minutos de espera (estimación del modelo)", colores
    )


def grafica_canal_compra(coeficientes):
    """Conserva la función anterior usando la nueva gráfica de dos barras."""
    return grafica_estimaciones(coeficientes, "canal")


def grafica_coeficientes(coeficientes, factor=None):
    """Dibuja los coeficientes en minutos, juntos o separados por factor."""
    if factor == "canal":
        return grafica_canal_compra(coeficientes)

    referencias = {
        "día": "Lunes",
        "hora": "Antes de las 11:00",
        "canal": "En taquilla, el mismo día",
    }
    titulos = {
        "día": "Diferencias estimadas por día de visita",
        "hora": "Diferencias estimadas por hora de llegada",
        "canal": "Diferencias estimadas por canal de compra",
    }
    orden_dias = [
        "día_Martes", "día_Miércoles", "día_Jueves",
        "día_Viernes", "día_Sábado", "día_Domingo",
    ]

    minutos = coeficientes.drop("Intercepto")
    if factor is None:
        minutos = minutos.sort_values()
        titulo = "Diferencias estimadas frente a las categorías de referencia"
    else:
        if factor not in referencias:
            raise ValueError("Factor desconocido.")
        minutos = minutos[minutos.index.str.startswith(factor + "_")]
        if factor == "día":
            minutos = minutos.reindex(orden_dias)
        titulo = titulos[factor] + "\nReferencia: " + referencias[factor]

    etiquetas = [nombre.split("_", 1)[1] for nombre in minutos.index]
    colores = ["#C46258" if valor > 0 else "#007C83" for valor in minutos]

    figura, eje = plt.subplots(
        figsize=(9, max(3.6, 1.8 + len(minutos) * 0.70)),
        layout="constrained"
    )
    barras = eje.barh(etiquetas, minutos, color=colores, height=0.52)
    eje.invert_yaxis()
    # Mostrar cada valor por encima de su barra, en el extremo correspondiente.
    for barra, valor in zip(barras, minutos):
        eje.annotate(
            f"{valor:+.2f} min",
            (valor, barra.get_y()),
            xytext=(0, 3), textcoords="offset points",
            ha="left" if valor < 0 else "right", va="bottom",
            color="#123C4B", fontweight="bold", fontsize=10
        )
    eje.margins(y=0.10)
    eje.axvline(0, color="gray", linewidth=1)
    eje.margins(x=0.18)
    eje.grid(axis="x", alpha=0.18)
    eje.set_axisbelow(True)
    eje.set_title(titulo)
    eje.set_xlabel("Diferencia estimada en minutos de espera")
    return figura


if __name__ == "__main__":
    from datos import cargar_datos, preparar_esperas, resumir_puntualidad
    from modelo import ajustar_modelo

    datos = cargar_datos()
    grafica_puntualidad(resumir_puntualidad(datos))

    esperas = preparar_esperas(datos)
    for factor in ["día", "hora", "canal"]:
        grafica_promedio_espera(esperas, factor)

    _, coeficientes = ajustar_modelo(esperas)
    for factor in ["día", "hora", "canal"]:
        grafica_estimaciones(coeficientes, factor)

    plt.show()