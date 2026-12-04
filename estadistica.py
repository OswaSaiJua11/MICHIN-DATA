"""Estadística descriptiva, binomial y evaluación del modelo de espera."""
import numpy as np
import pandas as pd
from scipy import stats


def calcular_estadistica(esperas, matriz, coeficientes, puntualidad):
    """Calcula los indicadores usando los datos y el ajuste ya existentes."""
    y = esperas["minutos"].to_numpy(dtype=float)
    X = matriz.to_numpy(dtype=float)
    beta = coeficientes.to_numpy(dtype=float)
    n, k = X.shape

    # 1. Estadística descriptiva de los minutos (varianza muestral).
    media = np.mean(y)
    varianza = np.var(y, ddof=1)
    desviacion = np.sqrt(varianza)
    error_media = desviacion / np.sqrt(n)
    descriptiva = {
        "n": n, "suma": np.sum(y), "media": media,
        "mediana": np.median(y), "varianza": varianza,
        "desviacion": desviacion, "error_media": error_media,
        "minimo": np.min(y), "maximo": np.max(y),
    }

    # 2. Residuos y calidad del ajuste. No se recortan predicciones.
    y_estimado = X @ beta
    residuos = y - y_estimado
    sse = np.sum(residuos ** 2)
    sst = np.sum((y - media) ** 2)
    mse = sse / (n - k)
    r2 = 1 - sse / sst if sst > 0 else np.nan
    r2_ajustado = 1 - (1 - r2) * (n - 1) / (n - k)
    ajuste = {
        "n": n, "k": k, "gl": n - k,
        "sse": sse, "sst": sst, "mse": mse,
        "error_residual": np.sqrt(mse),
        "rmse": np.sqrt(sse / n), "r2": r2,
        "r2_ajustado": r2_ajustado,
        "negativas": int(np.count_nonzero(y_estimado < 0)),
    }

    # 3. Errores estándar robustos HC3 de los coeficientes.
    # Mismo cálculo que usamos al validar el modelo sin logaritmo.
    inversa = np.linalg.inv(X.T @ X)
    h = np.sum((X @ inversa) * X, axis=1)
    u = residuos / (1 - h)
    cov = inversa @ (X.T @ (X * u[:, None] ** 2)) @ inversa
    error_beta = np.sqrt(np.diag(cov))
    p_valores = 2 * stats.norm.sf(np.abs(beta / error_beta))

    tabla_beta = pd.DataFrame({
        "Variable": coeficientes.index,
        "β (min)": beta,
        "Error estándar HC3 (min)": error_beta,
        "p-valor HC3": p_valores,
        "Significativo al 5 %": np.where(p_valores < 0.05, "Sí", "No"),
    })

    # 4. Prueba binomial: pregunta de puntualidad, no los minutos.
    # El total se toma de las respuestas aplicables, sin excluir por espera.
    total = int(puntualidad["Conteo"].sum())
    exitos = int(puntualidad.loc[
        puntualidad["Respuesta"] == "Sí, a tiempo", "Conteo"
    ].sum())
    p0 = 0.90
    if total > 0:
        p = exitos / total
        p_bin = stats.binomtest(exitos, total, p0, alternative="greater").pvalue
        error_p = np.sqrt(p * (1 - p) / total)
    else:
        p = p_bin = error_p = np.nan
    binomial = {
        "n": total, "exitos": exitos, "fracasos": total - exitos,
        "p": p, "q": 1 - p, "p0": p0, "p_valor": p_bin,
        "error_p": error_p, "esperanza_h0": total * p0,
        "varianza_h0": total * p0 * (1 - p0),
        "desviacion_h0": np.sqrt(total * p0 * (1 - p0)),
    }
    return descriptiva, ajuste, tabla_beta, binomial


