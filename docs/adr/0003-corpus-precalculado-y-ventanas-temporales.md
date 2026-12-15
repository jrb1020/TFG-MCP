# ADR-0003: Corpus precalculado y comparación por ventanas temporales

- **Estado:** Propuesta (se validará con un spike en el Sprint 1)
- **Fecha:** 2026-12-15

## Contexto

La HU-1 compara las métricas de un TFG con las del corpus: la lista de `tfg-topics`, unos 340
repositorios. El tutor señaló en la #1 que solo tiene sentido comparar repositorios en el mismo
momento de su desarrollo. Además, consultar la API para todo el corpus en cada comparación gasta la
cuota de GitHub, tarda minutos y no es reproducible, porque hay repositorios que se borran o se
hacen privados.

## Opciones

- **Datos del corpus:** consultarlos en vivo en cada comparación, o precalcularlos una vez.
- **Momento de la comparación:** totales sin ventana, misma edad del repositorio o mismo progreso
  relativo (porcentaje de la duración total).

## Decisión

- **Corpus precalculado.** Por cada TFG, una serie semanal de métricas acumuladas, guardada con su
  fecha de extracción. En cada comparación solo se consulta en vivo el repositorio base.
- **Comparación por edad.** El inicio de un repositorio es su fecha de creación, o la de su primer
  commit propio si es anterior, y se puede fijar a mano. La edad del repositorio base va de su
  inicio a hoy o a la fecha indicada. Cada TFG del corpus se mide en la misma ventana desde su
  propio inicio: métricas acumuladas y ritmo de las dos últimas semanas. Los que ya estaban
  presentados a esa edad se excluyen, y se indica cuántos entran en la comparación.
- **Resultado:** la posición (percentil) del repositorio base en cada métrica.
- **Progreso relativo, como opción,** si el alumno indica su fecha prevista de presentación.

## Consecuencias

- La comparación es rápida y reproducible, y solo el repositorio base gasta cuota.
- El corpus se queda desactualizado: hay que regenerarlo al incorporar convocatorias nuevas.
- Las métricas de estructura (tests, CI) en una fecha pasada exigen consultar el árbol del
  repositorio en esa fecha, con más peticiones al precalcular.
- Del CSV de `tfg-topics` solo se usan la URL y las fechas; no los nombres ni las notas.
- Quedan por validar en el spike: el coste real de precalcular, la regla para fijar el inicio y el
  formato en que se guarda el corpus.
