from typing import List, Optional, Dict
# Importamos la entidad de datos (Documento) desde el módulo core.
from KnowTrackCore.knowtrack_core import Documento 

class DocumentoRepository:
    """
    Capa de Persistencia (Patrón Repositorio).
    
    Esta clase actúa como una abstracción para las operaciones de la base de datos.
    En esta versión, simula una colección de MongoDB utilizando un diccionario en memoria 
    (Mock) para la demostración. En un entorno de producción, esta clase sería 
    reemplazada por la implementación real de pymongo.
    """
    
    def __init__(self, *args, **kwargs):
        # Inicializamos el diccionario interno.
        # La clave (str) es el ID del documento, y el valor (Documento) es la entidad.
        self.__database: Dict[str, Documento] = {}
        
        # Mensaje de consola para indicar que estamos usando la versión Mock.
        print("MOCK: Repositorio inicializado en memoria. (No se requiere conexión a MongoDB)")

    def save_document(self, doc: Documento) -> str:
        """
        Guarda o actualiza un documento en el repositorio simulado.
        
        La operación simula el 'insert' o 'update' de una base de datos 
        NoSQL como MongoDB.
        
        :param doc: El objeto Documento a guardar.
        :return: El ID único del documento guardado.
        """
        doc_id = doc.get_id()
        self.__database[doc_id] = doc # Almacenamos el documento usando su ID como clave.
        return doc_id

    def find_by_id(self, doc_id: str) -> Optional[Documento]:
        """
        Recupera un solo documento de la base de datos simulada usando su ID.
        
        :param doc_id: El ID único del documento a buscar.
        :return: El objeto Documento si se encuentra, o None si no existe.
        """
        return self.__database.get(doc_id)

    def find_all_by_ids(self, ids: List[str]) -> List[Documento]:
        """
        Recupera una lista de documentos basada en una lista de IDs proporcionada 
        por el Índice Invertido (capa Core).
        
        Este método es clave para la búsqueda, ya que la capa Core (O(1)) 
        solo devuelve IDs, y esta capa es la que recupera las entidades completas.
        
        :param ids: Lista de IDs de documentos a recuperar.
        :return: Lista de objetos Documento encontrados.
        """
        # Usamos una comprensión de lista para filtrar eficientemente solo los documentos 
        # cuyos IDs existen actualmente en el repositorio simulado.
        documentos_recuperados = [
            self.__database[doc_id] 
            for doc_id in ids 
            if doc_id in self.__database
        ]
        return documentos_recuperados

# NOTA: Si este proyecto pasara a producción, la implementación completa de MongoDB 
# reemplazaría los métodos de esta clase, sin afectar al KnowTrackService.