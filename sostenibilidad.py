"""Interfaz del diagnóstico social del Acuario Michin en Streamlit."""

import streamlit as st
import matplotlib.pyplot as plt

from graficas import ORDEN_FACTORES

from datos_sociales import (
    cargar_datos_sociales, calcular_indicadores, tabla_escala,
    tabla_accesibilidad, tabla_necesidades,
)
from graficas_sociales import (
    grafica_ocupacion, grafica_accesibilidad,
    grafica_necesidades, grafica_facilidad,
)


MIN_RESPUESTAS_SOCIALES = 10


def mostrar_indicador(titulo, resultado, reservado=False):
    """Muestra un porcentaje y su denominador real."""
    if reservado:
        st.metric(titulo, 'No disponible')
        st.caption('Por privacidad, se consulta únicamente sin filtros.')
        return
    if 0 < resultado['total'] < MIN_RESPUESTAS_SOCIALES:
        st.metric(titulo, 'Datos insuficientes')
        st.caption(f'Se requieren al menos {MIN_RESPUESTAS_SOCIALES} respuestas válidas.')
        return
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
    st.write('Diagnóstico de las necesidades y experiencias de los visitantes, como complemento al análisis de espera y al recorrido recomendado.')
    # Usamos la misma base de datos que el dashboard original.
    try:
        datos = cargar_datos_sociales()
    except (OSError, ValueError, ImportError) as error:
        st.error(f'No se pudieron cargar los datos sociales: {error}')
        return

    # Orden natural, conservando cualquier categoría adicional del Excel.
    dias = list(datos['día'].dropna().unique())
    horas = list(datos['hora'].dropna().unique())
    dias = [d for d in ORDEN_FACTORES['día'] if d in dias] + [d for d in dias if d not in ORDEN_FACTORES['día']]
    horas = [h for h in ORDEN_FACTORES['hora'] if h in horas] + [h for h in horas if h not in ORDEN_FACTORES['hora']]
    columna_dia, columna_hora = st.columns(2)
    with columna_dia:
        dia = st.selectbox('Día de visita', ['Todos'] + dias, key='social_dia')
    with columna_hora:
        hora = st.selectbox('Hora de llegada', ['Todas'] + horas, key='social_hora')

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
    sin_filtros = dia == 'Todos' and hora == 'Todas'
    titulos = {
        'ocupacion_alta': 'Percepción elevada de ocupación',
        'grupos_especificos': 'Grupos con necesidades específicas',
        'alguna_necesidad': 'Necesidades durante la espera',
        'asientos': 'Necesidad de lugares para sentarse',
    }
    columnas = st.columns(2)
    for i, nombre in enumerate(titulos):
        with columnas[i % 2]:
            mostrar_indicador(titulos[nombre], indicadores[nombre],
                              reservado=(nombre == 'grupos_especificos' and not sin_filtros))

    st.caption('Cada indicador utiliza las respuestas válidas de su pregunta. '
               'En la encuesta completa, 303 registros tienen respuesta de ocupación y 198 '
               'de accesibilidad, necesidades y facilidad: estas tres preguntas se agregaron '
               'durante el trabajo de campo (105 registros anteriores). Los filtros pueden '
               'cambiar estos denominadores.')
    st.caption(f'Por precaución, los indicadores y gráficas requieren al menos {MIN_RESPUESTAS_SOCIALES} '
               'respuestas válidas por pregunta. La información de accesibilidad se presenta únicamente sin filtros. '
               'Estas medidas reducen la exposición de grupos pequeños, pero no garantizan anonimato.')
    st.subheader('Diagnóstico social')
    # Evitamos mostrar desgloses de accesibilidad en grupos pequeños.
    # El umbral de 10 es una precaución propuesta, no una garantía de anonimato.
    izquierda, derecha = st.columns(2)
    with izquierda:
        if indicadores['ocupacion_alta']['total'] >= MIN_RESPUESTAS_SOCIALES:
            mostrar_grafica(grafica_ocupacion(seleccion), tabla_escala(seleccion, 'ocupacion'))
        else:
            st.info('Sin suficientes respuestas válidas de ocupación.')
        st.caption('Los niveles 4 y 5 indican percepción elevada, no aforo medido.')
        if indicadores['alguna_necesidad']['total'] >= MIN_RESPUESTAS_SOCIALES:
            mostrar_grafica(grafica_necesidades(seleccion), tabla_necesidades(seleccion))
        else:
            st.info('Sin suficientes respuestas válidas de necesidades.')
        st.caption('La gráfica excluye las respuestas «Nada hizo falta». El turquesa identifica la categoría de lugares para sentarse.')
    with derecha:
        if indicadores['grupos_especificos']['total'] >= MIN_RESPUESTAS_SOCIALES and sin_filtros:
            mostrar_grafica(grafica_accesibilidad(seleccion), tabla_accesibilidad(seleccion))
        else:
            st.info('El desglose de accesibilidad se muestra únicamente sin filtros y con suficientes respuestas.')
        if seleccion['facilidad'].count() >= MIN_RESPUESTAS_SOCIALES:
            mostrar_grafica(grafica_facilidad(seleccion), tabla_escala(seleccion, 'facilidad'))
        else:
            st.info('Sin suficientes respuestas válidas de facilidad.')
        st.caption('Escala confirmada: 1 = Muy fácil; 5 = Muy difícil. Los niveles 2 a 4 son intermedios.')
        if seleccion['facilidad'].count() >= MIN_RESPUESTAS_SOCIALES:
            facilidad = seleccion['facilidad'].dropna()
            muy_facil = int((facilidad == 1).sum())
            muy_dificil = int((facilidad == 5).sum())
            total = len(facilidad)
            st.caption(f'En la selección: {muy_facil} de {total} ({muy_facil / total:.2%}) '
                       f'calificaron la espera como muy fácil y {muy_dificil} de {total} '
                       f'({muy_dificil / total:.2%}) como muy difícil.')

    with st.expander('Interpretación y recomendaciones'):
        st.caption('Recomendaciones generales basadas en la encuesta completa, independientes de los filtros.')
        general = calcular_indicadores(datos)
        asientos = general['asientos']
        ocupacion = general['ocupacion_alta']
        grupos = general['grupos_especificos']
        st.write(f"**Comodidad:** {asientos['conteo']} de {asientos['total']} respuestas reportaron necesidad de asientos. "
                 'Se propone valorar espacios de descanso, sin obstruir la circulación.')
        st.write(f"**Orientación:** {ocupacion['conteo']} de {ocupacion['total']} respuestas percibieron ocupación elevada. "
                 'Se propone revisar la orientación del recorrido y ofrecer información clara, sin confundir percepción con aforo medido.')
        st.write(f"**Inclusión:** {grupos['conteo']} de {grupos['total']} respuestas señalaron necesidades específicas en su grupo. "
                 'Se propone verificar rutas accesibles y mantener opciones de atención presencial.')
        st.write('Una espera percibida como fácil no elimina las necesidades particulares de comodidad y accesibilidad.')
        st.write('Las recomendaciones son propuestas académicas, no resultados de una intervención implementada.')
    with st.expander('Alcances y limitaciones'):
        st.write('Las encuestas no constituyen una muestra probabilística. La ocupación es percibida, no medida en tiempo real. No se dispone de indicadores ambientales medidos.')


# Prueba independiente. Al importar este módulo desde app.py no se ejecuta.
if __name__ == '__main__':
    st.set_page_config(page_title='Prueba de sostenibilidad', layout='wide')
    mostrar_sostenibilidad()
