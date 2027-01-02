---
name: worktree
description: Crea, lista o revisa carpetas de trabajo (git worktrees) para avanzar en dos ramas o specs a la vez. Úsala cuando la persona quiera hacer dos cosas distintas en el mismo repositorio, pida un worktree, o empiece un trabajo nuevo con otro a medias en la misma rama. También cuando tú necesites una rama aparte para trabajar o probar algo.
---

# Trabajar en dos ramas a la vez

Todo se hace con este programa, desde la carpeta del proyecto. Prefiérelo a `git worktree add`, porque además copia `.env`, reparte puertos y evita números de spec repetidos:

```bash
/usr/bin/python3 "${CLAUDE_PLUGIN_ROOT}/camt/worktrees.py" lista
```

| Orden | Qué hace |
|---|---|
| `activar` | Crea `.camt/config.json`, que enciende los hooks en el proyecto |
| `lista` | Muestra las carpetas, sus ramas, cambios y puertos |
| `crear NOMBRE` | Crea la rama y su carpeta. Si la rama ya existe, la usa |
| `crear NOMBRE --claude` | Lo mismo, en `.claude/worktrees/`, donde tú puedes entrar sin pedir permiso |
| `crear NOMBRE --desde RAMA` | La rama sale de `RAMA` y vuelve a ella |
| `revisar NOMBRE` | Dice qué se perdería al borrar la carpeta. No borra |

## Pasos

1. Ejecuta `lista`. Si el proyecto no tiene `.camt/config.json`, explica para qué sirve y pregunta antes de ejecutar `activar`.
2. Di si lo recomiendas y por qué. **Sí:** hay trabajo a medias y el nuevo es distinto. **No:** los dos trabajos tocan los mismos archivos; en ese caso conviene terminar uno primero.
3. Elige el nombre con el formato. Para algo que vuelve a `main`: `feat/004-lectura-en-voz`. Para una parte de eso, que sale de su `feat` y vuelve a ella: `tarea/004-lectura-en-voz/controles`. Para una prueba tuya: `prueba-buscador`. Si el proyecto nombra las ramas como Spec Kit (`004-lectura-en-voz`), respétalo. La carpeta lleva el mismo nombre con guiones. **No necesitas permiso para crear ramas ni worktrees:** di cuál creaste y para qué.
4. Ejecuta `crear NOMBRE` si la carpeta es para la persona, o `crear NOMBRE --claude` si vas a trabajar tú, y transmite todas las líneas que empiecen por «Atención».
5. Para trabajar tú ahí, entra con la herramienta `EnterWorktree` y la ruta de la carpeta. Si no la tienes, pide a la persona que abra Claude en esa carpeta. Sin entrar, el hook no te deja escribir en ella.
6. Para repartir trabajo independiente, puedes lanzar ayudantes con `isolation: "worktree"`: cada uno recibe su propia carpeta.
7. Al terminar, usa la skill `camt:git` para decir qué sigue: commit, push, merge o borrar.

## Reglas

- Una carpeta, un trabajo: no abras otra rama dentro de un worktree. Si `revisar` o el aviso inicial dicen que una carpeta es de otra rama, díselo a la persona antes de tocarla.
- No edites en la rama principal, aunque el cambio sea pequeño, salvo que la persona escriba «permito main».
- Los commits, uniones y borrados los hace la persona, también en tus ramas. Antes de que borre una carpeta, ejecuta `revisar` y dile el resultado.
- Di siempre en qué rama trabajas y a dónde vuelve.
- La carpeta nueva parte del último commit de su rama de origen: los cambios sin commit no pasan. Avísalo si los hay.
- Los puertos que muestra son los que debe usar cada servidor de esa carpeta. Todavía hay que pasárselos al comando del proyecto; por ejemplo, `SERVER_PORT=8001 scripts/pixi run servidor` si el proyecto lee esa variable.
