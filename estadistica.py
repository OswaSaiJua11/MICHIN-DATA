"""Indicadores esenciales de puntualidad, espera y ajuste del modelo."""
import numpy as np
import pandas as pd
from scipy import stats


def calcular_estadistica(esperas, matriz, coeficientes, puntualidad):
    """Calcula los indicadores a partir de los datos y del ajuste existente."""
    y = esperas["minutos"].to_numpy(dtype=float)
    X = matriz.to_numpy(dtype=float)
    beta = coeficientes.to_numpy(dtype=float)
    n, k = X.shape

    # Estadística descriptiva de los tiempos de espera.
    media = np.mean(y)
    varianza = np.var(y, ddof=1)
    descriptiva = {
        "n": n, "media": media, "mediana": np.median(y),
        "varianza": varianza, "desviacion": np.sqrt(varianza),
        "minimo": np.min(y), "maximo": np.max(y),
    }

    # Evaluación del ajuste existente, sin recortar predicciones negativas.
    y_estimado = X @ beta
    residuos = y - y_estimado
    sse = np.sum(residuos ** 2)
    sst = np.sum((y - media) ** 2)
    mse = sse / (n - k)
    r2 = 1 - sse / sst if sst > 0 else np.nan
    ajuste = {
        "n": n, "k": k, "gl": n - k, "sse": sse, "sst": sst,
        "mse": mse, "error_residual": np.sqrt(mse), "r2": r2,
        "negativas": int(np.count_nonzero(y_estimado < 0)),
    }

    # Prueba binomial unilateral sobre las respuestas aplicables de puntualidad.
    total = int(puntualidad["Conteo"].sum())
    exitos = int(puntualidad.loc[
        puntualidad["Respuesta"] == "Sí, a tiempo", "Conteo"
    ].sum())
    p0, alfa = 0.90, 0.05
    if total > 0:
        p = exitos / total
        p_bin = stats.binomtest(exitos, total, p0, alternative="greater").pvalue
    else:
        p = p_bin = np.nan
    binomial = {
        "n": total, "exitos": exitos, "fracasos": total - exitos,
        "p": p, "q": 1 - p, "p0": p0, "alfa": alfa, "p_valor": p_bin,
    }
    return descriptiva, ajuste, binomial


