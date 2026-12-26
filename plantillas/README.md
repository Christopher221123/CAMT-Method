<div align="center">

# {{nombre}}

**Pendiente: una frase que diga qué es y para quién.**

</div>

> **Estado: en preparación.** Todavía no hay una spec aprobada.

## Tabla de contenidos

1. [Puesta en marcha](#puesta-en-marcha)
2. [Estructura del repositorio](#estructura-del-repositorio)
3. [Pruebas](#pruebas)
4. [Cómo se desarrolla](#cómo-se-desarrolla)
5. [Limitaciones conocidas](#limitaciones-conocidas)
6. [Licencia](#licencia)

## Puesta en marcha

Las herramientas se instalan dentro de esta carpeta con Pixi, nada global:

```bash
scripts/pixi install
```

Para verlas en una ventana:

```bash
scripts/pixi-gui
```

## Estructura del repositorio

```text
.
├── .camt/       # hooks activos en este proyecto
├── .specify/    # principios y plantillas de Spec Kit
├── specs/       # qué se construye, su plan y sus tareas
└── scripts/     # pixi del proyecto
```

## Pruebas

Pendiente: se definen en el plan de la primera spec.

## Cómo se desarrolla

Con Spec-Driven Development y [GitHub Spec Kit](https://github.com/github/spec-kit): primero se escribe qué se necesita y por qué; después se planifica y se programa.

```mermaid
flowchart LR
  C[constitution] --> S[specify] --> L[clarify] --> P[plan] --> T[tasks] --> A[analyze] --> I[implement] --> V[converge]
  V -- "faltan tareas" --> I
```

## Limitaciones conocidas

Pendiente.

## Licencia

Pendiente de decidir.
