# ADR-0002: SDK de MCP y transporte

- **Estado:** Aceptada
- **Fecha:** 2026-12-15

## Contexto

Para implementar el servidor en Python (ADR-0001) hay que elegir con qué SDK y por qué transporte
se comunica con el cliente. El SDK oficial tiene dos series: la 1.x, con la clase `FastMCP`, que
es la de la mayoría de tutoriales, y la 2.x, la estable actual, donde esa clase pasa a llamarse
`MCPServer`. Aparte existe `fastmcp`, un proyecto independiente que no es el SDK oficial. El
protocolo define dos transportes: stdio y Streamable HTTP.

## Opciones

- **SDK:** oficial 2.x, oficial 1.x o `fastmcp`.
- **Transporte:** stdio (el cliente lanza el servidor como proceso local) o Streamable HTTP (el
  servidor escucha en un puerto).

## Decisión

SDK oficial 2.x (`mcp>=2,<3`) y transporte stdio.

- La 2.x es la serie estable; empezar con la 1.x obligaría a migrar durante el TFG, y el límite
  `<3` evita cambios incompatibles sin darse cuenta.
- Con stdio no hay puertos ni autenticación: cada usuario ejecuta el servidor en su equipo, con su
  propio token de GitHub. Es lo que necesita un cliente de escritorio como Claude Desktop.

## Consecuencias

- Muchos ejemplos de internet usan la API 1.x y no funcionan con la 2.x: hay que contrastarlos
  con la documentación oficial.
- La versión exacta queda fijada en `uv.lock` (2.3.0).
- El SDK 2.x usa `httpx2` como cliente HTTP; el servidor usa el mismo para no tener dos.
- Ofrecer el servidor en remoto exigiría Streamable HTTP y resolver la autenticación. El SDK lo
  admite sin cambiar las tools; se decidirá con su propio ADR si hace falta.
