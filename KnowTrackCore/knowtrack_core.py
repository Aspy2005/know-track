
# ==============================================================================
# 1. Definición de Excepción Personalizada
# ==============================================================================
class DocumentoInvalidoError(Exception):
    """
    Excepción lanzada cuando un Documento no cumple con los requisitos mínimos de indexación.
    Esto incluye carecer de un ID único o tener una lista de Tags vacía.
    """
    pass

# ==============================================================================
# 2. Definición de la Clase de Datos Clave: Documento
# ==============================================================================
class Documento:
    """
    Modelo de datos central que representa la entidad a indexar y almacenar.
    Sus atributos se manejan como privados (__), siguiendo el principio de encapsulación.
    """
    def __init__(self, id: str, titulo: str, tags: list[str]):
        self.__id = id
        self.__titulo = titulo
        self.__tags = tags

    def get_id(self) -> str:
        """Retorna el ID único del documento, crucial para la indexación."""
        return self.__id

    def get_tags(self) -> list[str]:
        """Retorna la lista de etiquetas asociadas al documento."""
        return self.__tags
    
    def get_titulo(self) -> str:
        """Retorna el título del documento."""
        return self.__titulo

# ==============================================================================
# 3. Definición de la Estructura Clave: IndiceInvertido (El Motor O(1))
# ==============================================================================
class IndiceInvertido:
    """
    Núcleo de la búsqueda eficiente, diseñado para cumplir con la complejidad O(1) 
    en la recuperación de IDs de documentos.
    """
    def __init__(self):
        # La estructura clave: un Hash Map (diccionario) donde la clave es la Tag (str)
        # y el valor es un conjunto de IDs de documentos (set[str]). Usar un 'set' 
        # asegura IDs únicos y una búsqueda eficiente.
        self.__indice: dict[str, set[str]] = {}

    def _validar_documento(self, doc: Documento) -> None:
        """
        Método de validación interna. Asegura que el documento cumple con la integridad
        antes de ser añadido al índice. Lanza DocumentoInvalidoError si falla.
        """
        if not doc.get_id():
            raise DocumentoInvalidoError("El documento debe tener un ID único.")
        if not doc.get_tags():
            raise DocumentoInvalidoError("El documento debe contener al menos una Tag.")
            
    def indexar_documento(self, doc: Documento) -> None:
        """
        Procesa el documento y añade sus referencias al Hash Map.
        Esta operación es el corazón de la indexación.
        """
        self._validar_documento(doc)
        doc_id = doc.get_id()
        tags = doc.get_tags()

        # Recorremos cada Tag y la mapeamos al ID del documento
        for tag in tags:
            # Si la Tag no existe, la inicializamos con un conjunto vacío.
            if tag not in self.__indice:
                self.__indice[tag] = set()
            # Añadimos el ID del documento al conjunto de IDs de esa Tag.
            self.__indice[tag].add(doc_id)

    def buscar_por_tag(self, tag: str) -> list[str]:
        """
        Ejecuta la búsqueda O(1) recuperando directamente el conjunto de IDs
        asociados a la Tag.
        
        :param tag: La etiqueta de búsqueda.
        :return: Lista de IDs de documentos que coinciden. Retorna una lista vacía si la Tag no existe.
        """
        # Recuperamos el conjunto de IDs. Usamos set() por defecto si la Tag no existe.
        document_ids = self.__indice.get(tag, set())
        # Convertimos el set a list para la interfaz pública.
        return list(document_ids)

    def _desindexar_documento(self, doc: Documento) -> None:
        """
        Método de ROLLBACK. Elimina las referencias del documento
        del índice. Usado por el KnowTrackService si la persistencia falla.
        """
        doc_id = doc.get_id()
        tags = doc.get_tags()

        for tag in tags:
            if tag in self.__indice:
                # Usa discard() para eliminar el ID del conjunto sin fallar si ya no estaba.
                self.__indice[tag].discard(doc_id)
                
                # Limpiar tags vacías para optimizar memoria (eliminar la clave del diccionario).
                if not self.__indice[tag]:
                    del self.__indice[tag]