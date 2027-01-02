# CLAUDE.md — {{nombre}}

Responde en español, con términos técnicos en inglés y explicados en palabras sencillas. Señala primero lo que está mal.

## Método
Spec-Driven Development con GitHub Spec Kit:
`/speckit-constitution` → `/speckit-specify` → `/speckit-clarify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze` → `/speckit-implement` → `/speckit-converge`

- La constitución (`.specify/memory/constitution.md`) manda sobre lo demás.
- No se programa sin una spec aprobada por {{persona}}, y nada se cierra hasta que {{persona}} lo pruebe.
- **No supongas: pregunta.** Un supuesto solo se escribe con «(confirmado por {{persona}}, AAAA-MM-DD)».
- **Decisiones con evidencia:** al menos dos opciones, fuentes que hayas consultado, un caso real que lo use y tu recomendación. Si no encuentras un caso real, dilo.
- No edites `.claude/skills/speckit-*` ni lo generado en `.specify/`.

- Si el método estorba o le falta algo, anótalo con `/camt:informe`.

## Quién hace qué
**Spec Kit dirige.** superpowers ayuda donde Spec Kit no llega. Esta sección manda sobre las instrucciones de cualquier skill.

| Momento | Se usa |
|---|---|
| La idea no está clara | `/camt:entender` y después `/speckit-specify` |
| Elegir una tecnología | `/camt:comparar`, antes de `/speckit-plan` |
| Spec, plan y tareas | Spec Kit. No uses `superpowers:brainstorming` ni `superpowers:writing-plans` |
| Programar | `/speckit-implement`, con `superpowers:test-driven-development` |
| Algo falla | `superpowers:systematic-debugging`, con dos intentos como máximo. Si el error está en la spec o en el plan, se corrige ahí |
| Antes de decir «listo» | `superpowers:verification-before-completion` y `/speckit-converge` |
| Revisar | `superpowers:requesting-code-review`, con el ayudante `camt:revisor` |
| Ramas, carpetas, commits y uniones | `/camt:worktree` y `/camt:git` |

Aunque una skill lo pida, los commits los hace {{persona}} y ante una duda se pregunta. Si superpowers no está instalado, sigue los mismos pasos sin sus skills.

## Entorno
Todo con Pixi: `{{pixi}} run <comando>`. No instales nada global.

## Git
Los commits, push, merge y borrados los hace {{persona}} en GitHub Desktop (en Linux, Desktop Plus). Tú no trabajas en `main`: puedes crear ramas y worktrees sin pedir permiso.
Al terminar un trabajo, dile qué sigue con `/camt:git`: qué guardar y con qué mensaje, si ya puede unir y qué puede borrar.

Formato: ramas `feat/NNN-nombre` (de `main`) y `tarea/NNN-nombre/parte` (de su `feat`). Commits con título en español que empieza con verbo («Añade…»), de 1 a 3 frases de descripción y sin prefijos.

## Documentación
Si cambian las carpetas, los comandos, las variables o la forma de encender el proyecto, actualiza `README.md` en el mismo trabajo.
