# ADR-0001: Lenguaje del servidor

- **Estado:** Aceptada
- **Fecha:** 2026-12-15

## Contexto

El servidor tiene que hablar MCP, consultar la API de GitHub y, para la HU-2, analizar el texto de
las memorias. Hay dos trabajos previos en la UBU: el asistente de prácticas ágiles de lod1004
(Node y Angular), que calcula métricas de proceso, y *tfg-topics* (Python), que analiza los temas
de las memorias.

## Opciones

1. **Python**, con el SDK oficial de MCP.
2. **TypeScript**, con el SDK oficial de MCP, reutilizando código de lod1004.
3. **Python, llamando al backend de lod1004** para las métricas.

## Decisión

Python (opción 1). Un solo lenguaje cubre las métricas y el análisis de texto, donde el ecosistema
de Python es el de referencia (*tfg-topics* lo usa), y hay SDK oficial de MCP.

Las métricas de lod1004 se reimplementan en lugar de reutilizar su backend: según el análisis del
17-11-2026, el backend guarda los resultados en MongoDB ligados a un usuario, no ofrece un endpoint
que devuelva las métricas de una URL sin guardarlas, su despliegue no respondía y el repositorio no
tiene una licencia clara.

## Consecuencias

- Se reutilizan las definiciones de lod1004 (qué medir y cómo interpretarlo), no su código, y se
  cita como trabajo relacionado.
- Reimplementar las métricas tiene un coste, a cambio de no depender de un servicio externo.
- Cambiar de lenguaje sigue siendo barato mientras el servidor sea una capa fina sobre la API.
