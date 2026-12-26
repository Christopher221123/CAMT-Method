# Cambios

## 0.4.1 — 2026-12-25

- `permito main` ya funciona cuando CAMT se activa en ese mismo pedido.
- El README explica cómo instalar el plugin en la cuenta de Claude, para todos los equipos.

## 0.4.0 — 2026-12-25

- Hook `principal`: Claude trabaja en su propia rama y no en `main`. Se permite en un pedido con `permito main`.
- El hook `git` pasa a una lista de lo permitido: consultar y crear ramas o worktrees. También bloquea `gh repo delete`, `gh api` con cambios y similares.
- `/camt:modelo` reparte el trabajo solo entre Haiku, Sonnet y Opus.
- El plugin ya no lleva número de versión: instalado desde GitHub, cada push a `main` es una actualización.

## 0.3.0 — 2026-12-25

- El plugin pasa a llamarse **CAMT Method**. Las órdenes siguen empezando con `/camt:`.
- `/camt:hooks`: revisa los hooks de un proyecto existente, evita duplicarlos y enseña nuevos.
- `/camt:git` y el hook `pasos`: cuándo hacer commit, push o merge, y qué se puede borrar.
- Claude puede crear ramas y worktrees sin pedir permiso, y sus ayudantes pueden trabajar en los suyos.
- En Arch Linux se recomienda Desktop Plus.

## 0.2.0 — 2026-12-25

- `/camt:iniciar`: proyectos con Pixi, Spec Kit y hooks.
- Hooks `git`, `supuestos` y `modelo`, y tres ayudantes con su modelo.

## 0.1.0 — 2026-12-25

- `/camt:worktree` y el hook `carpeta`.
