# demo.py

# Importamos las entidades de la capa Core, el Mock Repository y la Fachada (Service).
from KnowTrackCore.knowtrack_core import Documento, IndiceInvertido 
from KnowTrackCore.documento_repository import DocumentoRepository
from KnowTrackCore.knowtrack_service import KnowTrackService

# ----------------------------------------------------------------------------------
# Bloque de ejecución principal
# ----------------------------------------------------------------------------------

if __name__ == "__main__":
    
    print("=============================================")
    print(" DEMO: KnowTrack Search Core (Arquitectura) ")
    print("=============================================")

    # 1. Instanciación de Componentes
    
    # Parámetros simulados: Mantenemos la interfaz de MongoDB aunque usemos el Mock.
    MONGO_URI = "SIMULADO" 
    DB_NAME = "SIMULADO"
    COLLECTION_NAME = "SIMULADO"
    
    # El Repositorio (Mock) simula la capa de Persistencia (Base de Datos).
    repo = DocumentoRepository(MONGO_URI, DB_NAME, COLLECTION_NAME) 
    # El Índice es el motor algorítmico, el Hash Map O(1).
    indice = IndiceInvertido() 
    # El Servicio orquesta las operaciones de indexación, persistencia y Rollback.
    service = KnowTrackService(repo, indice)

    # --- DATOS DE PRUEBA ---
    doc_1 = Documento("DOC-001", "Primer Borrador", ["Core", "Python", "Inicio"])
    doc_2 = Documento("DOC-002", "Resultados de la Medición O(1)", ["Core", "Eficiencia", "O(1)"])
    doc_3 = Documento("DOC-003", "Plan de Persistencia", ["MongoDB", "Datos", "Eficiencia"])

    # --------------------------------------------------
    # 3. Flujo Completo: Indexar y Guardar (Service)
    # --------------------------------------------------
    print("\n--- 1. Guardando e Indexando 3 Documentos ---")
    
    # El servicio gestiona la validación, la indexación en el Core y la persistencia en el Repositorio.
    service.indexar_y_guardar_documento(doc_1)
    service.indexar_y_guardar_documento(doc_2)
    service.indexar_y_guardar_documento(doc_3)

    # --------------------------------------------------
    # 4. Prueba de Búsqueda (O(1) + Recuperación del Repositorio)
    # --------------------------------------------------
    
    tag_a_buscar = "Core"
    print(f"\n--- 2. Buscando por Tag: '{tag_a_buscar}' (Espera DOC-001 y DOC-002) ---")

    # El servicio primero llama al Índice (búsqueda O(1) de IDs), y luego al Repositorio 
    # para recuperar los Documentos completos usando esos IDs.
    documentos_encontrados = service.buscar_documentos_por_tag(tag_a_buscar)

    if documentos_encontrados:
        print(f"✅ ¡Éxito! Encontrados {len(documentos_encontrados)} resultados:")
        for doc in documentos_encontrados:
            print(f"   - [ID: {doc.get_id()}] Título: {doc.get_titulo()}")
    else:
        print("❌ No se encontraron documentos para esa Tag.")
        
    print("\n=============================================")
    print(" Demostración de Arquitectura Finalizada ")
    print("=============================================")