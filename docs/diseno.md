# Diseño de CAMT Method

**Fecha:** 2026-12-25 · **Estado:** en construcción. El plugin se llama `camt` (visible: CAMT Method)

Este documento mezcla lo que existe con lo que falta: la sección 11 dice qué está hecho. Las decisiones caras de revertir están en [decisiones/](decisiones/), y el flujo de desarrollo en [CONTRIBUTING.md](../CONTRIBUTING.md).

«La persona» es quien desarrolla y aprueba. Lo marcado con **(propuesta)** todavía no está confirmado.

## 1. Qué es y para qué

Un plugin con hooks generales para trabajar con Spec-Driven Development (GitHub Spec Kit) y Pixi. Se escriben una vez, se instalan como plugin de Claude Code y cada proyecto elige cuáles usa.

Spec Kit deja varios controles a la buena voluntad de Claude. Los hooks los vuelven automáticos, para que el proceso proteja a la persona y le ayude a entender lo que aprueba.

**No es objetivo:**

- Reemplazar Spec Kit ni modificar sus archivos generados.
- Juzgar si una spec, una explicación o un diseño es bueno.
- Bloquear o cambiar algo en repositorios que no lo hayan activado.
- Hacer commit, push o merge. Eso es de la persona.

**Sería un fracaso si** los hooks estorban tanto que la persona los apaga, o si cierran un servidor que encendió ella.

## 2. Formas de hacerlo

| Forma | A favor | En contra |
|---|---|---|
| Copiar los hooks a cada proyecto | Simple; cada proyecto es independiente | Cada arreglo se repite en todos |
| **Un plugin instalado (elegida)** | Se corrige una vez | Hay que actualizar el plugin, y git necesita un archivo por proyecto |

## 3. Lista de hooks

**Bloquea** significa que la acción no continúa hasta corregirla. La mezcla entre bloquear y avisar es una **(propuesta)**.

### Al abrir Claude

| # | Hook | Qué hace | Modo |
|---|---|---|---|
| 1 | Dónde estoy | Muestra la spec activa, su etapa y el siguiente paso | Avisa |
| 15 | Repo al día | Avisa si la copia local está atrasada respecto a GitHub | Avisa |
| 22 | Carpeta correcta | Muestra en qué carpeta, rama y spec estás, y qué otros worktrees hay abiertos | Avisa |
| 23 | Asesor de hooks | Si el proyecto no tiene hooks elegidos, propone analizarlo y recomendarlos | Avisa |

### Antes de una acción

| # | Hook | Qué hace | Modo |
|---|---|---|---|
| 2 | Spec aprobada | No deja editar código sin una spec aprobada | Bloquea |
| 3 | Guardia de git | Impide que Claude haga commit, merge, push o pull request | Bloquea |
| 26 | Fuera de main | Hace que Claude trabaje en su propia rama y no en la principal | Bloquea |
| 16 | Resumen para decidir | No acepta una aprobación si la spec no tiene un resumen sencillo: qué se hará, qué no y qué se decide | Bloquea |
| 22 | Carpeta correcta | No deja que Claude edite archivos de otro worktree | Bloquea |
| 28 | Un solo método | Spec Kit dirige y superpowers ayuda, sin repetir trabajo | Bloquea |
| 24 | Modelo adecuado | Recomienda un modelo al empezar cada etapa de Spec Kit | Avisa |
| 17 | Análisis antes de construir | Exige haber buscado contradicciones entre spec, plan y tareas | Bloquea |

### Después de editar

| # | Hook | Qué hace | Modo |
|---|---|---|---|
| 4 | Sintaxis al guardar | Señala el error para corregirlo enseguida | Avisa |
| 5 | Sin supuestos | Rechaza lo que se dio por hecho sin confirmación | Bloquea |
| 12 | Overview al día | Dice qué `overview.html` actualizar | Avisa |
| 21 | Decisiones con evidencia | Exige opciones, fuentes consultadas y un caso real | Bloquea |

### Cuando Claude termina

| # | Hook | Qué hace | Modo |
|---|---|---|---|
| 6 | Pruebas al terminar | Si cambió código, exige pruebas ejecutadas y correctas | Bloquea |
| 7 | Explícame lo nuevo | Pide explicar los conceptos nuevos y guardarlos en un glosario | Avisa |
| 11 | README al día | Si cambió la estructura o el uso, exige actualizar el README | Bloquea |
| 18 | Requisito con prueba | Señala requisitos obligatorios sin una prueba que los cite | Avisa |
| 19 | Cierre real | Impide cerrar una spec con tareas pendientes o sin la prueba de la persona | Bloquea |
| 27 | Sin órdenes de git | Pide a Claude explicar los pasos en la aplicación de la persona, sin órdenes de terminal | Bloquea |
| 25 | Pasos de git | Dice cuándo hacer commit, push o merge y qué se puede borrar | Avisa |
| 20 | Apagar lo encendido | Cierra el servidor de pruebas que encendió Claude | Automático |

