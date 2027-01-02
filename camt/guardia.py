"""Hook 3, Guardia de git: Claude solo consulta y crea ramas o worktrees. Todo lo demás lo hace la persona.

Es una lista de lo permitido: una orden que no esté aquí se bloquea. Es un recordatorio, no una barrera: no mira lo que hace un
script por dentro ni las herramientas de otros plugins que se conecten a GitHub.
"""
import re
import shlex
from pathlib import Path

from carpeta import ordenes
from comun import aplicacion, carpetas, configuracion, duena, modo, persona, raiz_de

CONSULTAN = {"status", "log", "diff", "show", "rev-parse", "rev-list", "ls-files", "ls-tree", "ls-remote", "blame", "annotate", "grep",
             "merge-base", "merge-tree", "describe", "shortlog", "cat-file", "for-each-ref", "show-ref", "show-branch", "reflog",
             "check-ignore", "check-attr", "name-rev", "cherry", "range-diff", "whatchanged", "diff-tree", "diff-index", "diff-files",
             "count-objects", "fsck", "archive", "version", "help", "var", "init", "clone"}
CON_VALOR = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
GH_CONSULTAN = {"view", "list", "diff", "checks", "status", "watch"}
TERMINALES = {"sh", "bash", "zsh", "dash"}


def antes(datos):
    if datos.get("tool_name") != "Bash":
        return None
    raiz = raiz_de(datos.get("cwd") or ".")
    config = configuracion(raiz) if raiz else None
    como = modo(config, "git")
    if como == "apagado":
        return None
    comando = (datos.get("tool_input") or {}).get("command") or ""
    que = buscar(comando, datos.get("cwd") or raiz)
    if not que:
        return _cambia_la_rama(comando, datos.get("cwd") or raiz, raiz, como)
    return como, (f"«{que}» lo hace {persona(config)}. En git y GitHub solo puedes consultar y crear ramas o worktrees. Deja los cambios "
                  f"sin commit y explícale los pasos en {aplicacion(config)} con la skill camt:git.")


def _cambia_la_rama(comando, cwd, raiz, como):
    """Abrir otra rama dentro de un worktree deja esa carpeta con un trabajo que no es el suyo."""
    lista = carpetas(raiz)
    for orden, donde in ordenes(comando, Path(cwd)):
        if orden[0].rsplit("/", 1)[-1] == "git" and {"switch", "checkout"} & set(orden[1:]):
            c = duena(donde, lista)
            if c and c["ruta"] != lista[0]["ruta"]:
                return como, (f"Esta carpeta es del trabajo «{c['rama']}» y no debe cambiar de rama. Para otro trabajo crea su propia carpeta "
                              "con la skill camt:worktree: «crear NOMBRE --claude».")
    return None


def buscar(comando, raiz, nivel=0):
    """La primera orden de git o GitHub que le toca a la persona, o None."""
    for orden, _ in ordenes(comando, Path(raiz)):
        programa, resto = orden[0].rsplit("/", 1)[-1], orden[1:]
        dentro = None
        if programa == "find":  # «find … -exec ORDEN ;» ejecuta esa orden
            i = next((i for i, a in enumerate(resto) if a in ("-exec", "-execdir", "-ok", "-okdir")), None)
            if i is not None:
                dentro = shlex.join(resto[i + 1:])
        if programa == "eval":
            dentro = " ".join(resto)
        elif programa in TERMINALES:
            i = next((i for i, a in enumerate(resto) if re.fullmatch(r"-[a-z]*c", a)), None)
            dentro = resto[i + 1] if i is not None and i + 1 < len(resto) else None
        que = buscar(dentro, raiz, nivel + 1) if dentro and nivel < 3 else _gh(resto) if programa == "gh" else _git(resto) if programa == "git" else None
        if que:
            return que
    return None


def _gh(args):
    palabras = [a for a in args if not a.startswith("-")]
    if not palabras or palabras[0] in ("search", "help", "version", "browse") or "--help" in args:
        return None
    if palabras[0] == "api":
        cambia = any(re.match(r"-[fF]|--(field|raw-field|input)\b", a) for a in args)
        metodo = re.search(r"(?:-X|--method)[ =]?(\w+)", " ".join(args))
        return "gh api" if (metodo.group(1).upper() != "GET" if metodo else cambia) else None
    if len(palabras) == 1 and palabras[0] in ("status",) or palabras[1:2] and palabras[1] in GH_CONSULTAN:
        return None
    return "gh " + " ".join(palabras[:2])


def _mueve_rama(arg):
    """Si «origen:destino» escribe en una rama local. Las direcciones de un servidor y refs/remotes no lo hacen."""
    if ":" not in arg or "://" in arg or "@" in arg or arg.endswith(".git"):
        return False
    destino = arg.rsplit(":", 1)[1]
    return bool(destino) and not destino.startswith("refs/remotes/")


def _git(resto):
    while resto and resto[0].startswith("-"):
        resto = resto[2 if resto[0] in CON_VALOR else 1:]
    if not resto or resto[0] in CONSULTAN:
        return None
    sub, args = resto[0], resto[1:]
    palabras = [a for a in args if not a.startswith("-")]
    permitido = {
        "switch": len(args) == 2 and args[0] in ("-c", "--create"),
        "checkout": len(args) == 2 and args[0] == "-b",
        "branch": not any(re.match(r"-\w*[dDmMcCfu]|--(delete|move|copy|force|set-upstream|unset|edit)", a) for a in args),
        "worktree": palabras[:1] == ["list"] or palabras[:1] == ["add"] and not {"-B", "-f", "--force"} & set(args),
        "fetch": not any(_mueve_rama(a) for a in palabras),
        "remote": not palabras or palabras[0] in ("show", "get-url"),
        "config": palabras[:1] in (["get"], ["list"]) or any(a in ("--get", "--get-all", "--get-regexp", "--list", "-l") for a in args)
        or len(palabras) == 1 and not any(a.startswith(("--unset", "--edit", "-e", "--remove")) for a in args),
        "tag": not args or args[0] in ("-l", "--list"),
        "stash": args[:1] in (["list"], ["show"]),
        "symbolic-ref": len(palabras) == 1 and "-d" not in args,
    }.get(sub, False)
    return None if permitido else f"git {sub}" + (f" {palabras[0]}" if sub in ("worktree", "remote") and palabras else "")
