---
name: git
description: Dice qué toca hacer en git en cada momento (commit, push, pull o merge) y qué ramas y worktrees ya se pueden borrar. Úsala cuando la persona pregunte qué sigue, si ya puede unir o borrar algo, cómo guardar su trabajo, qué título, mensaje o descripción ponerle a un commit, o al terminar una tarea o una spec.
---

# Qué hacer ahora en git

1. Ejecuta `git fetch --prune` para conocer el estado real de GitHub. Si falla, es normal: la terminal no tiene la sesión de GitHub Desktop. Pide a la persona que pulse **Fetch origin** en su aplicación y espera; no recomiendes merge ni borrar con datos viejos.
2. Ejecuta:

   ```bash
   /usr/bin/python3 "${CLAUDE_PLUGIN_ROOT}/camt/pasos.py"
   ```

3. Di primero en qué rama está y a dónde vuelve. Después **un solo paso**: el siguiente. Si pregunta por todas las ramas, resúmelas en una tabla con qué hacer y si puede borrar la carpeta y la rama.

## Formato de los commits

- **Título:** en español, empieza con un verbo en tercera persona («Añade», «Corrige», «Cambia», «Quita») y dice qué cambia. Sin prefijos como `feat:` o `fix:` y sin punto final.
- **Descripción:** de 1 a 3 frases con qué cambió y por qué.
- **Un commit por tema.** Si el proyecto ya usa otro formato en su historial o en su `CONTRIBUTING.md`, sigue ese.

```text
Añade el inicio de sesión

Los empleados entran con correo y contraseña. Todavía no se puede recuperar la contraseña.
```

## Ramas

| Rama | Sale de y vuelve a |
|---|---|
| `feat/NNN-nombre` | `main` |
| `tarea/NNN-nombre/parte` | `feat/NNN-nombre`, con merge en la aplicación |

El programa del paso 2 ya sabe de dónde salió cada una: sigue lo que diga. Si dice Pull Request, da los pasos del Pull Request.

## Cómo explicarlo

- **Commit:** propón los archivos que van juntos y el mensaje con el formato de abajo, listo para copiar. Si hay cambios de dos temas, propón dos commits.
- **Push:** después de cada commit que quiera conservar, y siempre antes de borrar algo.
- **Merge:** solo cuando las tareas estén terminadas, las pruebas pasen y la persona lo haya probado. Pregúntale si ya lo probó.
- **Borrar:** en este orden: merge, push de `main`, carpeta y rama. Nunca digas que se puede borrar si el programa dice que no, ni si avisa de que la carpeta es de otra rama.

No le des órdenes de git para la terminal: los pasos van en su aplicación.

Explica cada palabra la primera vez que salga, en una frase. Da los pasos con los nombres de los botones de su aplicación:

| Sistema | Aplicación |
|---|---|
| Windows y macOS | GitHub Desktop 3.6 o superior, que ya maneja worktrees |
| Linux (Arch) | Desktop Plus: `yay -S desktop-plus-bin` |

Si no sabes cómo se llama un botón en su versión, dilo y describe la acción.

## Límites

- Los commits, push, merge y borrados los hace la persona. Tú sí puedes crear ramas y worktrees.
- El programa sabe si una rama ya está unida, no si funciona bien.
