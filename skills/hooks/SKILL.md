---
name: hooks
description: Revisa los hooks que ya tiene un proyecto, encuentra los rotos, repetidos o desactualizados, los compara con los de CAMT y enseña hooks nuevos poco a poco. Úsala antes de activar CAMT en un repositorio existente, después de actualizar el plugin, o cuando la persona pregunte por sus hooks o quiera aprender otros.
---

# Revisar y aprender hooks

## 1. Revisar

```bash
/usr/bin/python3 "${CLAUDE_PLUGIN_ROOT}/camt/inventario.py"
```

| Estado | Qué hacer |
|---|---|
| `ROTO` | Averigua por qué y propón el arreglo |
| `SIN CONECTAR` | Git no lo ejecuta en este equipo. Explica cómo conectarlo |
| `REPETIDO` | Lee los dos y compáralos. Di qué hace el propio que el de CAMT no hace |
| `COMPARAR` | El archivo actúa en varios momentos y solo una parte se parece a CAMT. Lee cada parte por separado; no lo retires entero |
| `PROPIO` | Se queda. Di en una línea para qué sirve |
| `NUEVO` | CAMT lo trae y el proyecto no ha decidido. Explícalo y pregunta |

Presenta una tabla con tu recomendación para cada uno: conservar, actualizar, reemplazar o encender.

## 2. Actualizar, con permiso

- **Ve de uno en uno.** Explica el cambio, espera el sí y compruébalo antes de seguir.
- **Reemplazar un repetido:** solo si el de CAMT cubre todo lo que hace el propio. Si el propio hace algo más, consérvalo o deja solo esa parte. Primero enciende el de CAMT y prueba que actúa; después retira el propio de `.claude/settings.json`, su archivo y sus pruebas.
- **Nunca dejes los dos encendidos** ni el proyecto sin ninguno.
- **Encender o apagar uno de CAMT:** añade `poner HOOK MODO` a la orden de arriba. El modo es `bloquea`, `avisa` o `apagado`.
- **Después de activar CAMT,** ejecuta las revisiones propias del proyecto, como su pre-commit o sus pruebas de documentación: pueden pedir que se describa la carpeta `.camt/`.
- **Si usa Spec Kit y superpowers,** comprueba que `CLAUDE.md` diga cuál dirige. Si no lo dice, propón copiar la sección «Quién hace qué» de [la plantilla](${CLAUDE_PLUGIN_ROOT}/plantillas/CLAUDE.md).
- No toques los hooks marcados «tu equipo» salvo que la persona lo pida.

## 3. Aprender uno nuevo

Enseña **un solo hook por vez**, cuando la persona quiera:

1. Consulta la [documentación de hooks](https://code.claude.com/docs/en/hooks) y las [novedades](https://code.claude.com/docs/en/changelog). No respondas de memoria.
2. Elige uno que resuelva un problema visto en este proyecto. Prefiere algo que ya se use en un proyecto real y enlázalo.
3. Explícalo en cuatro líneas: cuándo actúa, qué haría aquí, un ejemplo y qué molestia puede causar.
4. Pregunta si lo prueba. Si acepta, empieza en modo `avisa`.

Si un hook `PROPIO` serviría en otros proyectos, propón llevarlo al repositorio de CAMT Method.
