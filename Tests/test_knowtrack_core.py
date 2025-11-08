import pytest
from KnowTrackCore.knowtrack_core import (
    Documento, 
    IndiceInvertido, 
    DocumentoInvalidoError
)

# ==============================================================================
# Pruebas de Validación y Cobertura de Excepciones (Prioridad de Diseño)
# ==============================================================================

def test_documento_invalido_sin_id_lanza_excepcion():
    """
    Verifica que la indexación falle si el documento carece de ID único.
    Esta prueba asegura que la validación interna del Índice funciona correctamente.
    """
    # 1. Preparación de un documento sin ID (string vacío)
    doc_sin_id = Documento(id="", titulo="Un Doc", tags=["Tag1", "Tag2"])
    indice = IndiceInvertido()

    # 2. Afirmación del lanzamiento de la excepción (Se espera un DocumentoInvalidoError)
    with pytest.raises(DocumentoInvalidoError) as excinfo:
        indice.indexar_documento(doc_sin_id)

    # 3. Verificación del mensaje
    assert "ID único" in str(excinfo.value)


def test_documento_invalido_sin_tags_lanza_excepcion():
    """
    Verifica que la indexación falle si el documento tiene una lista de Tags vacía.
    Esta prueba cubre un Caso Límite, asegurando la estabilidad del sistema.
    """
    # 1. Preparación de un documento sin Tags (Lista vacía)
    doc_sin_tags = Documento(id="DOC_999", titulo="Vacío", tags=[])
    indice = IndiceInvertido()

    # 2. Afirmación del lanzamiento de la excepción (DocumentoInvalidoError esperado)
    with pytest.raises(DocumentoInvalidoError) as excinfo:
        indice.indexar_documento(doc_sin_tags)

    # 3. Verificación del mensaje
    assert "al menos una Tag" in str(excinfo.value)


# ==============================================================================
# Pruebas de Funcionalidad Básica O(1)
# ==============================================================================

def test_indexacion_y_busqueda_basica_correcta():
    """
    Verifica la funcionalidad principal: indexar múltiples documentos y que la 
    búsqueda O(1) recupere todos los IDs asociados a una Tag común.
    """
    # 1. Preparación de documentos que comparten una Tag ("Python")
    doc1 = Documento("DOC_001", "Py", ["Python", "Code"])
    doc2 = Documento("DOC_002", "Jupyter", ["Python", "Dev"])
    indice = IndiceInvertido()
    
    # 2. Acción: Indexación
    indice.indexar_documento(doc1)
    indice.indexar_documento(doc2)
    
    # 3. Afirmación de búsqueda por Tag compartida
    resultados_python = indice.buscar_por_tag("Python")
    
    # Comparamos listas ordenadas para evitar errores de orden
    assert sorted(resultados_python) == sorted(["DOC_001", "DOC_002"])


def test_busqueda_por_tag_inexistente_retorna_vacio():
    """
    Verifica que la búsqueda por una Tag que no está en el índice retorna una lista vacía, 
    asegurando un manejo elegante de los casos de no coincidencia.
    """
    # 1. Preparación
    doc1 = Documento("DOC_100", "Artículo", ["AI"])
    indice = IndiceInvertido()
    indice.indexar_documento(doc1)

    # 2. Acción: Búsqueda de una Tag que sabemos que no existe
    resultados_inexistente = indice.buscar_por_tag("NoExiste")

    # 3. Afirmación: Debe ser una lista vacía
    assert resultados_inexistente == []
    assert isinstance(resultados_inexistente, list)