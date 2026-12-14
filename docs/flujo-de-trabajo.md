# Flujo de trabajo

El proyecto se gestiona con Scrum sobre GitHub y Zube. La fuente de verdad son las issues, las pull
requests y los milestones de GitHub. Zube los muestra en un tablero y añade la estimación en puntos
y los gráficos de sprint (burndown, velocidad).

## Sprints

- Cada sprint termina en una reunión con el tutor, que hace de revisión y retrospectiva. Por eso
  la duración de los sprints puede variar.
- Cada sprint es un milestone `Sprint N` en GitHub y un sprint con el mismo nombre y las mismas
  fechas en Zube. El objetivo del sprint va en la descripción del milestone.
- Al planificar, las issues comprometidas reciben el milestone y se estiman en Zube.
- Lo que no está comprometido se queda en el backlog, sin milestone.
- Al cerrar el sprint, las issues sin terminar pasan al backlog o al siguiente sprint. El resultado
  de la revisión se anota en el Anexo A de la memoria (planificación temporal), junto con la
  captura del burndown de Zube.

## Issues

- **Historia** (`historia`): funcionalidad con valor para el usuario, con criterios de
  aceptación. No se estima; se divide en issues hijas.
- **Tarea**: trabajo concreto de al menos un día. Lleva `documentation` (memoria y documentación)
  o `enhancement` (código y configuración).
- **Spike** (`spike`): investigación de duración limitada que responde a una pregunta.
- **Bug** (`bug`): algo que no funciona como debería.

Una tarea o un spike que forma parte de una historia lo dice en su descripción (`Parte de #n`) y
aparece como sub-issue de la historia.

## Estimación

Solo en Zube, con puntos. No hay etiquetas de talla. Una issue demasiado grande para un sprint se
divide.

## Ramas, commits y pull requests

- Una rama por issue, creada desde `main`: `<n>-descripcion-corta`.
- Commits pequeños, en imperativo y con la issue al final: `Añade la tool get_repo_summary (#5)`.
- Todo entra en `main` por pull request con `Closes #n`. No se admite push directo a `main`.
- Las pull requests se integran con *merge commit*, no con *squash*, para conservar cada commit en
  el historial.
- Una decisión de diseño no trivial lleva un ADR en `docs/adr/`.

## Definición de preparado

Una issue puede entrar en un sprint cuando:

- dice qué hay que hacer y cuándo estará hecha («Hecho cuando»);
- viene de algo acordado con el tutor o de una historia;
- está estimada en Zube.

## Definición de hecho

Una issue está hecha cuando:

- cumple todos los puntos de su «Hecho cuando»;
- sus commits la citan y ha entrado en `main` por una pull request;
- todo lo hecho con ayuda de IA lo he revisado y entendido yo (ver `CLAUDE.md`).

Un sprint está hecho cuando todas sus issues están cerradas o reasignadas y la revisión con el
tutor está anotada.

## Integración continua

El workflow `.github/workflows/ci.yml` se ejecuta en cada pull request y en cada push a `main`:

- `python (3.11)` y `python (3.13)`: `ruff`, `mypy` y `pytest` en la versión mínima de Python
  admitida y en una reciente.
- `memoria`: compila la memoria y los anexos y publica los PDF como artifact `memoria-pdf`.

Los tres son checks obligatorios para fusionar en `main`. Las actions se fijan por commit (SHA),
con la versión en un comentario.
