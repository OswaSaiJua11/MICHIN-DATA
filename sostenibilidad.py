"""Interfaz del diagnóstico social del Acuario Michin en Streamlit."""

import streamlit as st
import matplotlib.pyplot as plt

from datos_sociales import (
    cargar_datos_sociales, calcular_indicadores, tabla_escala,
    tabla_accesibilidad, tabla_necesidades,
)
from graficas_sociales import (
    grafica_ocupacion, grafica_accesibilidad,
    grafica_necesidades, grafica_facilidad,
)


def mostrar_indicador(titulo, resultado):
    """Muestra un porcentaje y su denominador real."""
    if resultado['total'] == 0:
        st.metric(titulo, 'Sin datos')
    else:
        st.metric(titulo, f"{resultado['porcentaje']:.2f} %")
    st.caption(f"{resultado['conteo']} de {resultado['total']} respuestas aplicables.")


def mostrar_grafica(figura, tabla):
    """Presenta una figura y permite consultar su tabla de frecuencias."""
    st.pyplot(figura)
    # Cerramos la figura para liberar memoria al cambiar los filtros.
    plt.close(figura)
    with st.expander('Ver tabla de frecuencias'):
        st.dataframe(tabla, hide_index=True)


def mostrar_sostenibilidad():
    """Construye la sección social sin modificar los otros módulos."""
    st.markdown('## Experiencia, accesibilidad y bienestar de los visitantes')
    st.write('Diagnóstico de las necesidades y experiencias de los visitantes.')
    # Usamos la misma base de datos que el dashboard original.
    try:
        datos = cargar_datos_sociales()
    except (OSError, ValueError, ImportError) as error:
        st.error(f'No se pudieron cargar los datos sociales: {error}')
        return

    # Los filtros utilizan las categorías existentes en el Excel.
    columna_dia, columna_hora = st.columns(2)
    with columna_dia:
        dia = st.selectbox('Día de visita', ['Todos'] + list(datos['día'].dropna().unique()), key='social_dia')
    with columna_hora:
        hora = st.selectbox('Hora de llegada', ['Todas'] + list(datos['hora'].dropna().unique()), key='social_hora')

    # Filtramos una copia, sin alterar la base original.
    seleccion = datos.copy()
    if dia != 'Todos':
        seleccion = seleccion[seleccion['día'] == dia]
    if hora != 'Todas':
        seleccion = seleccion[seleccion['hora'] == hora]
    st.caption(f'Encuestas seleccionadas: {len(seleccion)} de {len(datos)}.')
    if seleccion.empty:
        st.info('No hay encuestas para esta combinación de filtros.')
        return

    # Cada indicador conserva su propio denominador de respuestas válidas.
    indicadores = calcular_indicadores(seleccion)
    titulos = {
        'ocupacion_alta': 'Percepción elevada de ocupación',
        'grupos_especificos': 'Grupos con necesidades específicas',
        'alguna_necesidad': 'Necesidades durante la espera',
        'asientos': 'Necesidad de lugares para sentarse',
    }
    columnas = st.columns(2)
    for i, nombre in enumerate(titulos):
        with columnas[i % 2]:
            mostrar_indicador(titulos[nombre], indicadores[nombre])

    st.subheader('Diagnóstico social')
    # Evitamos mostrar desgloses de accesibilidad en grupos pequeños.
    # El umbral de 10 es una precaución propuesta, no una garantía de anonimato.
    izquierda, derecha = st.columns(2)
    with izquierda:
        if indicadores['ocupacion_alta']['total'] > 0:
            mostrar_grafica(grafica_ocupacion(seleccion), tabla_escala(seleccion, 'ocupacion'))
        else:
            st.info('Sin respuestas válidas de ocupación.')
        st.caption('Los niveles 4 y 5 indican percepción elevada, no aforo medido.')
        if indicadores['alguna_necesidad']['total'] > 0:
            mostrar_grafica(grafica_necesidades(seleccion), tabla_necesidades(seleccion))
        else:
            st.info('Sin respuestas válidas de necesidades.')
        st.caption('La gráfica excluye las respuestas «Nada hizo falta».')
    with derecha:
        if indicadores['grupos_especificos']['total'] >= 10 and dia == 'Todos' and hora == 'Todas':
            mostrar_grafica(grafica_accesibilidad(seleccion), tabla_accesibilidad(seleccion))
        else:
            st.info('El desglose de accesibilidad se muestra únicamente sin filtros y con suficientes respuestas.')
        if seleccion['facilidad'].count() > 0:
            mostrar_grafica(grafica_facilidad(seleccion), tabla_escala(seleccion, 'facilidad'))
        else:
            st.info('Sin respuestas válidas de facilidad.')
        st.caption('Escala de 1 a 5: significado de los extremos pendiente de confirmar.')

    with st.expander('Interpretación y recomendaciones'):
        st.write('Considerar espacios de descanso, información clara y atención accesible según las necesidades reportadas.')
        st.write('Las recomendaciones son propuestas académicas, no resultados de una intervención implementada.')
    with st.expander('Alcances y limitaciones'):
        st.write('Las encuestas no constituyen una muestra probabilística. La ocupación es percibida, no medida en tiempo real. No se dispone de indicadores ambientales medidos.')


# Prueba independiente. Al importar este módulo desde app.py no se ejecuta.
if __name__ == '__main__':
    st.set_page_config(page_title='Prueba de sostenibilidad', layout='wide')
    mostrar_sostenibilidad()
