# Instrucciones para Claude en este repositorio

Proyecto: TFG «Asistente MCP para trabajos fin de grado» (Juan Reyes Barrios, Universidad de
Burgos). Servidor MCP que permite a un LLM comparar un TFG, a partir de la URL de su repositorio en
GitHub, con TFG ya defendidos. Las historias de usuario son #1 (comparación cuantitativa) y #2
(comparación cualitativa). El flujo de trabajo está en `docs/flujo-de-trabajo.md`.

## Idioma y tono

- Español. Términos técnicos habituales en inglés (tool, transport, rate limit…).
- Profesional y directo, sin entusiasmo ni frases motivacionales.

## Principio: pasos pequeños y validados por Juan

Juan tiene que entender y aprobar todo lo que entra en el repositorio.

1. Antes de cambiar nada, explica qué vas a hacer, en qué ficheros, cómo y por qué, y espera un
   «sí» explícito. Una aprobación vale para ese paso, no para los siguientes.
2. Un paso es un cambio pequeño: un fichero o un bloque acotado. Si hace falta más, divídelo.
3. Después de cada cambio, enseña el diff y resume qué ficheros has tocado y qué comandos has
   ejecutado, con su resultado.
4. Todo trabajo corresponde a un paso de una issue existente. Si lo pedido no encaja en ninguna,
   dilo y para.
5. Nada fuera de la issue: ni pasos extra, ni refactorizaciones, ni ficheros, ni dependencias. Si
   ves algo mejorable, menciónalo en una línea y sigue con lo pedido.
6. Si algo es ambiguo o hay varias soluciones válidas, pregunta o expón las opciones antes de
   escribir.

## Commits, ramas y pull requests

- Al terminar un paso, sugiere un mensaje de commit: en imperativo, en español y con la issue al
  final, por ejemplo `Añade plantillas de issue y de pull request (#3)`. Juan decide si hace el
  commit él o lo haces tú.
- Solo haces `git commit` o `git push` cuando Juan lo autoriza expresamente para ese commit, con el
  mensaje que él apruebe, y añadiendo por nombre solo los ficheros de ese paso (nunca `git add .`).
- Nunca: `merge`, `rebase`, `reset`, `push --force`, etiquetas de git, borrar ramas ni reescribir
  el historial.
- Ninguna mención a Claude ni a la IA en commits, pull requests ni ficheros: ni `Co-Authored-By`
  ni «Generated with…».
- No crees, edites ni cierres issues, pull requests, milestones, etiquetas ni sprints de Zube. Si se
  pide un borrador, se entrega como texto en el chat.
- No cambies la configuración del repositorio ni los permisos sin aprobación expresa.

## Lo que puedes hacer sin preguntar

Solo comandos que no cambian nada: `git status`, `git log`, `git diff`, `git show`, `git branch`,
`git fetch`, y leer o buscar ficheros (`ls`, `cat`, `grep`, `find`).

## Convenciones

- Las de `docs/flujo-de-trabajo.md`: rama por issue, commits con `(#n)`, pull request con
  `Closes #n`, *merge commit*.
- Markdown con líneas de unos 100 caracteres.
- No inventes APIs: contrasta con la documentación oficial o con el código instalado, y dilo si no
  puedes verificarlo.
- De los repositorios de terceros no se guardan datos personales más allá de lo necesario.
- En Windows, git deja los ficheros con fin de línea CRLF. Antes de dar un fichero por modificado,
  compruébalo con `git diff --ignore-cr-at-eol`.
