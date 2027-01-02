# Cambios

## 0.10.1 — 2026-12-31

- Claude ya no puede escribir «confirmado por ti» por su cuenta. Responde empezando con `confirmo` y entonces lo anota.

## 0.10.0 — 2026-12-31

- `/camt:comparar` (nueva): compara tecnologías que ya se usan en producción, con datos y enlaces buscados en internet, y recomienda una. Tú decides.

## 0.9.0 — 2026-12-31

- `/camt:git` usa un formato de commit: título en español con verbo y de 1 a 3 frases, sin prefijos. Dice primero en qué rama estás.
- `/camt:worktree` usa el formato de ramas por niveles y `--desde`. El programa avisa si el nombre no lo sigue.

## 0.8.2 — 2026-12-31

- `iniciar` en un proyecto que ya usa Pixi ya no manda usar `scripts/pixi`, que no existe.
- Dice «Cambiado» y no «Creado» cuando añade líneas a un `.gitignore` que ya estaba.

## 0.8.1 — 2026-12-31

- El aviso de `pasos` llega también a Claude en tu siguiente pedido, para que te lo diga.
- `modelo` recomienda también cuando la etapa de Spec Kit la lanza Claude.

## 0.8.0 — 2026-12-31

- Nueva opción `"pr": true` en `.camt/config.json`: `pasos` aconseja abrir un Pull Request en lugar de unir en `main` desde la aplicación.

## 0.7.0 — 2026-12-31

- Ramas por niveles: `feat/NNN-nombre` sale de `main` y vuelve a `main`; `tarea/NNN-nombre/parte` sale de su `feat` y vuelve a ella.
- `worktrees.py crear` anota de qué rama salió cada una, y acepta `--desde RAMA`.
- `pasos` aconseja unir en la rama de origen y no deja unir ni borrar una `feat` con tareas pendientes.
- Fuera de `main`, Claude recibe en cada pedido en qué rama está y a dónde vuelve.

## 0.6.4 — 2026-12-31

- Con git anterior a 2.38, `pasos` ya no aconseja unir a ciegas: dice que no pudo comprobar los choques.

## 0.6.3 — 2026-12-31

- El hook `git` ya no se salta con `git fetch . rama:main`, ni con `git push` dentro de `if`, `while`, `timeout`, `nice`, `xargs`, `find -exec`, backticks o `$(…)`.

## 0.6.2 — 2026-12-31

- Claude ya no puede apagar ni debilitar los hooks: ni editando `.camt/config.json`, ni desde la terminal. Solo tú, o escribiendo `permito hooks` en tu pedido.
- Un `.camt/config.json` roto ya no apaga los hooks: actúan como en un proyecto recién activado y avisan.

## 0.6.1 — 2026-12-31

- Un modo mal escrito en `.camt/config.json` ahora cuenta como `bloquea` y se avisa para corregirlo. Antes dejaba pasar `git commit`.
- Un hook que falla por dentro ya no desactiva los demás.

## 0.6.0 — 2026-12-26

- `/camt:entender`: analiza un pedido antes de la spec, con sus contradicciones y huecos.
- Hook `metodo`: Spec Kit dirige y superpowers ayuda a depurar, probar y revisar. Evita las seis skills que repetirían el trabajo.
- `/camt:informe`: los hooks anotan solos sus bloqueos, avisos y fallos, y el informe los resume para mejorar el método.
- En los repositorios que no usan CAMT ya no se crea ninguna carpeta dentro de `.git`.

## 0.5.0 — 2026-12-25

Mejoras a partir del uso en proyectos reales.

- **Worktrees:** avisa si una carpeta tiene abierta la rama de otro trabajo, no propone borrarla y no deja que Claude cambie su rama.
- **Ramas sin configuración:** usan la de la rama principal, así que también quedan protegidas.
- **`pasos`:** ya no dice «Está al día» si no consta una consulta reciente a GitHub, y no repite el mismo aviso en otra sesión.
- **`respuestas` (nuevo):** Claude explica los pasos de git en tu aplicación, sin órdenes de terminal.
- **`supuestos`:** revisa también al terminar, lo escrito desde la terminal y los documentos que elijas.
- Los bloqueos aclaran que no se ejecutó nada de la orden.
- `/camt:hooks` muestra la versión y distingue los hooks que actúan en varios momentos.
- `/camt:iniciar` no crea otro Pixi si el proyecto ya lo usa.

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
