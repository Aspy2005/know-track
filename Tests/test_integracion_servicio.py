import pytest
from unittest.mock import Mock, MagicMock
from typing import List

# Importamos las clases a probar y sus dependencias
from KnowTrackCore.knowtrack_core import Documento, IndiceInvertido, DocumentoInvalidoError
from KnowTrackCore.knowtrack_service import KnowTrackService

# --- Fixtures (Setup) ---

@pytest.fixture
def mock_repo():
    """ 
    Fixture que simula (Mockea) la clase DocumentoRepository.
    Permite controlar las respuestas de la "base de datos" (ej. simular un fallo de conexión).
    """
    repo = Mock()
    # Configuramos el side_effect para que save_document siempre devuelva el ID
    repo.save_document.side_effect = lambda doc: doc.get_id()
    return repo

@pytest.fixture
def indice():
    """ 
    Fixture que proporciona una instancia real de IndiceInvertido.
    Probamos contra la lógica real del Hash Map.
    """
    return IndiceInvertido()

@pytest.fixture
def service(mock_repo, indice):
    """ 
    Fixture principal. Crea la instancia del Servicio con las dependencias inyectadas (DI).
    """
    return KnowTrackService(mock_repo, indice)

# --- Documentos de Prueba ---
doc_valido_1 = Documento("D-001", "Doc Test 1", ["TagA", "TagB"])
doc_valido_2 = Documento("D-002", "Doc Test 2", ["TagB", "TagC"])
doc_invalido_sin_tags = Documento("D-003", "Sin Tags", [])
# doc_invalido_sin_id no se usa aquí pero se mantiene por consistencia
# doc_invalido_sin_id = Documento("", "Sin ID", ["TagX"])


# ====================================================================
# Pruebas para KnowTrackService.indexar_y_guardar_documento()
# ====================================================================

def test_indexar_y_guardar_flujo_exitoso(service, mock_repo, indice):
    """ Verifica que un documento válido se guarda e indexa correctamente. """
    
    # Acción: Se ejecuta el flujo de trabajo completo
    service.indexar_y_guardar_documento(doc_valido_1)

    # 1. Verificación de Persistencia: Aseguramos que la delegación al Repositorio ocurrió una vez.
    mock_repo.save_document.assert_called_once_with(doc_valido_1)
    
    # 2. Verificación de Indexación: Confirmamos que el ID existe en el Índice O(1) para ambas Tags.
    assert doc_valido_1.get_id() in indice.buscar_por_tag("TagA")
    assert doc_valido_1.get_id() in indice.buscar_por_tag("TagB")


def test_indexar_y_guardar_lanza_error_por_doc_invalido(service, mock_repo):
    """ 
    Verifica que si el documento es inválido, el proceso falla en la validación inicial
    y el Repositorio (DB) NUNCA es llamado, ahorrando recursos. 
    """
    
    with pytest.raises(DocumentoInvalidoError):
        # La excepción es lanzada por la capa Core, antes de intentar guardar.
        service.indexar_y_guardar_documento(doc_invalido_sin_tags)

    # El Mock (Repositorio) debe confirmar que la función save_document NO fue invocada.
    mock_repo.save_document.assert_not_called()


def test_indexar_y_guardar_maneja_error_de_persistencia(service, mock_repo, indice):
    """ 
    Prueba crítica: Verifica el mecanismo de ROLLBACK. 
    Si el Repositorio falla (simulando una caída de DB), el documento debe ser desindexado.
    """
    
    # 1. Simulación de fallo: Hacemos que el método save_document lance una excepción (ej. Error de conexión)
    mock_repo.save_document.side_effect = Exception("Error de conexión a DB simulado")

    # Pre-condición: Indexamos el documento ANTES del fallo simulado
    # El servicio lo indexa en el 'try' y luego el 'save' falla.
    indice.indexar_documento(doc_valido_1)
    
    with pytest.raises(Exception) as excinfo:
        service.indexar_y_guardar_documento(doc_valido_1)

    # 2. Verificación del Rollback: El documento debe haber sido ELIMINADO del índice
    # Usamos el atributo privado del servicio para acceder al índice inyectado.
    assert doc_valido_1.get_id() not in indice.buscar_por_tag("TagA")


# ====================================================================
# Pruebas para KnowTrackService.buscar_documentos_por_tag()
# ====================================================================

def test_busqueda_completa_flujo_exitoso(service, mock_repo, indice):
    """
    Verifica que el flujo de búsqueda de dos pasos funcione:
    1. Índice O(1) da IDs. 2. Repositorio recupera Documentos.
    """
    # 1. Preparación: Indexamos ambos documentos en la instancia real del índice.
    indice.indexar_documento(doc_valido_1)
    indice.indexar_documento(doc_valido_2)
    
    # Configuramos el Mock del Repositorio para que devuelva los objetos completos 
    # cuando se le pidan los IDs.
    mock_repo.find_all_by_ids.return_value = [doc_valido_1, doc_valido_2]

    # 2. Acción: Búsqueda por la Tag 'TagB' (ambos documentos la tienen)
    resultados = service.buscar_documentos_por_tag("TagB")

    # 3. Verificación de la Delegación:
    # Verificamos que el Repositorio fue llamado con los IDs correctos obtenidos del índice O(1).
    ids_esperados = sorted(["D-001", "D-002"])
    ids_con_los_que_se_llamo = sorted(mock_repo.find_all_by_ids.call_args[0][0])
    
    assert ids_con_los_que_se_llamo == ids_esperados
    
    # La lista final debe contener los objetos Documento completos.
    assert len(resultados) == 2
    assert isinstance(resultados[0], Documento)


def test_busqueda_retorna_vacio_si_tag_no_existe(service, mock_repo):
    """ 
    Verifica que si el índice O(1) no encuentra la Tag, el flujo se detiene allí.
    El Repositorio (DB) NO debe ser llamado si no hay IDs para buscar. 
    """

    # Acción: Búsqueda de una Tag que no está en el índice.
    resultados = service.buscar_documentos_por_tag("TagZ")
    
    # El Repositorio debe confirmar que find_all_by_ids NO fue llamado.
    mock_repo.find_all_by_ids.assert_not_called()
    assert resultados == []