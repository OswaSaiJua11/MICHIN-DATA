import matplotlib.pyplot as plt
import streamlit as st

from datos import cargar_datos, preparar_esperas, resumir_puntualidad
from graficas import (
    grafica_puntualidad,
    grafica_promedio_espera,
    grafica_estimaciones, resumir_esperas,
    MIN_RESPUESTAS
)
from estadistica import mostrar_estadistica
from modelo import REFERENCIAS, ajustar_modelo
from recorrido import mostrar_recorrido

# Importamos los módulos nuevos de análisis social y desarrollo sostenible.
from sostenibilidad import mostrar_sostenibilidad
from desarrollo import mostrar_desarrollo
from evidencias import mostrar_evidencias

st.set_page_config(page_title="Acuario Michin", layout="wide")
st.title("Acuario Michin")
st.write("Puntualidad y tiempos de espera en la entrada")

datos = cargar_datos()
puntualidad = resumir_puntualidad(datos)
esperas = preparar_esperas(datos)
matriz, coeficientes = ajustar_modelo(esperas)

# Pestaña de evidencia junto al modelo, sin alterar los análisis originales.
tab_puntualidad, tab_esperas, tab_modelo, tab_evidencia, tab_recorrido, tab_social = st.tabs(
    ["Puntualidad", "Tiempos de espera", "Modelo", "Evidencia", "Recorrido recomendado",
     "Bienestar e inclusión"]
)

with tab_puntualidad:
    a_tiempo = puntualidad.iloc[0]
    total_aplicable = int(puntualidad["Conteo"].sum())

    st.metric("Entraron a tiempo", f"{a_tiempo['Porcentaje']:.2f} %")
    st.caption(f"{a_tiempo['Conteo']} de {total_aplicable} respuestas aplicables.")

    columna_grafica, columna_formula = st.columns([1, 1], gap="large")

    with columna_grafica:
        if total_aplicable > 0:
            figura = grafica_puntualidad(puntualidad)
            st.pyplot(figura, width=400)
            plt.close(figura)
        else:
            st.info("No hay respuestas aplicables para graficar.")

    with columna_formula:
        with st.container(border=True):
            st.subheader("Fundamento matemático")
            st.markdown("**Frecuencia relativa porcentual**")
            st.latex(r"P_i = \frac{f_i}{n}\times 100")
            st.write("fᵢ: número de respuestas de cada categoría.")
            st.write("n: total de respuestas aplicables.")
            st.divider()
            st.markdown("**Aplicación: entrada a tiempo**")
            if total_aplicable > 0:
                conteo = int(a_tiempo["Conteo"])
                porcentaje = a_tiempo["Porcentaje"]
                st.latex(
                    rf"P = \frac{{{conteo}}}{{{total_aplicable}}}"
                    rf"\times 100 = {porcentaje:.2f}\%"
                )
                st.write("La misma fórmula se aplica a las demás categorías de respuesta.")
            else:
                st.info("No se puede calcular un porcentaje sin respuestas aplicables.")

    st.markdown("**Respuestas de la encuesta**")
    st.dataframe(
        puntualidad,
        hide_index=True,
        width="stretch",
        column_config={
            "Respuesta": st.column_config.TextColumn("Respuesta", width="large"),
            "Porcentaje": st.column_config.NumberColumn(
                "Porcentaje", format="%.2f %%"
            ),
        },
    )
    st.caption(f"De {len(datos)} encuestas, se excluyeron {len(datos) - total_aplicable} respuestas «No aplica». "
               "El criterio de selección es distinto al del análisis de tiempos de espera.")

