---
name: iniciar
description: Inicia un proyecto con CAMT Method (Pixi, Spec-Driven Development con Spec Kit y hooks). Úsala cuando la persona diga que va a iniciar, empezar o crear un proyecto, una web, una app, un programa o un repositorio nuevo, o quiera pasar uno existente a este método. Úsala antes de escribir código o proponer tecnologías.
---

# Iniciar un proyecto con CAMT Method

Pixi, Spec-Driven Development y los hooks ya están decididos: no los vuelvas a preguntar.

## Pasos

0. **¿Ya existe el proyecto?** Si la carpeta tiene código, usa primero la skill `camt:hooks` para revisar los hooks que ya tiene.
1. **Entiende la idea.** Pregunta, de una en una, solo lo que falte: qué problema resuelve y para quién, si es web, escritorio, dotfiles u otro, y en qué carpeta va. No hables de tecnologías todavía.
2. **Confirma** en pocas líneas la carpeta, el nombre y el tipo. Avisa que descargará Pixi y Spec Kit dentro del proyecto. Espera su sí.
3. **Prepara la carpeta.** Desde ella, ejecuta con un tiempo límite de 10 minutos:

   ```bash
   /usr/bin/python3 "${CLAUDE_PLUGIN_ROOT}/camt/iniciar.py" --tipo web --nombre "NOMBRE" --persona "PERSONA"
   ```

   `PERSONA` es el nombre de quien aprueba. No reemplaza archivos que ya existan; di cuáles respetó. Si el proyecto ya usa Pixi, no crea otro: añade Spec Kit al suyo, con permiso.
4. **Primer commit.** Pide a la persona que lo haga en GitHub Desktop (en Arch Linux, Desktop Plus: `yay -S desktop-plus-bin`) y que publique el repositorio como privado, salvo que quiera otra cosa.
5. **Constitución.** Usa `/speckit-constitution` con [los principios base](${CLAUDE_PLUGIN_ROOT}/plantillas/constitucion-base.md) y pregunta qué reglas propias necesita el proyecto. Si las órdenes `/speckit-…` no aparecen, pide abrir una sesión nueva en esa carpeta.
   Después ejecuta las revisiones propias del proyecto, si tiene: pueden pedir que se describa `.camt/`.
6. **Primera spec.** Si la idea es larga o ambigua, usa antes la skill `camt:entender`. Sigue con `/speckit-specify`. Las tecnologías se deciden en `/speckit-plan`, con la skill `camt:comparar`: al menos dos opciones, fuentes consultadas, un caso real y tu recomendación.
7. Si algo del método estorba o falta, anótalo con la skill `camt:informe`.
8. Completa el `README.md` conforme se decidan las cosas. No inventes lo pendiente.

## Hooks que quedan activos

| Hook | Qué hace |
|---|---|
| `carpeta` | Evita que Claude escriba en la carpeta de otra rama |
| `principal` | Claude trabaja en su propia rama. En un proyecto sin commits todavía no actúa |
| `git` | Commits, uniones y envíos los hace la persona |
| `supuestos` | Rechaza supuestos sin confirmar en las specs |
| `respuestas` | Claude explica los pasos de git en la aplicación, sin órdenes de terminal |
| `metodo` | Spec Kit dirige; superpowers solo ayuda a depurar, probar y revisar |
| `modelo` | Recomienda un modelo en cada etapa |
| `pasos` | Dice cuándo hacer commit, push o merge |

Se cambian en `.camt/config.json`: `bloquea`, `avisa` o `apagado`. No digas que hay otros: la aprobación de specs, las claves, las pruebas y el README todavía dependen de seguir las reglas de `CLAUDE.md`.
