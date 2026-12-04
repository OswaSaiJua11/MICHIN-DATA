import matplotlib.pyplot as plt
import streamlit as st

from datos import cargar_datos, preparar_esperas, resumir_puntualidad
from graficas import (
    grafica_puntualidad, grafica_espera,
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

st.set_page_config(page_title="Acuario Michin", layout="wide")
st.title("Acuario Michin")
st.write("Puntualidad y tiempos de espera en la entrada")

datos = cargar_datos()
puntualidad = resumir_puntualidad(datos)
esperas = preparar_esperas(datos)
matriz, coeficientes = ajustar_modelo(esperas)

# Conservamos las cuatro pestañas originales y añadimos una quinta.
tab_puntualidad, tab_esperas, tab_modelo, tab_recorrido, tab_social = st.tabs(
    ["Puntualidad", "Tiempos de espera", "Modelo", "Recorrido recomendado",
     "Bienestar e inclusión"]
)

with tab_puntualidad:
    a_tiempo = puntualidad.iloc[0]
    total_aplicable = puntualidad["Conteo"].sum()

    st.metric("Entraron a tiempo", f"{a_tiempo['Porcentaje']:.2f} %")
    st.caption(f"{a_tiempo['Conteo']} de {total_aplicable} respuestas aplicables.")

    columna_grafica, columna_tabla = st.columns([1, 1], gap="large")

    with columna_grafica:
        figura = grafica_puntualidad(puntualidad)
        st.pyplot(figura, width=480)
        plt.close(figura)

    with columna_tabla:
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
        st.caption("Se excluyeron las respuestas «No aplica».")

with tab_esperas:
    c1, c2, c3 = st.columns(3)
    c1.metric("Promedio general de espera observada", f"{esperas['minutos'].mean():.2f} min")
    c2.metric("Mediana de espera", f"{esperas['minutos'].median():g} min")
    c3.metric("Tiempos válidos", len(esperas))

    grupos = {"Día de visita": "día", "Hora de llegada": "hora",
              "Canal de compra": "canal"}
    grupo = st.selectbox("Comparar por", list(grupos), key="factor_esperas")
    factor = grupos[grupo]
    resumen = resumir_esperas(esperas, factor)

    vista = st.radio("Tipo de gráfica", ["Promedio de espera", "Distribución (caja)"],
                    horizontal=True, key="vista_esperas")

    if vista == "Promedio de espera":
        figura = grafica_promedio_espera(esperas, factor)
        st.pyplot(figura, width=850)
        plt.close(figura)
        if factor != "canal":
            st.caption(
                "Turquesa: menor promedio entre grupos con al menos 10 respuestas. "
                "Naranja: mayor promedio entre esos grupos. "
                "Azul grisáceo: demás grupos."
            )
        pocas = resumen[resumen["Respuestas"] < MIN_RESPUESTAS]
        if not pocas.empty:
            detalle_pocas = ", ".join(
                f"{categoria} ({n} respuestas)"
                for categoria, n in zip(pocas.index, pocas["Respuestas"])
            )
            st.caption("Barras rayadas: pocos datos, interpretar con cautela. "
                       + detalle_pocas + ".")
        if factor == "canal":
            canal_linea = resumen.loc["En línea, con anticipación", "Promedio"]
            canal_taquilla = resumen.loc["En taquilla, el mismo día", "Promedio"]
            diferencia = canal_taquilla - canal_linea
            st.metric("Diferencia observada: taquilla menos en línea",
                      f"{diferencia:+.2f} min")
            st.caption("La diferencia de promedios no demuestra que un canal sea mejor.")
        st.caption("Promedios descriptivos de la encuesta, no predicciones del modelo.")
    else:
        figura = grafica_espera(esperas, factor, orden=list(resumen.index))
        st.pyplot(figura, width=850)
        plt.close(figura)
        st.caption("La caja representa el 50 % central de los datos y la línea interior es la mediana.")

    tabla = resumen.rename(columns={
        "Promedio": "Promedio (min)", "Mediana": "Mediana (min)",
        "Mínimo": "Mínimo (min)", "Máximo": "Máximo (min)"
    }).rename_axis(grupo).reset_index()
    st.dataframe(tabla, hide_index=True, column_config={
        "Promedio (min)": st.column_config.NumberColumn(format="%.2f"),
        "Mediana (min)": st.column_config.NumberColumn(format="%.2f"),
    })
    st.caption("Tiempos de espera de la base de trabajo actualizada.")

with tab_modelo:
    st.metric(
        "Tiempo estimado bajo las condiciones de referencia",
        f"{coeficientes['Intercepto']:.2f} minutos"
    )
    st.caption("Referencias del modelo · " + " · ".join(REFERENCIAS.values()))
    st.subheader("Estimaciones de espera por condición de visita")
    st.caption("Compara los tiempos de espera estimados según el día, horario y canal de compra, manteniendo fijas las demás condiciones.")

    tab_dia, tab_hora, tab_canal = st.tabs([
        "Día de visita", "Hora de llegada", "Canal de compra"
    ])
    for pestaña, factor in [
        (tab_dia, "día"), (tab_hora, "hora"), (tab_canal, "canal")
    ]:
        with pestaña:
            figura = grafica_estimaciones(coeficientes, factor)
            st.pyplot(figura, width=850)
            plt.close(figura)
            if factor == "canal":
                diferencia = coeficientes["canal_En línea, con anticipación"]
                st.metric("Diferencia estimada: en línea frente a taquilla",
                          f"{diferencia:+.2f} min")
            st.caption(
                "Son tiempos estimados por el modelo lineal para las condiciones indicadas, "
                "no promedios directamente observados."
            )

    tabla_modelo = coeficientes.drop("Intercepto").rename("β (min)").to_frame()
    factores = tabla_modelo.index.str.split("_", n=1)
    tabla_modelo["Categoría"] = factores.str[1]
    tabla_modelo["Referencia"] = factores.str[0].map(REFERENCIAS)

    with st.expander("Ver tabla de coeficientes"):
        st.dataframe(
            tabla_modelo[["Categoría", "Referencia", "β (min)"]],
            hide_index=True,
            column_config={
                "β (min)": st.column_config.NumberColumn(format="%.4f")
            }
        )
        st.caption("Los coeficientes negativos indican una diferencia frente a la referencia, "
                   "no un tiempo de espera negativo.")

    st.caption("El modelo tiene capacidad explicativa limitada y no garantiza tiempos de espera reales. "
               "Las predicciones negativas no se recortan en el análisis estadístico.")
    st.divider()
    mostrar_estadistica(esperas, matriz, coeficientes, puntualidad)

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