with tab_esperas:
    c1, c2, c3 = st.columns(3)
    c1.metric("Promedio general de espera observado", f"{esperas['minutos'].mean():.2f} min")
    c2.metric("Mediana de espera", f"{esperas['minutos'].median():g} min")
    c3.metric("Tiempos válidos", len(esperas))
    st.caption(f"Promedio calculado directamente con los {len(esperas)} tiempos de espera "
               "registrados en la encuesta, no con estimaciones del modelo.")
    st.caption(f"Se analiza la espera para entrar al acuario, no el tiempo de compra del boleto. "
               f"De {len(datos)} encuestas se excluyeron {len(datos) - len(esperas)} registros con tiempos no válidos (ambiguos en esta base). "
               "Las respuestas válidas de puntualidad y de espera no corresponden necesariamente a las mismas encuestas.")

    grupos = {"Día de visita": "día", "Hora de llegada": "hora",
              "Canal de compra": "canal"}
    grupo = st.selectbox("Comparar por", list(grupos), key="factor_esperas")
    factor = grupos[grupo]
    resumen = resumir_esperas(esperas, factor)

    if resumen.empty:
        st.info("No hay tiempos válidos para esta comparación.")
    else:
        columna_grafica, columna_formula = st.columns([1.3, 1], gap="large")

        with columna_grafica:
            figura = grafica_promedio_espera(esperas, factor)
            st.pyplot(figura, width="stretch")
            plt.close(figura)
            if factor != "canal":
                st.caption(
                    "Turquesa: menor promedio entre grupos con al menos 10 respuestas. "
                    "Naranja: mayor promedio entre esos grupos. Azul grisáceo: demás grupos."
                )
            pocas = resumen[resumen["Respuestas"] < MIN_RESPUESTAS]
            if not pocas.empty:
                detalle_pocas = ", ".join(
                    f"{categoria} ({n} respuestas)"
                    for categoria, n in zip(pocas.index, pocas["Respuestas"])
                )
                st.caption("Barras rayadas: pocos datos, interpretar con cautela. "
                           + detalle_pocas + ".")
            st.caption("Promedios descriptivos de la encuesta, no predicciones del modelo.")
        with columna_formula:
            with st.container(border=True):
                st.subheader("Fundamento matemático")
                st.markdown("**Media aritmética por grupo**")
                st.latex(r"\bar{x}=\frac{\sum_{i=1}^{n}x_i}{n}")
                st.write("xᵢ: minutos de espera registrados. n: respuestas válidas del grupo.")
                st.divider()
                categoria = st.selectbox("Categoría para comprobar el cálculo",
                                         list(resumen.index), key=f"ejemplo_esperas_{factor}")
                minutos = esperas.loc[esperas[factor] == categoria, "minutos"]
                n = int(resumen.loc[categoria, "Respuestas"])
                suma = minutos.sum()
                promedio = resumen.loc[categoria, "Promedio"]
                st.latex(rf"\bar{{x}}=\frac{{{suma:g}}}{{{n}}}\approx {promedio:.2f}\ \mathrm{{min}}")
                st.caption("La misma fórmula se aplica a cada barra.")
                if n < MIN_RESPUESTAS:
                    st.caption("Esta categoría tiene pocas respuestas; interpretar con cautela.")

                if factor == "canal":
                    if {"En línea, con anticipación", "En taquilla, el mismo día"}.issubset(resumen.index):
                        canal_linea = resumen.loc["En línea, con anticipación", "Promedio"]
                        canal_taquilla = resumen.loc["En taquilla, el mismo día", "Promedio"]
                        diferencia = canal_taquilla - canal_linea
                        st.markdown("**Diferencia observada entre canales**")
                        st.latex(r"\Delta=\bar{x}_{\mathrm{taquilla}}-\bar{x}_{\mathrm{en\ línea}}")
                        st.latex(rf"\Delta\approx {canal_taquilla:.2f}-{canal_linea:.2f}={diferencia:+.2f}\ \mathrm{{min}}")
                        st.caption("La diferencia de promedios no demuestra que un canal sea mejor.")

        tabla = resumen.rename(columns={
            "Promedio": "Promedio (min)", "Mediana": "Mediana (min)",
            "Mínimo": "Mínimo (min)", "Máximo": "Máximo (min)"
        }).rename_axis(grupo).reset_index()
        # Solo se redondea la tabla visible, igual que las etiquetas de la gráfica.
        for columna in ["Promedio (min)", "Mediana (min)"]:
            tabla[columna] = tabla[columna].map(lambda valor: float(f"{valor:.2f}"))
        st.markdown("**Resultados por categoría**")
        st.dataframe(tabla, hide_index=True, width="stretch", column_config={
            "Promedio (min)": st.column_config.NumberColumn(format="%.2f"),
            "Mediana (min)": st.column_config.NumberColumn(format="%.2f"),
        })
        st.caption("Tiempos de espera de la base de trabajo actualizada.")

