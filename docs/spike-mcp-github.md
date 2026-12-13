# Spike: servidor MCP mínimo sobre la API de GitHub

Issue #5, parte de la historia #1. Terminado el 13-12-2026.

## Pregunta

¿Puede un cliente MCP obtener datos de un repositorio de GitHub, a partir de su URL, mediante tools
de un servidor propio hecho con el SDK oficial de MCP para Python?

## Respuesta

Sí. Claude, desde la aplicación de escritorio y por stdio, llamó a la tool `get_repo_summary` con la
URL de este repositorio y recibió sus datos reales. Con un repositorio inexistente recibió el motivo
del error y no inventó datos.

Se probó con el SDK `mcp` 2.3.0, una tool, el endpoint `GET /repos/{owner}/{repo}` y 24 tests
sin red.

## Hallazgos

1. **El lenguaje principal sale «TeX».** GitHub cuenta la memoria en LaTeX como código, y en un TFG
   suele pesar más que el código. Hará falta calcular el lenguaje sin la documentación.
2. **`created_at` no es el inicio del TFG.** Este repositorio se creó el 04-12-2026, pero el trabajo
   empezó en noviembre. Las ventanas temporales de la #1 necesitan poder fijar el inicio a mano.
3. **El error llega al modelo** con el prefijo del SDK («Error executing tool get_repo_summary:») y
   nuestro mensaje. El modelo lo entiende y no inventa datos.
4. **Funciona sin token** con pocas llamadas. Para recorrer el corpus hará falta token.

## Implicaciones para la arquitectura (#7)

Métricas que excluyan la documentación, inicio del TFG configurable y token para el corpus.
