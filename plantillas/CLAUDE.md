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

## Entorno
Todo con Pixi: `scripts/pixi run <comando>`. No instales nada global.

## Git
Los commits, push, merge y borrados los hace {{persona}} en GitHub Desktop (en Linux, Desktop Plus). Tú no trabajas en `main`: puedes crear ramas y worktrees sin pedir permiso.
Al terminar un trabajo, dile qué sigue con `/camt:git`: qué guardar y con qué mensaje, si ya puede unir y qué puede borrar.

## Documentación
Si cambian las carpetas, los comandos, las variables o la forma de encender el proyecto, actualiza `README.md` en el mismo trabajo.
