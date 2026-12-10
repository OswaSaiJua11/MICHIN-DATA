"""Evidencia pública de la investigación: datos agregados y cálculos de Excel."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ARCHIVO_EVIDENCIA = Path(__file__).with_name("evidencia_excel.json")


def descargar_csv(tabla, nombre, etiqueta, indice=False):
    st.download_button(
        etiqueta,
        data=tabla.to_csv(index=indice).encode("utf-8-sig"),
        file_name=nombre,
        mime="text/csv",
        key=f"evidencia_{nombre}",
    )


def resumir_base(datos, esperas):
    """Frecuencias por separado: no publica filas individuales ni comentarios."""
    resultados = []
    for factor in ("día", "hora", "canal"):
        resumen = esperas.groupby(factor, dropna=False)["minutos"].agg(
            Respuestas="size", Promedio="mean", Mediana="median",
        ).reset_index().rename(columns={factor: "Categoría"})
        resumen.insert(0, "Factor", factor)
        resultados.append(resumen)
    return pd.concat(resultados, ignore_index=True)


def cargar_evidencia(matriz, esperas, coeficientes):
    """Comprueba que la evidencia guardada corresponde al modelo actual."""
    evidencia = json.loads(ARCHIVO_EVIDENCIA.read_text(encoding="utf-8"))
    x = matriz.to_numpy(dtype=float)
    y = esperas["minutos"].to_numpy(dtype=float)
    beta = coeficientes.reindex(matriz.columns).to_numpy(dtype=float)
    xtx = x.T @ x
    if (evidencia["columnas"] != list(matriz.columns)
            or evidencia["n"] != len(x)
            or evidencia["rango"] != np.linalg.matrix_rank(x)):
        raise ValueError("La evidencia no corresponde a la matriz actual.")
    comprobaciones = {
        "xtx": xtx,
        "inversa": np.linalg.inv(xtx),
        "xty": (x.T @ y).reshape(-1, 1),
        "beta": beta.reshape(-1, 1),
    }
    for nombre, esperado in comprobaciones.items():
        guardado = np.asarray(evidencia["bloques"][nombre]["valores"])
        if guardado.shape != esperado.shape or not np.allclose(
                guardado, esperado, rtol=1e-9, atol=1e-9):
            raise ValueError(f"El bloque {nombre} no coincide con el modelo actual.")
    return evidencia


def mostrar_evidencias(datos, esperas, matriz, coeficientes, puntualidad):
    st.header("Evidencia y metodología")
    st.write("Datos y operaciones que respaldan los resultados del proyecto.")
    a, b, c = st.columns(3)
    a.metric("Encuestas recopiladas", len(datos))
    b.metric("Tiempos válidos", len(esperas))
    c.metric("Coeficientes", matriz.shape[1])
    st.caption("Versión pública: se muestran resúmenes y operaciones matriciales agregadas. "
               "No se publican aquí respuestas individuales, marcas temporales ni comentarios.")

    st.subheader("1. Base de datos de la investigación")
    st.caption("Fuente: BASE DE DATOS LIMPIA FINAL.xlsx · DATOS ORDENADOS. "
               "La base original se conserva como evidencia de trabajo del equipo.")
    with st.expander("Consultar resumen de la base de datos", expanded=True):
        st.markdown("**Puntualidad**")
        st.dataframe(puntualidad, hide_index=True, width="stretch")
        descargar_csv(puntualidad, "puntualidad.csv", "Descargar resumen de puntualidad")
        st.markdown("**Tiempos observados por día, horario y canal**")
        resumen = resumir_base(datos, esperas)
        st.dataframe(resumen.round(2), hide_index=True, width="stretch")
        descargar_csv(resumen, "esperas_por_factor.csv", "Descargar resumen de tiempos")
        st.caption("Cada factor resume por separado los mismos tiempos válidos; "
                   "no deben sumarse los totales de los tres factores.")

    st.subheader("2. Construcción de la matriz X")
    n, k = matriz.shape
    st.latex(r"X\in\mathbb{R}^{%d\times%d},\quad y\in\mathbb{R}^{%d\times1}" % (n, k, n))
    st.write("Cada fila representa una observación. Los indicadores toman valores 0 o 1; "
             "la primera columna contiene unos y representa el intercepto.")
    with st.expander("Ver estructura y ejemplo de codificación"):
        st.write("Columnas reales de la matriz:")
        st.dataframe(pd.DataFrame({"Columna": range(1, k+1), "Variable": matriz.columns}),
                     hide_index=True, width="stretch")
        ejemplo = pd.DataFrame(np.zeros((2, k), dtype=int), columns=matriz.columns,
                               index=["Referencia", "Ejemplo: sábado, 11:00 a 12:59, en línea"])
        ejemplo["Intercepto"] = 1
        for nombre in ("día_Sábado", "hora_11:00 a 12:59", "canal_En línea, con anticipación"):
            if nombre in ejemplo.columns:
                ejemplo.loc[ejemplo.index[1], nombre] = 1
        st.dataframe(ejemplo, width="stretch")
        st.caption("Ejemplos de codificación construidos para explicar la matriz; "
                   "no son registros individuales de encuestados.")
        st.markdown("**Transposición: Xᵀ**")
        st.code("=TRANSPONER(A2:L301)", language=None)
        st.caption("Rango P2:LC13 del Excel original; dimensión 12 × 300.")

    st.subheader("3. Cálculos realizados en Excel")
    try:
        evidencia = cargar_evidencia(matriz, esperas, coeficientes)
    except (OSError, ValueError, KeyError, TypeError, np.linalg.LinAlgError):
        st.warning("No se pudo verificar la evidencia de Excel. Revisa el archivo evidencia_excel.json. "
                   "Los cálculos originales del dashboard no se modificaron.")
        return
    st.caption("Fuente: " + evidencia["origen"] + ". Valores extraídos del archivo original, "
               "contrastados con los cálculos actuales del dashboard.")
    st.markdown("**Del cálculo diferencial a la solución matricial**")
    st.latex(r"\nabla S(\beta)=0\quad\Rightarrow\quad X^TX\beta=X^Ty")
    st.latex(r"\hat\beta=(X^TX)^{-1}X^Ty")
    st.caption("Las derivadas fundamentan la minimización; en Excel se resuelven las operaciones matriciales.")
    nombres = list(matriz.columns)
    opciones = [
        ("xtx", "Producto XᵀX", "12 × 12", "=MMULT(P2:LC13;A2:L301)", nombres),
        ("inversa", "Matriz inversa (XᵀX)⁻¹", "12 × 12", "=MINVERSA(P18:AA29)", nombres),
        ("xty", "Producto Xᵀy", "12 × 1", "=MMULT(P2:LC13;M2:M301)", ["Xᵀy"]),
        ("beta", "Coeficientes finales β̂", "12 × 1", "=MMULT(P32:AA43;P46:P57)", ["β (min)"]),
    ]
    for clave, titulo, dimension, formula, columnas in opciones:
        bloque = evidencia["bloques"][clave]
        with st.expander(f"{titulo} · {dimension}", expanded=clave == "beta"):
            st.caption(f"Celdas originales: {bloque['rango']}")
            st.code(formula, language=None)
            tabla = pd.DataFrame(bloque["valores"], index=nombres, columns=columnas)
            tabla.index.name = "Variable"
            st.dataframe(tabla.round(6), width="stretch")
            descargar_csv(tabla, f"excel_{clave}.csv", "Descargar valores de esta operación", indice=True)
    beta_excel = np.asarray(evidencia["bloques"]["beta"]["valores"]).ravel()
    beta_python = coeficientes.reindex(matriz.columns).to_numpy(dtype=float)
    st.subheader("4. Comprobación de resultados")
    comparacion = pd.DataFrame({"Coeficiente": nombres, "Excel": beta_excel,
                                "Python": beta_python, "Diferencia absoluta": np.abs(beta_excel-beta_python)})
    st.success("Los resultados de Excel y Python coinciden dentro de la tolerancia numérica de 10⁻⁹.")
    st.dataframe(comparacion, hide_index=True, width="stretch", column_config={
        "Excel": st.column_config.NumberColumn(format="%.6f"),
        "Python": st.column_config.NumberColumn(format="%.6f"),
        "Diferencia absoluta": st.column_config.NumberColumn(format="%.2e"),
    })
    descargar_csv(comparacion, "comparacion_excel_python.csv", "Descargar comprobación")
    st.caption("Esta coincidencia verifica las operaciones, no la precisión predictiva del modelo. "
               "Los archivos originales con registros individuales deben mantenerse bajo acceso controlado.")
