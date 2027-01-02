# Cómo se desarrolla CAMT Method

**Kanban** ordena el trabajo, **EDD** (*Eval-Driven Development*: primero la evaluación, después el cambio) dice si funciona, y **GitHub Flow** lleva cada cambio en su rama. El porqué está en [docs/decisiones/0001-kanban-edd.md](docs/decisiones/0001-kanban-edd.md).

Spec Kit y Spec-Driven Development son lo que CAMT ofrece a otros proyectos. Aquí no se usan.

## El board

```mermaid
flowchart LR
  B[Backlog] --> D[Definido] --> E["En curso (máx. 2)"] --> V[En verificación] --> H[Hecho]
```

| Columna | Qué hay | Cómo se sale |
|---|---|---|
| Backlog | Ideas y problemas anotados | El issue está completo |
| Definido | Issue completo: problema, comportamiento esperado y qué **no** debe hacer | Hay un hueco en «En curso» |
| En curso | Rama creada, test o eval fallando y el cambio | El PR está abierto |
| En verificación | PR abierto: CI y prueba a mano | Todo en verde y unido |
| Hecho | Unido a `main` | — |

GitHub solo resalta la columna cuando se pasa del límite; respetarlo es cosa de quien trabaja. Si «En verificación» se acumula, se termina eso antes de empezar algo.

## Según el tamaño

| Cambio | Qué se hace |
|---|---|
| Typo o README | Rama y PR |
| Bug | Test o eval que lo reproduzca, y corrección |
| Skill, agent o hook | Flujo completo |
| Rediseño | Flujo completo más un ADR |

Un **ADR** (*Architecture Decision Record*) es una nota corta en `docs/decisiones/NNNN-titulo.md`. Solo para decisiones caras de revertir. El diseño y la arquitectura siguen en [docs/diseno.md](docs/diseno.md).

## Flujo completo

1. **Issue** con la plantilla. Pasa a «Definido».
2. **Rama** desde `main` actualizado. Pasa a «En curso».
3. **Test o eval primero**, y comprobar que falla.
   - Cambio en `camt/` o `hooks/`: test en `tests/`.
   - Cambio en `skills/` o `agents/`: eval en `evals/`.
4. **Cambio mínimo** hasta que pase.
5. **Documentación y CHANGELOG.**
6. **PR.** Pasa a «En verificación».
7. **Prueba a mano** de la rama en un proyecto real: `claude --plugin-dir RUTA_DEL_REPO`.
8. **Merge** en la página del PR. Pasa a «Hecho».

**Listo para empezar** (antes de «En curso»): issue completo y un hueco en el límite.

**Hecho:** `claude plugin validate .` pasa, los tests y evals afectados pasan, la documentación y el CHANGELOG están al día, y el PR está unido.

## Tests y evals

```bash
python3 -m unittest discover -s tests -t .
```

```bash
claude plugin validate .
```

Se necesita git 2.38 o superior. `validate` avisa de que no hay `version` (es a propósito: cada commit de `main` es una versión) y de que el `CLAUDE.md` de la raíz no se carga como contexto del plugin (es solo para desarrollar). No uses `--strict`.

**Los evals gastan el límite de uso de tu plan.** No corren en hooks ni en CI. Se ejecutan a mano antes de unir un cambio en un skill o agent:

```bash
claude plugin eval . --case 'entender-*' --model claude-sonnet-5-6 --max-cost-usd 3
```

Para iterar más barato, añade `--runs 1 --ablation none`. Cada caso está en `evals/NOMBRE/`, con `prompt.md` y sus `graders/`. Cada skill necesita también un caso donde **no** debe activarse. [Documentación oficial](https://code.claude.com/docs/en/plugin-evals).

## CHANGELOG

Cada commit de `main` llega a quienes instalaron el plugin. Todo PR que cambie `skills/`, `agents/`, `hooks/` o `camt/` añade su versión arriba de [CHANGELOG.md](CHANGELOG.md), con el formato de siempre: `## X.Y.Z — AAAA-MM-DD`. Sube `Y` si es algo nuevo y `Z` si es una corrección. Los cambios solo de proceso o documentación no llevan entrada.

Con dos PR abiertos, el segundo tendrá un choque al principio del archivo: se conservan las dos entradas y se ajusta el número.

## Comprobaciones automáticas (CI)

Corren en cada PR, sin credenciales y sin gastar uso: [.github/workflows/ci.yml](.github/workflows/ci.yml).

| Check | Falla si |
|---|---|
| `tests (ubuntu-latest)` y `tests (macos-latest)` | Falla un test |
| `validate` | `claude plugin validate .` falla |
| `changelog` | Cambia el plugin sin cambiar `CHANGELOG.md` |
| `evals` | Cambian `skills/` o `agents/` sin cambiar `evals/`, y el PR no lleva `Excepción evals: motivo` |
| `config-camt` | `.camt/config.json` falta, tiene un modo inválido o apaga `git` o `principal` |

CI no sabe si un eval falló antes de tu cambio: eso lo declaras en el PR. En macOS prueba el código de Python, no los hooks dentro de Claude Code.

## Protecciones

CAMT está activado en este repositorio (`.camt/config.json`). Sus hooks evitan descuidos, **no son una barrera**: solo vigilan las herramientas de Claude Code (no, por ejemplo, las que trabajan sobre una carpeta conectada desde la app de Claude), y corre la versión instalada, no la de tu rama.

La barrera real es un **ruleset** de GitHub. Se configura una vez, después de que CI haya corrido al menos una vez para que sus checks aparezcan en la lista:

1. En el repositorio: **Settings** → **Rules** → **Rulesets** → **New ruleset** → **New branch ruleset**.
2. Ponle nombre, **Enforcement status: Active** y, en **Target branches**, **Include default branch**.
3. Marca **Require a pull request before merging**, con **0** aprobaciones.
4. Marca **Require status checks to pass** y añade los seis checks de la tabla.
5. Guarda con **Create**.

## Git, en GitHub Desktop o Desktop Plus

1. **Fetch origin**, cambia a `main` y **Pull**.
2. **Current Branch** → **New Branch**.
3. Haz los cambios. Revisa los archivos en **Changes**, escribe el mensaje y **Commit**.
4. **Publish branch** (o **Push origin**).
5. **Create Pull Request**: se abre github.com. Completa la plantilla.
6. Con los checks en verde, **Squash and merge** en la página del PR. No unas `main` desde la aplicación.
7. Vuelve a la aplicación: cambia a `main`, **Fetch origin**, **Pull** y borra la rama.

`.camt/config.json` tiene `"pr": true`, así que CAMT aconseja el Pull Request. Las versiones instaladas anteriores a 0.8.0 todavía sugieren unir desde la aplicación: ignóralo.
