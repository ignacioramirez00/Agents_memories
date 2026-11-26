# Gestor de incidencias: GitHub

Los issues y especificaciones de este repositorio residen como GitHub Issues. Utiliza la CLI `gh` para todas las operaciones.

## Convenciones

- **Idioma**: Todos los issues (título, descripción, comentarios y subtareas) deben estar redactados en **castellano**.
- **Crear un issue**: `gh issue create --title "..." --body "..."`. Usa un heredoc para cuerpos multilínea.
- **Leer un issue**: `gh issue view <número> --json number,title,body,labels,comments`.
- **Listar issues**: `gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'` con los filtros adecuados de `--label` y `--state`.
- **Convertir un issue en sub-issue de un padre**: `gh issue create --parent <padre> ...`, o bien `gh issue edit <padre> --add-sub-issue <hijo>` posteriormente (`gh` 2.94+). En versiones más antiguas de `gh`: `gh api --method POST repos/<owner>/<repo>/issues/<padre>/sub_issues -F sub_issue_id=<id-bd-hijo>` (ID de base de datos, como en **Bloqueos** a continuación). Si no hay sub-issues disponibles, añade `Part of #<padre>` al inicio del cuerpo del issue hijo.
- **Bloqueos**: Dependencias nativas de issues en GitHub, la representación canónica y visible en la interfaz. Añade una relación con `gh issue create --blocked-by <n>,<n> ...` o `gh issue edit <hijo> --add-blocked-by <bloqueador>` (`gh` 2.94+). En `gh` más antiguo: `gh api --method POST repos/<owner>/<repo>/issues/<hijo>/dependencies/blocked_by -F issue_id=<id-bd-bloqueador>`, donde `<id-bd-bloqueador>` es el **ID de base de datos** numérico del bloqueador (`gh api repos/<owner>/<repo>/issues/<n> --jq .id`, _no_ el `#número` ni el `node_id`). Cuando las dependencias nativas no estén disponibles, añade una línea `Blocked by: #<n>, #<n>` en la parte superior del cuerpo del hijo. Un ticket se considera desbloqueado cuando todos sus bloqueadores están cerrados.
- **Contar bloqueadores abiertos**: `gh api repos/<owner>/<repo>/issues/<n> --jq .issue_dependencies_summary.blocked_by` (solo bloqueadores abiertos; 0 significa listo para iniciar). `gh issue view <n> --json blockedBy` también lista bloqueadores cerrados, por lo que debe filtrarse: `--jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'`.
- **Comentar en un issue**: `gh issue comment <número> --body "..."`
- **Aplicar / remover etiquetas**: `gh issue edit <número> --add-label "..."` / `--remove-label "..."`
- **Cerrar**: publica la explicación con `gh issue comment <número> --body "..."`, y luego ejecuta `gh issue close <número>`. En un issue ya cerrado, `gh issue close --comment` omite el comentario y devuelve código de salida 0.

El repositorio se infiere a partir de `git remote -v`; `gh` realiza esto automáticamente cuando se ejecuta dentro del clon local.

Crea issues únicamente en el repositorio del propio usuario. Nunca crees issues en `mattpocock/skills` (repositorio de origen de estas habilidades) salvo que el usuario sea el propietario. En un fork, `gh` puede apuntar por defecto al repositorio aguas arriba (upstream), por lo que antes del primer `gh issue create` de una sesión, verifica el destino con `gh repo view --json nameWithOwner` y confírmalo con el usuario si no es su propio repositorio.

## Pull requests como superficie de triaje

**¿PRs como superficie de peticiones?: no.** _(Establecer en `yes` si este repositorio trata los PRs externos como solicitudes de funcionalidades; `/triage` lee este indicador)._

Cuando se establece en `yes`, los PRs pasan por las mismas etiquetas y estados que los issues, utilizando los comandos equivalentes de `gh pr`:

- **Leer un PR**: `gh pr view <número>`, luego `gh pr view <número> --comments` (fuera de una TTY, `--comments` imprime solo los comentarios y no el cuerpo), y `gh pr diff <número>` para el diff.
- **Listar PRs externos para triaje**: `gh api --paginate 'repos/{owner}/{repo}/pulls?state=open' --jq '.[] | select(.author_association | IN("OWNER","MEMBER","COLLABORATOR") | not) | {number, title, author: .user.login, author_association, labels: [.labels[].name]}'`.
- **Comentar / etiquetar / cerrar**: `gh pr comment`, `gh pr edit --add-label`/`--remove-label`, `gh pr close`.

GitHub comparte el mismo espacio numérico entre issues y PRs; un número como `#42` puede ser cualquiera de los dos: resuelve primero con `gh pr view 42` y haz fallback a `gh issue view 42`.

## Cuando una habilidad indique "publicar en el gestor de incidencias"

Crea un GitHub Issue en castellano.

## Cuando una habilidad indique "obtener el ticket correspondiente"

Léelo tal como se indica en **Leer un issue** arriba.

## Operaciones de orientación (Wayfinding)

Utilizadas por `/wayfinder`. El **mapa** es un issue individual con tickets **hijos** asociados.

- **Mapa**: un único issue etiquetado con `wayfinder:map`, que contiene Notas / Decisiones-hasta-ahora / Niebla (Fog) en su cuerpo. `gh issue create --label wayfinder:map`.
- **Ticket hijo**: un issue vinculado al mapa como sub-issue de GitHub (ver **Convertir un issue en sub-issue de un padre**). Si los sub-issues no están habilitados, agrega el hijo a una lista de tareas en el cuerpo del mapa y coloca `Part of #<mapa>` al inicio del cuerpo del hijo. Etiquetas: `wayfinder:<tipo>` (`research`/`prototype`/`grilling`/`task`). Una vez reclamado, se asigna al desarrollador responsable.
- **Bloqueos**: ver sección **Bloqueos** en Convenciones.
- **Consulta de frontera**: lista los hijos abiertos del mapa (`gh issue list --state open`, acotado a los sub-issues / lista de tareas del mapa), descarta cualquiera que tenga un bloqueador abierto (ver **Contar bloqueadores abiertos** o un issue abierto en la línea `Blocked by`) o un asignado; el primero en orden dentro del mapa gana.
- **Reclamar**: `gh issue edit <n> --add-assignee @me`, la primera operación de escritura de la sesión.
- **Resolver**: `gh issue comment <n> --body "<respuesta>"`, luego `gh issue close <n>`, y finalmente añade un puntero de contexto (resumen + enlace) a las Decisiones-hasta-ahora del mapa.