def mostrar_estadistica(esperas, matriz, coeficientes, puntualidad):
    """Muestra resultados, sin procedimientos ni fórmulas matemáticas."""
    import streamlit as st

    d, a, tabla_beta, b = calcular_estadistica(
        esperas, matriz, coeficientes, puntualidad
    )

    st.subheader("Indicadores y calidad del modelo")
    tab_desc, tab_bin, tab_ajuste = st.tabs([
        "Estadística descriptiva", "Prueba binomial", "Evaluación del ajuste"
    ])

    with tab_desc:
        c1, c2, c3 = st.columns(3)
        c1.metric("Media de espera", f"{d['media']:.2f} min")
        c2.metric("Desviación estándar", f"{d['desviacion']:.4f} min")
        c3.metric("Varianza muestral", f"{d['varianza']:.4f} min²")

        st.dataframe(pd.DataFrame({
            "Indicador": ["Observaciones", "Suma de tiempos", "Mediana",
                          "Mínimo", "Máximo", "Error estándar de la media"],
            "Resultado": [str(d["n"]), f"{d['suma']:.0f} min",
                          f"{d['mediana']:.2f} min", f"{d['minimo']:.0f} min",
                          f"{d['maximo']:.0f} min", f"{d['error_media']:.4f} min"],
        }), hide_index=True)
        st.caption("Dispersión de los tiempos de espera registrados en la base de trabajo.")

    with tab_bin:
        c1, c2, c3 = st.columns(3)
        c1.metric("Probabilidad de éxito observada", f"{100 * b['p']:.2f} %")
        c2.metric("Probabilidad de no éxito observada", f"{100 * b['q']:.2f} %")
        c3.metric("p-valor de la prueba binomial", f"{b['p_valor']:.4f}")

        st.dataframe(pd.DataFrame({
            "Resultado": ["Entrada a tiempo", "No entró a tiempo", "Total"],
            "Frecuencia": [b["exitos"], b["fracasos"], b["n"]],
            "Porcentaje": [f"{100*b['p']:.2f} %",
                           f"{100*b['q']:.2f} %",
                           "100.00 %" if b["n"] else "—"],
        }), hide_index=True)
        st.caption("Se consideran respuestas aplicables; se excluye No aplica.")

        st.dataframe(pd.DataFrame({
            "Indicador": ["Puntualidad de referencia", "Nivel de significancia",
                          "Éxitos esperados bajo la hipótesis nula",
                          "Varianza binomial de éxitos bajo la hipótesis nula",
                          "Desviación estándar binomial bajo la hipótesis nula",
                          "Error estándar de la proporción observada"],
            "Resultado": [f"{100*b['p0']:.0f} %", "5 %",
                          f"{b['esperanza_h0']:.2f}",
                          f"{b['varianza_h0']:.4f}",
                          f"{b['desviacion_h0']:.4f}",
                          f"{b['error_p']:.4f}"],
        }), hide_index=True)

        if b["n"] == 0:
            st.info("No hay respuestas aplicables.")
        elif b["p_valor"] < 0.05:
            st.info("Hay evidencia estadística de que la puntualidad supera el 90 %.")
        else:
            st.info("No hay evidencia estadística suficiente de que la puntualidad supere el 90 %.")
        st.caption("Prueba unilateral de proporción superior al 90 %; supone ensayos independientes.")

    with tab_ajuste:
        c1, c2, c3 = st.columns(3)
        c1.metric("Varianza residual (MSE)", f"{a['mse']:.4f} min²")
        c2.metric("Error estándar residual", f"{a['error_residual']:.4f} min")
        c3.metric("RMSE", f"{a['rmse']:.4f} min")

        c4, c5 = st.columns(2)
        c4.metric("R²", f"{a['r2']:.4f}")
        c5.metric("R² ajustado", f"{a['r2_ajustado']:.4f}")
        st.dataframe(pd.DataFrame({
            "Indicador": ["Observaciones", "Coeficientes",
                          "Grados de libertad residuales",
                          "Suma de cuadrados del error",
                          "Predicciones negativas en la muestra"],
            "Resultado": [str(a["n"]), str(a["k"]), str(a["gl"]),
                          f"{a['sse']:.4f} min²", str(a["negativas"])],
        }), hide_index=True)
        st.caption(f"Variación explicada en la muestra: {100*a['r2']:.2f} %. "
                   "El modelo tiene capacidad explicativa limitada para los datos actuales.")

        st.markdown("**Coeficientes y resultados inferenciales**")
        tabla = tabla_beta.copy()
        tabla["Variable"] = tabla["Variable"].str.replace("_", ": ", n=1)
        st.dataframe(tabla, hide_index=True, column_config={
            "β (min)": st.column_config.NumberColumn(format="%.4f"),
            "Error estándar HC3 (min)": st.column_config.NumberColumn(format="%.4f"),
            "p-valor HC3": st.column_config.NumberColumn(format="%.4f"),
        })
        st.caption("Significancia nominal del 5 % (HC3), sin ajuste por comparaciones múltiples. "
                   "Los resultados son asociaciones, no efectos causales.")
        st.caption("El análisis utiliza los tiempos modificados de la base de trabajo. "
                   "Las estimaciones no garantizan un tiempo de espera real.")


if __name__ == "__main__":
    from datos import cargar_datos, preparar_esperas, resumir_puntualidad
    from modelo import ajustar_modelo

    datos = cargar_datos()
    esperas = preparar_esperas(datos)
    matriz, coeficientes = ajustar_modelo(esperas)
    d, a, tabla_beta, b = calcular_estadistica(
        esperas, matriz, coeficientes, resumir_puntualidad(datos)
    )

    print("ESTADÍSTICA DESCRIPTIVA")
    print(pd.Series(d).round(4).to_string())
    print("\nEVALUACIÓN DEL MODELO")
    print(pd.Series(a).round(4).to_string())
    print("\nCOEFICIENTES Y ERRORES ESTÁNDAR HC3")
    print(tabla_beta.round(4).to_string(index=False))
    print("\nPRUEBA BINOMIAL")
    print(pd.Series(b).round(4).to_string())
