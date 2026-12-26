---
name: modelo
description: Elige el modelo de Claude adecuado para una tarea y reparte el trabajo entre ayudantes para gastar menos. Úsala cuando la persona pregunte qué modelo usar, quiera optimizar el consumo, o antes de repartir una implementación entre ayudantes.
---

# Elegir el modelo

```text
¿Es buscar, listar o resumir, sin decidir nada?
├─ Sí → Haiku
└─ No → ¿Está definido qué hacer y cómo comprobarlo?
        ├─ Sí → ¿Toca seguridad, pagos, datos personales o muchos archivos?
        │       ├─ No → Sonnet
        │       └─ Sí → Opus
        └─ No (hay que decidir, diseñar o encontrar una causa) → Opus
                └─ ¿No lo resolvió? → Opus con más esfuerzo, en una sesión nueva y con el problema dividido en partes
```

| Etapa | Modelo |
|---|---|
| constitution, specify, clarify, plan, analyze, converge | Opus |
| checklist, tasks, implement | Sonnet; Opus si la tarea es delicada |

Los precios y usos de cada modelo son de Anthropic: [cómo elegir](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) y [comparación](https://platform.claude.com/docs/en/models/overview). Consultado el 2026-12-25. El reparto por etapas es una recomendación de este método, no de Anthropic. Si la persona pregunta por precios o modelos nuevos, vuelve a consultar esas páginas.

## Cómo aplicarlo

- **El modelo de la sesión lo cambia la persona** en el selector. Tú no puedes: recomienda y explica por qué en una línea.
- **Este método usa solo Haiku, Sonnet y Opus.** No recomiendes otros.
- **Antes de cambiar de modelo, sube o baja el esfuerzo.** Anthropic dice que ajustarlo suele funcionar mejor.
- **Conviene cambiar entre etapas y en una sesión nueva.** La spec, el plan y las tareas están en archivos, así que no se pierde nada.
- **Los ayudantes ya traen su modelo:** `camt:explorador` (Haiku), `camt:implementador` (Sonnet) y `camt:revisor` (Opus). Cada uno empieza sin conocer la conversación, así que úsalos en tareas que compensen explicar. Lo pequeño hazlo tú.