### Al pulsar Commit

| # | Hook | Qué hace | Modo |
|---|---|---|---|
| 8 | Claves expuestas | Busca contraseñas y tokens | Bloquea |
| 9 | Archivos correctos | Repite sintaxis y supuestos, y compara el README con el proyecto | Bloquea |
| 10 | Pruebas del commit | Ejecuta las pruebas relacionadas | Bloquea |
| 13 | Enlaces rotos | Busca documentos que apuntan a archivos inexistentes | Avisa |

El **14, enlace de prueba**, no es un hook sino un comando de Pixi. Lo enciende la persona (sección 5).

## 4. Aprobar una spec (hooks 2 y 16)

1. Claude escribe la spec con su resumen para decidir.
2. La persona escribe en el chat: `apruebo la spec 003`.
3. El hook guarda la fecha y una huella del contenido en `.camt/aprobaciones/003.json`, un archivo por spec para que dos ramas no choquen al unirse.
4. Si después cambia la spec, la huella deja de coincidir y hace falta aprobarla otra vez.

La aprobación sale del mensaje de la persona, no de una línea que Claude pueda escribir. Claude no puede editar ese archivo.

**Cambios pequeños:** la persona escribe `cambio pequeño: <motivo>`. Vale solo para ese pedido y queda anotado.

Se puede editar sin spec aprobada: `specs/`, `docs/`, `.specify/`, los `README.md` y los `overview.html`. Las ediciones hechas por terminal no siempre se pueden detectar antes, así que se revisan también cuando Claude termina.

## 5. Servidores: el de la persona y el de Claude (hooks 14 y 20)

| | Servidor de la persona | Servidor de Claude |
|---|---|---|
| Quién lo enciende | La persona, desde Pixi GUI o la terminal | Claude, para probar |
| Comando | `pixi run servidor` | `pixi run servidor-claude` |
| Puerto | 8000, y 8001 en adelante en cada worktree | 8100, y 8101 en adelante |
| Enlace de Cloudflare | Sí, impreso en la terminal | No |
| Quién lo apaga | La persona, con `Ctrl` + `C` | El hook 20 |

Reglas:

- Claude no puede ejecutar `pixi run servidor` ni encender un servidor por otra vía. El hook le indica el comando correcto.
- Al encender el suyo se anota su identificador de proceso y su hora de inicio. Solo se cierra ese proceso y los que dependan de él. **Nunca se cierra algo por su puerto o su nombre**, porque podría ser el de la persona.
- Se cierra cada vez que Claude termina de responder. Si la app se cerró de golpe, el resto se limpia al abrir Claude de nuevo.
- Como los puertos son distintos, un servidor de Claude olvidado tampoco impediría encender el de la persona.

Formato del enlace:

```text
================================================================
En este computador:        http://localhost:8000
Dirección para compartir:  https://ejemplo.trycloudflare.com
Cambia cada vez que enciendes el servidor. Es solo para pruebas.
================================================================
```

`cloudflared` no está en conda-forge. Se descarga de su página oficial a `.tools/`, con versión fijada y huella SHA-256 comprobada, para Linux x86_64 y macOS arm64. Si el túnel falla, el sitio sigue funcionando en local. Ocultar el panel de administración a quien entra por el túnel corresponde a cada web.

## 6. README al día (hook 11)

**Cuándo exige revisarlo:** carpetas principales nuevas, movidas o borradas; tareas de Pixi; dependencias principales; variables de entorno; puertos o la forma de instalar y encender el proyecto.

Claude actualiza el README o explica por qué no corresponde. La explicación queda anotada.

**Qué se comprueba al hacer commit:**

- Las carpetas del árbol del README existen, y las principales aparecen en él.
- Los comandos `pixi run …` que menciona existen.
- Las variables de `.env.example` están descritas.
- Están las secciones obligatorias.

**Secciones de todos:** encabezado centrado con insignias, estado, índice, puesta en marcha, estructura, pruebas, cómo se desarrolla, limitaciones y licencia.

