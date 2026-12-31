# 0001. Desarrollar CAMT con Kanban y EDD

**Fecha:** 2026-12-31 · **Estado:** aceptada

## Contexto

CAMT es un plugin pequeño, mantenido por una persona. Cambia en piezas pequeñas que salen del uso real, y buena parte depende de cómo reacciona Claude a un texto, que no siempre es igual. Además, cada commit de `main` llega a quienes lo instalaron.

## Decisión

- **Kanban** en GitHub Projects, con dos tarjetas en curso como máximo.
- **EDD**: en skills y agents, primero el eval que falla; en código y hooks, primero el test.
- **GitHub Flow**: una rama y un PR por cambio.

El flujo está en [CONTRIBUTING.md](../../CONTRIBUTING.md).

## Opciones que se descartaron

| Opción | A favor | Por qué no |
|---|---|---|
| Spec-Driven Development (Spec Kit) | Obliga a decidir antes de programar | Demasiado documento para cambios pequeños. Una spec no comprueba cómo reacciona Claude. CAMT lo sigue ofreciendo a otros proyectos |
| Scrum | Ritmo fijo y revisiones | Define tres responsabilidades y cuatro eventos para un equipo, y su [guía](https://scrumguides.org/scrum-guide.html) dice que usar solo partes ya no es Scrum |
| Solo Kanban | Mínimo | Ordena, pero no dice si el plugin funciona |
| Solo TDD | Gratis y repetible | Sirve para el código, no para saber si Claude usa bien un skill |

## Consecuencias

- Los evals gastan uso: se ejecutan a mano, no en CI.
- CI solo ve que `evals/` cambió, no que el eval falló antes.
- El límite de «En curso» no lo impone GitHub.

## Fuentes

- [Anthropic: Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Claude Code: Test plugins with evals](https://code.claude.com/docs/en/plugin-evals)
- [Kanban Guide](https://kanbanguides.org/english/)
- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)
- [Birgitta Böckeler: herramientas de SDD](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html), sobre lo pesado que resulta en trabajos pequeños