with tab_modelo:
    # Usamos la misma función que genera los valores de las gráficas.
    from graficas import estimaciones_por_factor

    base_modelo = float(coeficientes["Intercepto"])
    st.metric(
        "Intercepto: espera estimada de referencia",
        f"{base_modelo:.2f} minutos"
    )
    st.caption("Condiciones de referencia · " + " · ".join(REFERENCIAS.values()))
    st.caption("El intercepto es la estimación para estas tres condiciones simultáneas "
               "y sirve como base para las demás estimaciones; no es el promedio general observado "
               f"({esperas['minutos'].mean():.2f} min).")
    st.subheader("Estimaciones de espera por condición de visita")
    st.caption("Compara los tiempos estimados modificando una condición y "
               "manteniendo las demás en sus categorías de referencia.")

    tab_dia, tab_hora, tab_canal = st.tabs([
        "Día de visita", "Hora de llegada", "Canal de compra"
    ])
    for pestaña, factor in [
        (tab_dia, "día"), (tab_hora, "hora"), (tab_canal, "canal")
    ]:
        with pestaña:
            estimaciones = estimaciones_por_factor(coeficientes, factor)
            columna_grafica, columna_formula = st.columns([1.3, 1], gap="large")

            with columna_grafica:
                figura = grafica_estimaciones(coeficientes, factor)
                st.pyplot(figura, width="stretch")
                plt.close(figura)
                st.caption("Tiempos estimados por el modelo, no promedios "
                           "directamente observados en la encuesta.")

            with columna_formula:
                with st.container(border=True):
                    st.subheader("Fundamento matemático")
                    st.markdown("**Regresión lineal múltiple**")
                    st.latex(r"\hat{y}=\hat{\beta}_0+\sum_{j=1}^{11}\hat{\beta}_j x_j")
                    st.write("ŷ: tiempo estimado en minutos. β̂₀: intercepto. "
                             "β̂ⱼ: coeficiente de cada indicador xⱼ (0 o 1).")
                    st.caption("Al variar una sola categoría y mantener las demás "
                               "en referencia, se suma únicamente su coeficiente.")
                    st.latex(r"\hat{y}=\hat{\beta}_0+\hat{\beta}_j")
                    st.divider()
                    opciones = list(estimaciones)
                    categoria = st.selectbox(
                        "Categoría para comprobar el cálculo",
                        opciones, index=opciones.index(REFERENCIAS[factor]),
                        key=f"calculo_modelo_{factor}"
                    )
                    es_referencia = categoria == REFERENCIAS[factor]
                    ajuste = (0.0 if es_referencia else
                              float(coeficientes[f"{factor}_{categoria}"]))
                    resultado = estimaciones[categoria]
                    if es_referencia:
                        st.latex(rf"\hat{{y}}\approx {base_modelo:.4f}+0"
                                 rf"\approx {resultado:.2f}\ \mathrm{{min}}")
                        st.caption("Categoría de referencia: no añade un coeficiente.")
                    else:
                        st.latex(rf"\hat{{y}}\approx {base_modelo:.4f}"
                                 rf"{ajuste:+.4f}\approx {resultado:.2f}\ \mathrm{{min}}")
                    if factor == "canal":
                        beta_linea = float(coeficientes["canal_En línea, con anticipación"])
                        diferencia = -beta_linea
                        st.markdown("**Diferencia estimada entre canales**")
                        st.latex(r"\Delta=\hat{y}_{\mathrm{taquilla}}-\hat{y}_{\mathrm{en\ línea}}"
                                 r"=-\hat{\beta}_{\mathrm{en\ línea}}")
                        st.latex(rf"\Delta\approx -({beta_linea:.4f})"
                                 rf"={diferencia:+.4f}\ \mathrm{{min}}")
                        st.metric("Taquilla frente a en línea", f"{diferencia:+.2f} min")
                        st.caption("Comparación bajo el mismo día y horario; "
                                   "no demuestra un efecto causal.")

    with st.expander("Cómo se obtuvieron los coeficientes del modelo"):
        st.subheader("¿Cómo minimizamos los errores de estimación?")
        st.write("Utilizamos mínimos cuadrados ordinarios para obtener los "
                 "coeficientes que mejor ajustan el modelo a los datos observados.")

        filas, columnas = matriz.shape
        x = matriz.to_numpy(dtype=float)
        y = esperas["minutos"].to_numpy(dtype=float)
        beta = coeficientes.reindex(matriz.columns).to_numpy(dtype=float)
        residuos = y - x @ beta
        sse = float((residuos ** 2).sum())
        base = float(coeficientes["Intercepto"])

        col_ecuaciones, col_curva = st.columns([1, 1], gap="large")

        with col_ecuaciones:
            st.markdown("**1. Función de error**")
            st.latex(r"S(\beta)=\sum_{i=1}^{n}(y_i-\hat y_i)^2"
                     r"=\|y-X\beta\|_2^2")
            st.caption("Medimos las diferencias al cuadrado entre los tiempos observados y estimados.")

            st.markdown("**2. Minimización mediante cálculo diferencial**")
            st.latex(r"\nabla S(\beta)=-2X^T(y-X\beta)=0")
            st.caption("Derivamos respecto a los coeficientes. Con rango completo, "
                       "el gradiente igual a cero identifica el mínimo global único.")

            st.markdown("**3. Obtención de los coeficientes**")
            st.latex(r"\hat\beta=(X^TX)^{-1}X^Ty")
            st.caption("La solución teórica se obtiene de las ecuaciones normales. "
                       "En Excel se aplican operaciones matriciales; en Python, "
                       "numpy.linalg.lstsq resuelve el ajuste sin calcular la inversa explícitamente.")

        with col_curva:
            # Corte real de la función de error: variamos solo el intercepto.
            desplazamientos = [i / 10 for i in range(-100, 101)]
            interceptos = [base + d for d in desplazamientos]
            errores = [float(((residuos - d) ** 2).sum())
                       for d in desplazamientos]
            fig, ax = plt.subplots(figsize=(6, 4))
            fig.patch.set_alpha(0)
            ax.set_facecolor("#E6F1F3")
            ax.plot(interceptos, errores, color="#007C83", linewidth=2.8)
            ax.scatter([base], [sse], color="#007C83", s=65, zorder=5)
            ax.hlines(sse, base - 3, base + 3, colors="#D59458",
                      linestyles="dashed", linewidth=2)
            ax.annotate(f"Mínimo: {base:.2f} min\nDerivada = 0",
                        xy=(base, sse), xytext=(base, sse + 9000),
                        ha="center", va="bottom", color="#113D4A",
                        arrowprops={"arrowstyle": "->", "color": "#007C83"})
            ax.set_xlabel("Intercepto (min)")
            ax.set_ylabel("Error cuadrático total (min²)")
            ax.grid(alpha=0.2)
            ax.spines[["top", "right"]].set_visible(False)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            st.caption("Curva calculada con los datos reales: se modifica únicamente "
                       "el intercepto y se mantienen fijos los otros coeficientes ajustados.")

        c1, c2, c3 = st.columns(3)
        c1.metric("Matriz de datos", f"{filas} × {columnas}")
        c2.metric("Coeficientes", columnas)
        c3.metric("Intercepto", f"{base:.2f} min")
        st.caption(f"Error cuadrático mínimo: {sse:,.2f} min². "
                   "X: matriz de condiciones; y: tiempos observados; β: coeficientes.")
        st.divider()
        st.markdown("**Modelo matemático — Estimación de los tiempos**")
        st.latex(r"\hat y=X\hat\beta")
        st.write("Espera estimada = tiempo base + ajuste por día + ajuste por horario + ajuste por canal.")
        st.caption("El tiempo base corresponde a lunes, antes de las 11:00 y compra en taquilla. "
                   "No es el promedio general ni una garantía de espera real.")

    tabla_modelo = coeficientes.drop("Intercepto").rename("β (min)").to_frame()
    factores = tabla_modelo.index.str.split("_", n=1)
    tabla_modelo["Categoría"] = factores.str[1]
    tabla_modelo["Referencia"] = factores.str[0].map(REFERENCIAS)

    with st.expander("Ver tabla de coeficientes"):
        st.dataframe(
            tabla_modelo[["Categoría", "Referencia", "β (min)"]],
            hide_index=True,
            width="stretch",
            height=35 * (len(tabla_modelo) + 1) + 8,
            column_config={
                "β (min)": st.column_config.NumberColumn(format="%.4f")
            }
        )
        st.caption("Los coeficientes negativos indican una diferencia frente a la referencia, "
                   "no un tiempo de espera negativo.")

    st.caption("El modelo complementa el análisis de la encuesta: permite explorar diferencias "
               "estimadas, pero tiene capacidad explicativa limitada y no garantiza tiempos de espera reales. "
               "Las predicciones negativas no se recortan en el análisis estadístico.")
    st.divider()
    mostrar_estadistica(esperas, matriz, coeficientes, puntualidad)

with tab_evidencia:
    mostrar_evidencias(datos, esperas, matriz, coeficientes, puntualidad)

with tab_recorrido:
    mostrar_recorrido()

# Quinta pestaña: diagnóstico social y contenido cualitativo del proyecto.
with tab_social:
    # Indicadores, filtros y gráficas calculados desde el Excel.
    mostrar_sostenibilidad()

    # Separamos el diagnóstico de los apartados cualitativos.
    st.divider()

    # ODS, árboles, responsabilidad social y gobernanza de datos.
    mostrar_desarrollo()
