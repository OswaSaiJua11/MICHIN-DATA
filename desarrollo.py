"""Contenido cualitativo del proyecto Acuario Michin.
Fuente: Michin_Desarrollo_Sostenible.docx, apartados 4 a 10.
"""
import streamlit as st

# Cada objetivo contiene su contribución esperada, riesgo y prevención.
ODS = {
    '8. Trabajo decente y crecimiento económico': ['Complementaria', 'Organización del servicio', 'Sobrecarga laboral', 'Considerar las capacidades laborales.'],
    '9. Industria, innovación e infraestructura': ['Directa', 'Ciencia de datos aplicada', 'Dependencia tecnológica', 'Mantener alternativas presenciales.'],
    '10. Reducción de las desigualdades': ['Prioritaria', 'Accesibilidad e inclusión', 'Exclusión digital', 'Promover un diseño inclusivo.'],
    '11. Ciudades y comunidades sostenibles': ['Directa', 'Orientación y convivencia', 'Distribución inadecuada', 'Evaluar los recorridos.'],
    '12. Producción y consumo responsables': ['Complementaria', 'Uso responsable de información', 'Recursos innecesarios', 'Priorizar la utilidad.'],
    '14. Vida submarina': ['Complementaria', 'Sensibilización', 'Posibles alteraciones', 'Consultar especialistas.'],
    '15. Vida de ecosistemas terrestres': ['Complementaria', 'Respeto por la biodiversidad', 'Priorizar el entretenimiento sobre el bienestar', 'Considerar el respeto por la vida.'],
}


def mostrar_ods():
    """Permite consultar cada objetivo sin repetir la interfaz."""
    objetivo = st.selectbox('Selecciona un ODS', list(ODS), index=2, key='desarrollo_ods')
    prioridad, aporte, riesgo, medida = ODS[objetivo]
    st.markdown(f"**{objetivo}**")
    st.caption('Vinculación: ' + prioridad)
    izquierda, derecha = st.columns(2)
    with izquierda:
        st.markdown('**Contribución esperada**')
        st.write(aporte)
    with derecha:
        st.markdown('**Riesgo potencial**')
        st.write(riesgo)
        st.markdown('**Medida preventiva**')
        st.write(medida)
    st.caption('Clasificación cualitativa: no demuestra cumplimiento de los ODS.')


def mostrar_arbol(ramas, centro, raices, solucion=False):
    """Representa los tres niveles del árbol con componentes de Streamlit."""
    st.markdown('**Fines esperados**' if solucion else '**Consecuencias potenciales**')
    for elemento in ramas:
        st.write('• ' + elemento)
    st.markdown('↑')
    st.info(centro)
    st.markdown('↑')
    st.markdown('**Medios propuestos**' if solucion else '**Factores identificados**')
    for elemento in raices:
        st.write('• ' + elemento)


def mostrar_arboles():
    """Presenta el problema y su alternativa de solución en paralelo."""
    izquierda, derecha = st.columns(2)
    with izquierda:
        st.subheader('Árbol de problemas')
        mostrar_arbol(
            ['Incomodidad y experiencia desigual', 'Barreras de accesibilidad e incertidumbre', 'Dificultades de circulación y posible presión laboral'],
            'Percepción de concentración de visitantes y necesidades diferenciadas de accesibilidad, comodidad y orientación en el Acuario Michin CDMX.',
            ['Percepción elevada de ocupación reportada en la encuesta', 'Necesidad de asientos y necesidades diferenciadas', 'Necesidad de información clara y de menor ruido o concentración'])
    with derecha:
        st.subheader('Árbol de soluciones')
        mostrar_arbol(
            ['Mejor distribución e inclusión', 'Comodidad y autonomía', 'Mejor orientación y experiencia'],
            'Mejorar la organización, accesibilidad, comodidad y orientación mediante tecnología socialmente responsable.',
            ['Analizar patrones de visita', 'Verificar rutas e información accesible', 'Identificar espacios de descanso', 'Ofrecer orientación digital y mantener atención presencial'], True)
    st.caption('Las consecuencias son potenciales y los beneficios son esperados. No se han demostrado efectos causales ni mejoras implementadas. Las prioridades de intervención son propuestas cualitativas sujetas a revisión.')
    with st.expander('Prioridades de intervención'):
        st.table({'Acción': ['Recomendaciones por patrones de visita', 'Indicadores de equidad', 'Orientación digital', 'Rutas accesibles', 'Espacios de descanso', 'Infraestructura'], 'Prioridad o condición': ['Alta', 'Alta', 'Media-alta', 'Verificación física', 'Verificar ubicación', 'Responsabilidad de la administración']})


def mostrar_rsu():
    """Resume las dimensiones y compromisos del equipo universitario."""
    dimensiones = {
        'Formación profesional': 'Aplicar conocimientos a un servicio cotidiano.',
        'Investigación responsable': 'Respetar la integridad de los datos y sus límites.',
        'Participación social': 'Considerar experiencias de visitantes.',
        'Compromiso ético': 'Priorizar dignidad, equidad, inclusión y respeto por la vida.'}
    for titulo, descripcion in dimensiones.items():
        st.markdown('**' + titulo + '**')
        st.write(descripcion)
    st.write('Compromisos: honestidad académica, rigor metodológico, confidencialidad, equidad, inclusión, responsabilidad ambiental, transparencia y participación colectiva.')


def mostrar_gobernanza():
    """Describe medidas propuestas, sin afirmar que ya fueron implementadas."""
    principios = {
        'Consentimiento y privacidad': 'Limitar la recopilación a información necesaria y proteger registros.',
        'Integridad': 'Conservar originales y documentar correcciones.',
        'Equidad': 'No invisibilizar necesidades minoritarias.',
        'Transparencia': 'Explicar denominadores, limitaciones y recomendaciones.',
        'Participación': 'Consultar a actores afectados y validar interpretaciones.',
        'Responsabilidad': 'Evitar usos ajenos a la finalidad académica y divulgar resultados agregados.'}
    for titulo, descripcion in principios.items():
        with st.expander(titulo):
            st.write(descripcion)
    st.markdown('**Ciclo de vida propuesto**')
    st.write('Recopilación → almacenamiento → limpieza → procesamiento → visualización → revisión ética → conservación o eliminación responsable.')
    st.write('Se propone un comité con representación social, institucional, académica y ambiental. El comité no ha sido constituido.')


def mostrar_desarrollo():
    """Interfaz reutilizable dentro de la pestaña de sostenibilidad."""
    st.markdown('### Estrategias de mejora y gestión responsable')
    # Estos apartados son cualitativos y no dependen de los filtros de encuestas.
    st.caption('Contenido general del proyecto, independiente de los filtros por día y hora.')
    opcion = st.radio('Consultar apartado', ['ODS', 'Problemas y soluciones', 'Responsabilidad social', 'Gobernanza de datos'], horizontal=True, key='desarrollo_apartado')
    if opcion == 'ODS':
        mostrar_ods()
    elif opcion == 'Problemas y soluciones':
        mostrar_arboles()
    elif opcion == 'Responsabilidad social':
        mostrar_rsu()
    else:
        mostrar_gobernanza()

# Prueba independiente; no se ejecuta al importar el módulo.
if __name__ == '__main__':
    st.set_page_config(page_title='Prueba de desarrollo', layout='wide')
    mostrar_desarrollo()