**Secciones según el proyecto:** las web añaden levantar el servidor, arquitectura, stack, direcciones, variables, modelo de datos y seguridad. Dotfiles y escritorio eligen las suyas en la configuración.

## 7. Decisiones con evidencia (hook 21)

Cada decisión en `research.md` o `plan.md` debe tener:

- **Opciones:** al menos dos, con lo bueno y lo malo de cada una.
- **Fuentes:** enlaces, con preferencia por documentación oficial.
- **Uso real:** un proyecto o una organización que lo aplique, con su enlace.
- **Recomendación:** cuál y por qué, en lenguaje sencillo.
- **Decisión de la persona**, con fecha.

El hook guarda qué páginas aparecieron o se abrieron en las búsquedas de Claude. Si una decisión cita un enlace nuevo que Claude no consultó, la rechaza. Si no existe un caso real, Claude debe escribir «no encontré un caso real».

**Límite:** en decisiones que solo se hablan en el chat, el hook recuerda la regla pero no puede comprobarla. Tampoco puede decidir si una fuente es buena. Las elecciones menores, como el nombre de una variable, quedan fuera **(propuesta)**.

## 8. Cómo está hecho

```text
CAMT-Method/
├── .claude-plugin/     # datos del plugin y de su catálogo
├── hooks/hooks.json    # qué se ejecuta en cada momento
├── camt/               # un archivo de Python por hook y utilidades comunes
├── plantillas/         # README y configuración; faltan servidor y revisión del commit
├── skills/             # las órdenes /camt:…; falta asesor, que recomendará hooks
├── tests/              # pruebas de cada hook
└── README.md
```

- **Lenguaje:** Python sin dependencias externas, compatible con 3.9 o superior, en Linux y macOS **(propuesta)**.
- **Un solo programa por momento.** Claude Code ejecuta en paralelo los hooks de un mismo evento; así se conserva el orden y se juntan los avisos.
- **Configuración:** `.camt/config.json` en cada proyecto, con los hooks activos, el modo de cada uno, los comandos de prueba, los puertos y las secciones del README. Sin ese archivo solo actúa el aviso del asesor.
- **Commit (todavía no existe):** un archivo corto en `.githooks/` llama a la versión instalada del plugin. Si no la encuentra, detiene el commit y explica cómo instalarla.
- **Errores propios:** si un hook de Claude falla por un error interno, avisa y deja continuar, y los demás siguen actuando. Un modo mal escrito cuenta como `bloquea` y se avisa; un `config.json` roto actúa como un proyecto recién activado y se avisa.
- **Protección de la configuración:** Claude no apaga ni debilita hooks (`proteccion.py`). La persona lo permite por pedido con `permito hooks`. Es un control contra descuidos: no mira lo que hace un script. La revisión del commit sí se detiene.
- **Sin vueltas infinitas:** cada control al terminar puede devolver el trabajo a Claude una sola vez por el mismo problema. Si sigue, se le informa a la persona.
- **Actualizar:** `claude plugin update`. La actualización automática viene apagada en los catálogos propios.

## 9. Varios trabajos a la vez: worktrees (hook 22)

Un worktree es otra carpeta del mismo repositorio, con otra rama abierta. Permite avanzar en dos specs sin cambiar de rama ni mezclar archivos.

**Cuándo se recomienda:** hay trabajo a medias en una rama y empieza otro distinto. **Cuándo no:** cambios pequeños, o dos specs que tocan los mismos archivos; en ese caso conviene terminar una primero.

```text
Mi-Proyecto/                main
Mi-Proyecto-worktrees/
├── 004-primera-spec/       rama 004-primera-spec   servidor 8001
└── 005-segunda-spec/       rama 005-segunda-spec   servidor 8002
```

- **Una spec, una rama, una carpeta.** Claude puede crear ramas y carpetas sin pedir permiso. Unir y borrar lo hace la persona.
- **Spec activa:** Spec Kit la guarda en un archivo local que no va a git, así que cada carpeta conserva la suya.
- **Puertos:** cada carpeta recibe los suyos, para la persona y para Claude. Así se pueden encender las dos webs a la vez.
- **Archivos que git no lleva:** `.env` se copia con `.worktreeinclude`. El entorno de Pixi y las dependencias se instalan en cada carpeta; ocupan más disco.
- **Base de datos:** cada carpeta usa la suya, para que una rama no cambie las tablas de la otra.
- **Número de spec:** se revisa en todas las ramas, para que no se creen dos specs 006.
- **Choques:** al abrir Claude se avisa si dos ramas cambian los mismos archivos. El aviso no los resuelve; eso ocurre al unirlas.
- **GitHub Desktop:** maneja worktrees desde la versión 3.6. En Arch Linux se usa Desktop Plus (`desktop-plus-bin`).
- **Antes de borrar una carpeta:** se avisa si tiene cambios sin commit o archivos que git no guarda.

