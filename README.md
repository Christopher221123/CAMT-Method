<div align="center">

# CAMT Method

**Un plugin de Claude Code para iniciar proyectos con orden y mantenerlos así**

![Claude Code: plugin](https://img.shields.io/badge/Claude_Code-plugin-B5532A)
![Entorno: Pixi](https://img.shields.io/badge/entorno-Pixi-0A3A8C)
![Método: Spec-Driven Development](https://img.shields.io/badge/m%C3%A9todo-Spec--Driven_Development-0B5D2A)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3B6C99)

</div>

---

CAMT Method reúne en un solo plugin una forma de trabajar: **Pixi** para que las herramientas vivan dentro de cada proyecto, **Spec-Driven Development** para decidir antes de programar, y **hooks** para que las reglas se cumplan solas.

Un *hook* es un programa corto que se ejecuta en un momento concreto, por ejemplo antes de que Claude edite un archivo. Una regla escrita se puede olvidar; un hook no.

> **Estado: en desarrollo.** Probado en Linux. Falta probarlo en macOS; Windows todavía no está soportado. Los hooks que faltan están en la [hoja de ruta](#hoja-de-ruta).

---

## Tabla de contenidos

1. [Cómo funciona](#cómo-funciona)
2. [Instalación](#instalación)
3. [Órdenes](#órdenes)
4. [Hooks](#hooks)
5. [Spec Kit y superpowers](#spec-kit-y-superpowers)
6. [Iniciar un proyecto](#iniciar-un-proyecto)
7. [Usarlo en un proyecto que ya existe](#usarlo-en-un-proyecto-que-ya-existe)
8. [Ramas y worktrees](#ramas-y-worktrees)
9. [Qué hacer en git y cuándo](#qué-hacer-en-git-y-cuándo)
10. [Elegir el modelo](#elegir-el-modelo)
11. [Configuración](#configuración)
12. [Estructura del repositorio](#estructura-del-repositorio)
13. [Pruebas](#pruebas)
14. [Actualizar el plugin](#actualizar-el-plugin)
15. [Hoja de ruta](#hoja-de-ruta)
16. [Limitaciones conocidas](#limitaciones-conocidas)
17. [Licencia](#licencia)

---

## Cómo funciona

```mermaid
flowchart LR
  I["Vamos a iniciar<br/>un proyecto"] --> P[Pixi, Spec Kit<br/>y hooks]
  P --> C[constitution] --> S[specify] --> L[plan y tasks] --> D[implement]
  D --> G{"¿Qué sigue?"}
  G --> M[commit, push<br/>y merge]
  M --> B[borrar rama<br/>y worktree]
```

Los hooks acompañan todo el recorrido. Claude propone y programa; las decisiones, los commits y las uniones son de la persona.

## Instalación

**Requisitos:** Claude Code, git 2.38 o superior y Python 3.9 o superior en `/usr/bin/python3`. En macOS vienen con las herramientas de Xcode.

**En tu cuenta de Claude (recomendado).** Se instala una vez y llega a Claude Code en todos los equipos donde uses esa cuenta:

1. En [claude.ai/plugins](https://claude.ai/plugins), elige **Add** → **Add marketplace** → **Add from a repository**.
2. Pega `https://github.com/Christopher221123/CAMT-Method` y activa **Sync automatically** si aparece.
3. Busca **CAMT Method** en el catálogo `camt` y pulsa **Install**. Añadir el catálogo no instala el plugin.
4. Abre una sesión nueva de Claude Code y escribe `/camt`: deben salir las órdenes.

**Solo en un equipo, desde la terminal:**

```bash
claude plugin marketplace add Christopher221123/CAMT-Method
```

```bash
claude plugin install camt@camt
```

La actualización automática viene apagada: se enciende en `claude`, con `/plugin` → **Marketplaces** → `camt`.

Usa **una sola** forma. Si están las dos, Claude Code carga la del equipo, que puede quedarse atrasada.

Instalar no es activar: en cada proyecto se enciende una vez con `/camt:iniciar`, o con `/camt:hooks` si ya tenía hooks.

**Aplicación para git**

| Sistema | Aplicación |
|---|---|
| Windows y macOS | [GitHub Desktop](https://desktop.github.com) 3.6 o superior, que ya maneja worktrees |
| Arch Linux y derivadas | [Desktop Plus](https://github.com/desktop-plus/desktop-plus), una versión de GitHub Desktop con más funciones |

```bash
yay -S desktop-plus-bin
```

## Órdenes

| Orden | Para qué sirve |
|---|---|
| `/camt:iniciar` | Prepara un proyecto. También se activa al decir «vamos a iniciar un proyecto» |
| `/camt:hooks` | Revisa los hooks que ya existen, los actualiza y enseña nuevos |
| `/camt:entender` | Analiza un pedido: contradicciones, huecos y preguntas antes de la spec |
| `/camt:comparar` | Compara tecnologías en producción con fuentes de internet y recomienda una |
| `/camt:worktree` | Abre otra rama en su propia carpeta |
| `/camt:git` | Dice cuándo hacer commit, push o merge, y qué se puede borrar |
| `/camt:modelo` | Recomienda el modelo de Claude para cada tarea |
| `/camt:informe` | Resume los problemas que hubo al usar CAMT, para mejorarlo |

## Ramas por niveles

| Nivel | Rama | Sale de y vuelve a | Cómo se une |
|---|---|---|---|
| 1 | `main` | — | — |
| 2 | `feat/005-acceso` | `main` | Pull Request o merge |
| 3 | `tarea/005-acceso/login` | `feat/005-acceso` | Merge en GitHub Desktop |

Git no permite tener a la vez `feat/005-acceso` y `feat/005-acceso/login`; por eso el tercer nivel empieza por `tarea/`. La carpeta de cada worktree lleva el mismo nombre con guiones: `tarea-005-acceso-login`. CAMT anota de qué rama salió cada una y te dice en cuál estás. Una rama sin ese formato vuelve a `main`, salvo que se cree con `--desde`.

## Hooks

| Hook | Cuándo actúa | Qué hace | Modo inicial |
|---|---|---|---|
| `carpeta` | Al abrir y antes de editar | Ubica la sesión y evita escribir en la carpeta de otra rama | Bloquea |
| `principal` | Antes de editar | Hace que Claude trabaje en su propia rama y no en `main` | Bloquea |
| `git` | Antes de usar la terminal | En git y GitHub, Claude solo consulta y crea ramas o worktrees. Lo demás es de la persona | Bloquea |
| `supuestos` | Al editar una spec y al terminar | Rechaza lo que se dio por hecho sin confirmar. Claude solo anota «confirmado por…» si tu pedido empieza con `confirmo` | Bloquea |
| `respuestas` | Al terminar cada respuesta | Pide a Claude explicar los pasos de git en tu aplicación, sin órdenes de terminal | Bloquea |
| `metodo` | Antes de usar una skill | Spec Kit dirige y superpowers ayuda, sin repetir trabajo | Bloquea |
| `modelo` | Al empezar una etapa de Spec Kit | Recomienda un modelo si conviene cambiar | Avisa |
| `pasos` | Al terminar cada respuesta | Avisa cuando cambia lo que toca hacer en git | Avisa |

Además, una protección que no tiene modo: Claude no puede apagar ni debilitar estos hooks, ni editando `.camt/config.json` ni desde la terminal. Lo cambias tú, o lo permites en un solo pedido si empiezas tu mensaje con `permito hooks`. Si el archivo queda mal escrito, los hooks actúan como en un proyecto recién activado y lo avisan.

En un repositorio que no usa CAMT Method, ningún hook bloquea nada.

**Registro:** los bloqueos, avisos y fallos se anotan en `.git/camt/bitacora.jsonl`. Es solo de tu equipo, no se sube a GitHub y no guarda las órdenes ni el contenido de los archivos.

## Spec Kit y superpowers

[Spec Kit](https://github.com/github/spec-kit) dirige el proyecto. [superpowers](https://github.com/obra/superpowers) es opcional y ayuda donde Spec Kit no llega. Cada momento tiene un solo responsable:

| Momento | Responsable |
|---|---|
| Aclarar la idea | `/camt:entender` |
| Spec, plan, tareas y cierre | Spec Kit |
| Programar con pruebas primero | Spec Kit, con `test-driven-development` de superpowers |
| Encontrar la causa de un error | `systematic-debugging` de superpowers |
| Comprobar antes de decir «listo» | `verification-before-completion` de superpowers |
| Revisar el código | `requesting-code-review` de superpowers, con el ayudante `camt:revisor` |
| Ramas, carpetas y pasos de git | CAMT |

En un proyecto con Spec Kit, el hook `metodo` impide que Claude elija seis skills de superpowers que harían lo mismo por otro camino: `brainstorming`, `writing-plans`, `executing-plans`, `subagent-driven-development`, `using-git-worktrees` y `finishing-a-development-branch`. Sin Spec Kit, superpowers trabaja completo.

## Iniciar un proyecto

Di «vamos a iniciar un proyecto» y Claude:

1. Pregunta la idea, el tipo de proyecto y la carpeta.
2. Instala Pixi y Spec Kit **dentro** del proyecto.
3. Crea el `README.md`, el `CLAUDE.md`, el `.gitignore` y la configuración de los hooks.
4. Sigue con la constitución y la primera spec, antes de escribir código.

Nunca reemplaza un archivo que ya existe.

Para ver las herramientas del proyecto en una ventana:

```bash
scripts/pixi-gui
```

## Usarlo en un proyecto que ya existe

Escribe `/camt:hooks`. Claude revisa los hooks instalados y muestra su estado:

| Estado | Qué significa |
|---|---|
| `ROTO` | Apunta a un archivo que no existe o no se puede ejecutar |
| `SIN CONECTAR` | Es un hook de git que este equipo no está usando |
| `REPETIDO` | Hace lo mismo que uno de CAMT |
| `COMPARAR` | Actúa en varios momentos y solo una parte se parece a CAMT |
| `PROPIO` | Es solo de ese proyecto y se conserva |
| `NUEVO` | CAMT lo trae y falta decidir si se usa |

Al activar CAMT, los repetidos quedan **apagados** en el lado de CAMT hasta compararlos, para que no actúen dos veces. Los cambios se hacen de uno en uno y con permiso.

También sirve para aprender: Claude consulta la documentación actual y propone **un hook nuevo por vez**, con un ejemplo real.

## Ramas y worktrees

Un *worktree* es otra carpeta del mismo repositorio con otra rama abierta. Permite avanzar en dos trabajos sin mezclar archivos.

```text
Mi-Proyecto/                  main             puerto 8000
Mi-Proyecto-worktrees/
├── 004-primer-trabajo/       su propia rama   puerto 8001
└── 005-segundo-trabajo/      su propia rama   puerto 8002
```

- **Claude puede crear ramas y worktrees** cuando los necesite, sin pedir permiso. Los suyos van en `.claude/worktrees/`, dentro del proyecto.
- **Claude no edita en `main`:** si lo intenta, crea su rama y sigue ahí. Para permitirlo en un solo pedido, empieza tu mensaje con `permito main`. Tú puedes editar `main` siempre.
- Copia tu `.env`, reparte puertos y evita repetir el número de una spec.
- **Una carpeta, un trabajo:** avisa si un worktree tiene abierta la rama de otro, y no propone borrarlo.
- Una rama sin configuración de CAMT usa la de `main`.
- Avisa si dos ramas cambian los mismos archivos o usarían la misma base de datos.

**Si ya tienes dos ramas empezadas:**

1. Haz commit de lo pendiente en cada una y deja la carpeta principal en `main`.
2. Activa CAMT en `main`, haz commit y une `main` a las dos ramas.
3. Pide una carpeta para cada rama, con su nombre exacto.

## Qué hacer en git y cuándo

```mermaid
flowchart TD
  A{"¿Hay cambios<br/>sin guardar?"} -- Sí --> B[Commit]
  A -- No --> C{"¿Está todo<br/>en GitHub?"}
  C -- No --> D[Push]
  C -- Sí --> E{"¿Tareas terminadas,<br/>sin choques y probado?"}
  E -- No --> F[Seguir en la rama]
  E -- Sí --> G[Merge en main]
  G --> H[Push de main]
  H --> I[Borrar la carpeta]
  I --> J[Borrar la rama]
```

`/camt:git` responde con el paso que toca y dice, para cada rama, si ya se puede borrar. Reconoce las ramas unidas aunque sus commits se hayan juntado en uno, y avisa si la carpeta tiene archivos que git no guarda. Si hace más de una hora que no se consulta GitHub, lo dice en vez de asegurar que todo está al día.

## Elegir el modelo

| Tarea | Modelo |
|---|---|
| Buscar, listar o resumir | Haiku |
| Programar algo ya definido | Sonnet |
| Decidir, diseñar, encontrar una causa o tocar temas delicados | Opus |
| Lo que Opus no resolvió a la primera | Opus con más esfuerzo, y el problema dividido en partes |

El modelo de la sesión lo cambia la persona. Los ayudantes ya traen el suyo: `camt:explorador` (Haiku), `camt:implementador` (Sonnet) y `camt:revisor` (Opus). El árbol completo y sus fuentes están en [skills/modelo](skills/modelo/SKILL.md).

## Configuración

Cada proyecto guarda la suya en `.camt/config.json`:

```json
{
  "persona": "Ana",
  "tipo": "web",
  "aplicacion": "GitHub Desktop",
  "documentos": ["docs/**/*.md"],
  "hooks": {
    "carpeta": "bloquea",
    "principal": "bloquea",
    "git": "bloquea",
    "supuestos": "bloquea",
    "respuestas": "bloquea",
    "metodo": "bloquea",
    "modelo": "avisa",
    "pasos": "avisa"
  }
}
```

| Dato | Para qué sirve |
|---|---|
| `persona` | Quién aprueba. Aparece en los avisos y en los supuestos confirmados |
| `tipo` | `web`, `escritorio`, `dotfiles` u `otro` |
| `aplicacion` | Opcional. Dónde haces los commits. Si falta: GitHub Desktop, o Desktop Plus en Linux |
| `documentos` | Opcional. Otros documentos donde buscar supuestos, además de las specs |
| `pr` | Opcional. `true` si a `main` solo se une por Pull Request: `pasos` lo tendrá en cuenta |
| `hooks` | `bloquea`, `avisa` o `apagado`. `modelo` y `pasos` solo avisan |

`.worktreeinclude` es opcional: lista los archivos ignorados por git que se copian a cada worktree. Si no existe, se copia `.env`.

## Estructura del repositorio

```text
.
├── .camt/              # CAMT activado en su propio repositorio
├── .claude-plugin/     # datos del plugin y de su catálogo
├── .github/            # plantillas de issue y PR, y comprobaciones automáticas
├── agents/             # ayudantes con su modelo
├── camt/               # el código de los hooks y las órdenes
├── docs/               # diseño y decisiones
├── evals/              # casos de prueba de skills y ayudantes
├── hooks/              # qué se ejecuta en cada momento
├── plantillas/         # archivos iniciales de un proyecto
├── skills/             # las órdenes /camt:…
└── tests/              # pruebas automáticas
```

| Archivo de `camt/` | Qué hace |
|---|---|
| `evento.py` | Recibe cada aviso de Claude Code y llama al hook que corresponde |
| `carpeta.py`, `principal.py`, `guardia.py`, `supuestos.py`, `respuestas.py`, `metodo.py`, `modelo.py`, `pasos.py` | Un hook cada uno |
| `iniciar.py`, `worktrees.py`, `inventario.py`, `informe.py` | Las órdenes |
| `deteccion.py` | Reconoce un proyecto nuevo y hooks sin decidir |
| `comun.py` | Lo que comparten los demás |

## Pruebas

```bash
python3 -m unittest discover -s tests -t .
```

Usan repositorios temporales. No tocan tus proyectos ni usan internet.

Las skills y los ayudantes se prueban con `claude plugin eval`, que gasta el límite de uso de tu plan. Cómo se desarrolla CAMT: [CONTRIBUTING.md](CONTRIBUTING.md).

## Actualizar el plugin

1. Anota el cambio en [CHANGELOG.md](CHANGELOG.md) y ejecuta las pruebas.
2. Abre un Pull Request y únelo cuando los checks pasen (ver [CONTRIBUTING.md](CONTRIBUTING.md)). Cada commit de `main` cuenta como versión nueva: el plugin no lleva número en `plugin.json`.
3. Abre una sesión nueva de Claude Code. Con la sincronización automática encendida, no hay que hacer más.

Para no esperar, usa **Check for updates** en claude.ai. Si lo instalaste desde la terminal:

```bash
claude plugin marketplace update camt
```

```bash
claude plugin update camt@camt
```

## Hoja de ruta

| Falta | Qué hará |
|---|---|
| Spec aprobada | Impedir que se programe sin tu aprobación con fecha |
| Claves expuestas | Detener un commit con contraseñas o tokens |
| Pruebas al terminar | Exigir pruebas ejecutadas antes de decir «listo» |
| Servidores | Cerrar el servidor de Claude y darte el enlace de prueba de Cloudflare |
| README al día | Exigir que se actualice cuando cambie el proyecto |
| Decisiones con evidencia | Exigir opciones, fuentes consultadas y un caso real |
| Asesor | Recomendar qué hooks usar según el proyecto |

La lista completa y sus motivos están en [docs/diseno.md](docs/diseno.md).

## Limitaciones conocidas

- **Windows:** los hooks llaman a `/usr/bin/python3`, que ahí no existe.
- **Equipos para Pixi:** Linux x86_64 y Mac con Apple Silicon.
- **Terminal:** los hooks reconocen las órdenes habituales, no lo que hace un programa por dentro. Evitan descuidos; no son una barrera de seguridad.
- **Programas que se abren desde otra carpeta:** los hooks ven lo que hace Claude, no lo que instala una aplicación al abrirse.
- **Puertos:** se asignan, pero el comando del servidor tiene que usarlos.
- **Merge:** se comprueba que la rama no choque y que sus tareas estén terminadas. Que funcione lo compruebas tú.

## Licencia

Pendiente de decidir. Mientras no haya una, el código no se puede reutilizar sin permiso.