def mostrar_estadistica(esperas, matriz, coeficientes, puntualidad):
    """Presenta los indicadores esenciales y cinco fundamentos matemáticos."""
    import streamlit as st

    d, a, b = calcular_estadistica(esperas, matriz, coeficientes, puntualidad)
    st.subheader("Indicadores y calidad del modelo")
    tab_desc, tab_bin, tab_ajuste = st.tabs([
        "Estadística descriptiva", "Prueba binomial", "Evaluación del ajuste"
    ])

    with tab_desc:
        st.caption("Estos indicadores describen los tiempos registrados en la encuesta, "
                   "no los tiempos estimados por el modelo. Se refieren a la espera para entrar al acuario, "
                   "no al tiempo de compra del boleto. La selección de tiempos válidos es independiente de la puntualidad.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Promedio general de espera observado", f"{d['media']:.2f} min")
        c2.metric("Mediana", f"{d['mediana']:g} min")
        c3.metric("Desviación estándar", f"{d['desviacion']:.2f} min")

        izquierda, derecha = st.columns([1.3, 1], gap="large")
        with izquierda:
            st.dataframe(pd.DataFrame({
                "Indicador": ["Observaciones", "Varianza muestral", "Mínimo", "Máximo"],
                "Resultado": [str(d["n"]), f"{d['varianza']:.2f} min²",
                              f"{d['minimo']:g} min", f"{d['maximo']:g} min"],
            }), hide_index=True, width="stretch")
        with derecha:
            with st.container(border=True):
                st.subheader("Fundamento matemático")
                st.markdown("**Varianza muestral**")
                st.latex(rf"s^2=\frac{{\sum_{{i=1}}^n(x_i-\bar{{x}})^2}}{{n-1}}\approx {d['varianza']:.2f}\ \mathrm{{min}}^2")
                st.caption("xᵢ: tiempo observado; x̄: media; n: observaciones.")
                st.markdown("**Desviación estándar**")
                st.latex(rf"s=\sqrt{{s^2}}\approx {d['desviacion']:.2f}\ \mathrm{{min}}")
                st.caption("s²: varianza muestral. Expresa la dispersión en minutos.")
        with st.container(border=True):
            st.markdown("**Interpretación**")
            st.write(f"El promedio observado es de {d['media']:.2f} minutos, la mediana de "
                     f"{d['mediana']:g} y la desviación estándar de {d['desviacion']:.2f}. "
                     f"Se registran esperas de {d['minimo']:g} a {d['maximo']:g} minutos. "
                     "El promedio por sí solo no describe todas las experiencias de espera.")

    with tab_bin:
        c1, c2, c3 = st.columns(3)
        c1.metric("Puntualidad observada", f"{100*b['p']:.2f} %" if b['n'] else "—")
        c2.metric("Puntualidad de referencia", f"{100*b['p0']:.0f} %")
        c3.metric("Valor p", f"{b['p_valor']:.4f}" if b['n'] else "—")

        st.caption("Se utilizan las mismas respuestas del apartado Puntualidad: "
                   "las entradas con retraso y las que no pudieron realizarse a la hora reservada "
                   "se agrupan como entradas no puntuales para el contraste binomial.")

        izquierda, derecha = st.columns([1.3, 1], gap="large")
        with izquierda:
            st.dataframe(pd.DataFrame({
                "Indicador": ["Entradas a tiempo", "Entradas no puntuales", "Respuestas aplicables",
                              "Puntualidad de referencia", "Nivel de significancia"],
                "Resultado": [str(b["exitos"]), str(b["fracasos"]), str(b["n"]),
                              f"{100*b['p0']:.0f} %", f"{100*b['alfa']:.0f} %"],
            }), hide_index=True, width="stretch", height=35 * 6 + 8)
            st.caption("Se excluyen las respuestas «No aplica».")
        with derecha:
            with st.container(border=True):
                st.subheader("Fundamento matemático")
                st.markdown("**Distribución binomial**")
                st.latex(r"P(K=j)=\binom{n}{j}p_0^j(1-p_0)^{n-j}")
                st.caption("K: número de entradas puntuales; j: éxitos posibles; n: respuestas aplicables; p₀: proporción de referencia.")
                if b["n"]:
                    st.write(f"El valor p se obtiene sumando las probabilidades de {b['exitos']} "
                             f"a {b['n']} entradas puntuales, con p₀ = {b['p0']:.2f}.")
                    st.markdown(f"**Valor p: {b['p_valor']:.4f}**")
        with st.container(border=True):
            st.markdown("**Interpretación**")
            if not b["n"]:
                st.info("No hay respuestas aplicables.")
            elif b["p_valor"] < b["alfa"]:
                st.write("Bajo los supuestos del contraste, hay evidencia estadística de que la puntualidad supera el 90 %.")
            else:
                st.write("No hay evidencia estadística suficiente para afirmar que la puntualidad supera el 90 % de referencia.")
        st.caption("El 90 % es una referencia del contraste, no una meta oficial del acuario. "
                   "La prueba supone respuestas independientes; la encuesta no es probabilística, "
                   "por lo que el resultado debe interpretarse con cautela.")

    with tab_ajuste:
        c1, c2, c3 = st.columns(3)
        c1.metric("Varianza residual", f"{a['mse']:.2f} min²")
        c2.metric("Error estándar residual", f"{a['error_residual']:.2f} min")
        c3.metric("Coeficiente de determinación R²", f"{a['r2']:.4f}" if np.isfinite(a['r2']) else "—")

        izquierda, derecha = st.columns([1.3, 1], gap="large")
        with izquierda:
            st.dataframe(pd.DataFrame({
                "Indicador": ["Observaciones", "Coeficientes", "Grados de libertad residuales",
                              "Suma de cuadrados del error", "Predicciones negativas en la muestra"],
                "Resultado": [str(a["n"]), str(a["k"]), str(a["gl"]),
                              f"{a['sse']:.2f} min²", str(a["negativas"])],
            }), hide_index=True, width="stretch")
        with derecha:
            with st.container(border=True):
                st.subheader("Fundamento matemático")
                st.markdown("**Varianza residual**")
                st.latex(rf"s_e^2=\frac{{SSE}}{{n-k}}\approx {a['mse']:.2f}\ \mathrm{{min}}^2")
                st.caption("SSE: suma de cuadrados del error; n: observaciones; k: coeficientes, incluido el intercepto.")
                st.markdown("**Coeficiente de determinación**")
                st.latex(r"R^2=1-\frac{SSE}{SST}")
                st.caption("SST: suma de cuadrados total. R² indica la proporción de variación explicada en la muestra.")

        with st.container(border=True):
            st.markdown("**Alcance y limitaciones del modelo**")
            if np.isfinite(a["r2"]):
                st.write(f"El día, la hora y el canal de compra explican el {100*a['r2']:.2f} % "
                         "de la variabilidad observada en los tiempos de espera de la muestra. "
                         "Este porcentaje no representa la proporción de predicciones correctas.")
            else:
                st.write("No se puede calcular R² porque no hay variación en los tiempos observados.")
            st.write("El modelo permite explorar diferencias estimadas, pero no garantiza tiempos de espera reales. "
                     "Los resultados observados de la encuesta son la referencia principal para analizar la espera. "
                     "El ajuste se evalúa con los mismos datos utilizados para estimar los coeficientes; "
                     "no es una validación de predicciones futuras.")
        st.caption("El análisis utiliza los tiempos de la base de trabajo. Las predicciones negativas no se recortan en la evaluación del ajuste.")


if __name__ == "__main__":
    from datos import cargar_datos, preparar_esperas, resumir_puntualidad
    from modelo import ajustar_modelo

    datos = cargar_datos()
    esperas = preparar_esperas(datos)
    matriz, coeficientes = ajustar_modelo(esperas)
    d, a, b = calcular_estadistica(esperas, matriz, coeficientes, resumir_puntualidad(datos))
    print("ESTADÍSTICA DESCRIPTIVA")
    print(pd.Series(d).round(4).to_string())
    print("\nEVALUACIÓN DEL MODELO")
    print(pd.Series(a).round(4).to_string())
    print("\nPRUEBA BINOMIAL")
    print(pd.Series(b).round(4).to_string())