Si una rama no tiene la configuración de hooks pero otra sí, se avisa al abrir.

## 10. Elegir los hooks de cada proyecto (hook 23)

Un hook no puede hacer un análisis completo por sí solo: es un programa corto. Por eso son dos piezas:

1. **El hook** nota que el proyecto no tiene hooks elegidos y lo dice al abrir Claude.
2. **El asesor** (`/camt:asesor`) hace que Claude analice y recomiende.

**Qué analiza:** la constitución, las specs, el tipo de proyecto, las tecnologías, las pruebas, si hay servidor, los secretos y los hooks existentes.

**Qué entrega:** una tabla con cada hook, si lo recomienda, por qué y qué costaría no tenerlo. La persona elige y el asesor escribe la configuración. Nada se activa sin su respuesta.

| Momento | Qué pasa |
|---|---|
| Proyecto nuevo, sin analizar | Con su permiso, se activan solo los básicos: 3, 5 y 8 |
| Constitución y primera spec listas | Análisis completo y elección |
| El proyecto cambia, por ejemplo ahora tiene web | Propone revisar la elección |
| Repositorio ajeno | Se responde «no» una vez y no vuelve a preguntar |

| Hooks recomendados al inicio | Web | Escritorio | Dotfiles |
|---|---|---|---|
| Protección y specs (1 a 5, 8, 9, 15, 16, 17, 19, 21) | Sí | Sí | Sí |
| Pruebas (6, 10, 18) | Sí | Sí | Si existen pruebas |
| Servidor y enlace (14, 20) | Sí | No | No |
| Documentación (11, 12, 13) | Sí | Sí | Sí |
| Worktrees (22) | Si hay trabajos en paralelo | Igual | Con cuidado: hay un solo escritorio en uso |
| Aprendizaje (7) | Sí | Sí | Sí |

## 11. Orden de construcción

**Hecho:** 3, 5, 22, 24, 25, 26, 27, 28, el registro de problemas, la revisión de hooks existentes y la detección de proyectos nuevos del 23, con `/camt:iniciar`. **Falta:** lo demás, incluido el asesor. El orden de lo que falta es una **(propuesta)**.

| Entrega | Hooks | Resultado |
|---|---|---|
| 1. Base y protección | 1, 2, 3, 4, 5, 8, 9, 10, 15, 16, 23 | Nada se construye sin aprobación ni se guarda roto |
| 2. Web y pruebas | 6, 14, 20 | Los servidores no se confunden |
| 3. Documentación | 11, 12, 13 | README y overview al día |
| 4. Decisiones y cierre | 7, 17, 18, 19, 21 | Decisiones con fuentes y cierres reales |

Cada entrega se escribe con sus pruebas primero, se ensaya en un proyecto de prueba y termina cuando la persona la prueba. En un proyecto que ya tenía hooks, los repetidos se comparan y los propios se conservan.

## 12. Cómo se sabrá que funciona

- Editar código sin aprobación se bloquea; después de `apruebo la spec …` se permite.
- Cambiar una spec aprobada invalida la aprobación.
- Con el servidor de la persona encendido, Claude prueba en otro puerto, termina, y el de la persona sigue funcionando.
- Una clave de ejemplo detiene el commit desde GitHub Desktop.
- Borrar una carpeta sin tocar el README detiene el commit.
- Citar un enlace no consultado se rechaza.
- Dos worktrees encienden sus webs a la vez, y Claude no puede editar desde uno los archivos del otro.
- En un repositorio sin `.camt/config.json` solo aparece la propuesta del asesor, y ningún hook bloquea.

## Fuentes

- [Hooks de Claude Code](https://code.claude.com/docs/en/hooks)
- [Referencia de plugins](https://code.claude.com/docs/en/plugins-reference)
- [Catálogos de plugins](https://code.claude.com/docs/en/plugin-marketplaces)
- [Worktrees en Claude Code](https://code.claude.com/docs/en/worktrees)
- [Worktrees en GitHub Desktop](https://docs.github.com/en/desktop/making-changes-in-a-branch/managing-worktrees-in-github-desktop)
- [Quick Tunnels de Cloudflare](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)
