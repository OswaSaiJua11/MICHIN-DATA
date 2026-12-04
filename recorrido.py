from pathlib import Path

import pymupdf
import streamlit as st

CARPETA = Path(__file__).parent
MAPA = CARPETA / "Recorrido Acurio Michin.pdf"

PAGINAS = {"Nivel 1": 1, "Planta baja": 0}
GRAFOS = {
    "Nivel 1": CARPETA / "Grafo nivel 1.pdf",
    "Planta baja": CARPETA / "grafo PB.pdf",
}


def imagen_de_pdf(archivo, pagina=0, recortar=False):
    """Convierte un PDF en imagen, con opción de quitar márgenes blancos."""
    with pymupdf.open(str(archivo)) as documento:
        hoja = documento[pagina]
        recorte = hoja.rect
        dpi = 144

        if recortar:
            # Se busca el área que ocupan los nodos, flechas y etiquetas.
            # El fondo de página completa no se incluye en el recorte.
            limites = pymupdf.Rect()
            for tipo, coordenadas in hoja.get_bboxlog():
                rectangulo = pymupdf.Rect(coordenadas)
                if tipo == "fill-path" and rectangulo.contains(hoja.rect):
                    continue
                limites = limites | rectangulo

            if not limites.is_empty:
                # Dejamos un pequeño margen alrededor del grafo.
                recorte = pymupdf.Rect(
                    limites.x0 - 12, limites.y0 - 12,
                    limites.x1 + 12, limites.y1 + 12
                ) & hoja.rect
            dpi = 220

        imagen = hoja.get_pixmap(dpi=dpi, clip=recorte)
        return imagen.tobytes("png")


def mostrar_recorrido():
    st.subheader("Recorrido recomendado")
    st.write("Propuesta del equipo para reducir cruces en los puntos de mayor tránsito.")

    nivel = st.radio("Nivel del acuario", list(PAGINAS), horizontal=True)

    if MAPA.is_file():
        st.caption(
            "Rojo: cuello de botella. Amarillo: flujo denso o cruces. "
            "Verde: flujo fluido. Clasificación del recorrido, no aforo en tiempo real."
        )
        # El mapa ocupa todo el ancho disponible sin recortar ni deformar.
        imagen = imagen_de_pdf(MAPA, PAGINAS[nivel])
        st.image(imagen, width="stretch", output_format="PNG")
        st.caption("Pasa el cursor sobre el mapa y usa el icono de ampliar para verlo en pantalla completa.")
        st.download_button(
            "Descargar mapa en PDF",
            data=MAPA.read_bytes(),
            file_name=MAPA.name,
            mime="application/pdf",
        )
    else:
        st.warning(f"Coloca «{MAPA.name}» junto a app.py.")

    with st.expander(f"Ver grafo · {nivel}"):
        grafo = GRAFOS[nivel]
        if grafo.is_file():
            # Se aprovecha el ancho disponible y se recortan solo los márgenes.
            imagen_grafo = imagen_de_pdf(grafo, recortar=True)
            st.image(imagen_grafo, width="stretch", output_format="PNG")
            st.caption("Pasa el cursor sobre el grafo y usa el icono de ampliar.")
        else:
            st.warning(f"Coloca «{grafo.name}» junto a app.py.")