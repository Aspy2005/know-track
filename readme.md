# KnowTrack Search Core: Motor de Búsqueda O(1)

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Testing](https://img.shields.io/badge/Tests-Pytest-green.svg)](https://pytest.org/)
[![Complexity](https://img.shields.io/badge/Search%20Complexity-O(1)-orange.svg)]()

## Objetivo del Proyecto

Desarrollar un módulo de indexación y búsqueda de documentos enfocado en la máxima **eficiencia de consulta**. El objetivo principal es garantizar una recuperación de documentos por etiqueta (Tag) en una **complejidad de tiempo promedio cercana a O(1)** (tiempo constante).

Esta eficiencia se logra mediante la estructura de **Índice Invertido** implementada con **Hash Maps (Diccionarios de Python)**, lo que permite el acceso instantáneo al conjunto de IDs de documentos asociados a una Tag.

***

## Estructura y Arquitectura Modular

El proyecto implementa una arquitectura limpia que sigue el principio de Separación de Responsabilidades, dividida en tres capas funcionales dentro del paquete `KnowTrackCore/`:

| Capa | Componente Principal | Rol y Principio Arquitectónico |
| :--- | :--- | :--- |
| **Core (knowtrack_core.py)** | `IndiceInvertido` | **Motor de Eficiencia O(1)**. Contiene la lógica algorítmica y la validación de integridad. |
| **Persistencia (documento_repository.py)** | `DocumentoRepository` | **Patrón Repositorio**. Abstrae el manejo de la base de datos (Diseñado para MongoDB). |
| **Servicio (knowtrack_service.py)** | `KnowTrackService` | **Orquestador y Fachada**. Gestiona el flujo (Indexar → Guardar) e implementa el **Rollback** de la indexación si la persistencia falla, garantizando la integridad de los datos. |

***

## Validación de Rendimiento y Calidad

### A. Prueba de Eficiencia O(1)

La eficiencia se validó empíricamente mediante una simulación de estrés documentada en el Notebook **`medicion_eficiencia.ipynb`**.

* **Simulación:** Indexación de **100,000 documentos**.
* **Resultado:** Se confirmó que el tiempo de búsqueda permanece constante (O(1)) independientemente del tamaño de la colección, cumpliendo con el requisito de rendimiento.

### B. Pruebas de Integración (Pytest)

Se utilizaron Pytest y Mocking para asegurar la confiabilidad y la robustez del sistema, incluyendo la validación de:
* El correcto lanzamiento de la excepción `DocumentoInvalidoError`.
* La funcionalidad de **Rollback** del índice ante fallos simulados del Repositorio (DB caída), evitando inconsistencias entre el índice y la persistencia.

***

## Cómo Ejecutar y Demostrar

### 1. Ejecutar la Demostración

El script **`demo.py`** es el punto de entrada para ver el flujo de trabajo completo del sistema.

```bash
# Ejecutar desde la carpeta raíz del proyecto
python demo.py