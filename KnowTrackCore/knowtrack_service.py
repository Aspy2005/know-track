from typing import List, Optional
# Importamos todas las dependencias del Core y del Repositorio.
from KnowTrackCore.knowtrack_core import Documento, IndiceInvertido, DocumentoInvalidoError
from KnowTrackCore.documento_repository import DocumentoRepository

class KnowTrackService:
    """
    Capa de Servicio. Actúa como la Fachada pública de la librería.
    Su responsabilidad principal es orquestar el flujo de datos y garantizar la
    integridad del sistema (índice en memoria vs. datos persistentes).
    """
    
    def __init__(self, repo: DocumentoRepository, indice: IndiceInvertido):
        """
        Inyección de Dependencias (DI). Recibe el Repositorio y el Índice,
        permitiendo que el servicio opere sin conocer la implementación interna de ambos.
        """
        self.__repository = repo
        self.__indice = indice
        
    def indexar_y_guardar_documento(self, doc: Documento) -> str:
        """
        Flujo de trabajo transaccional:
        1. Intenta indexar el documento (validación).
        2. Intenta guardar el documento en la base de datos (operación de riesgo).
        3. Si el guardado falla, ejecuta un ROLLBACK en el índice.
        """
        try:
            # 1. VALIDACIÓN/INDEXACIÓN: El motor Core valida y añade la referencia.
            # Esto debe ir primero para asegurar que el documento es válido antes de la persistencia.
            self.__indice.indexar_documento(doc)
            
            # 2. PERSISTENCIA: Se delega al Repositorio (simulando la conexión a MongoDB).
            doc_id = self.__repository.save_document(doc)
            
            print(f"Documento {doc_id} guardado y referenciado exitosamente.")
            return doc_id
            
        except DocumentoInvalidoError as e:
            # Captura y propaga errores de validación, sin necesidad de Rollback.
            raise
            
        except Exception as e:
            # 3. ROLLBACK: Si cualquier otra excepción ocurre (ej: fallo de conexión a DB).
            # Se deshace la indexación para evitar inconsistencias de datos.
            self.__indice._desindexar_documento(doc)
            print(f"Error crítico en el proceso de alta. Rollback ejecutado en índice.")
            # Se propaga el error original para que el código llamador lo maneje.
            raise 
            
    def buscar_documentos_por_tag(self, tag: str) -> List[Documento]:
        """
        Ejecuta la consulta completa: Búsqueda O(1) + Recuperación de Entidades.
        
        1. Consulta el Índice (rápido).
        2. Consulta la Base de Datos (recuperación de datos completos).
        
        :param tag: La etiqueta de búsqueda.
        :return: Una lista de objetos Documento completos.
        """
        # 1. Búsqueda O(1): Obtiene solo los IDs que coinciden con la Tag.
        document_ids = self.__indice.buscar_por_tag(tag)
        
        if not document_ids:
            return []
        
        # 2. Recuperación Masiva: Delega al Repositorio para obtener los documentos 
        # completos (título, etc.) con una consulta eficiente.
        documentos_completos = self.__repository.find_all_by_ids(document_ids)
        
        return documentos_completos