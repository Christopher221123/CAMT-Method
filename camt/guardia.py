"""Hook 3, Guardia de git: los commits, uniones, envíos y borrados de ramas los hace la persona.

Consultar y crear una rama nueva sí se puede. Es un recordatorio, no una barrera: no mira lo que hace un script por dentro.
"""
import re

from carpeta import ordenes
from comun import configuracion, modo, persona, raiz_de

PROHIBIDOS = {"commit", "push", "pull", "merge", "rebase", "cherry-pick", "revert", "reset", "switch", "checkout", "stash", "am",
              "tag", "add", "rm", "mv", "restore", "clean", "filter-branch", "update-ref", "gc"}
CON_VALOR = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
GH_LEE = {"view", "list", "diff", "checks", "status"}


def antes(datos):
    if datos.get("tool_name") != "Bash":
        return None
    raiz = raiz_de(datos.get("cwd") or ".")
    config = configuracion(raiz) if raiz else None
    como = modo(config, "git")
    if como == "apagado":
        return None
    for orden, _ in ordenes((datos.get("tool_input") or {}).get("command") or "", raiz):
        que = _prohibida(orden)
        if que:
            return como, (f"«{que}» lo hace {persona(config)}. Deja los cambios sin commit y explícale los pasos con la skill camt:git. "
                          "Consultar y crear ramas o worktrees sí puedes.")
    return None


def _prohibida(orden):
    programa, resto = orden[0].rsplit("/", 1)[-1], orden[1:]
    if programa == "gh":
        return "gh pr " + resto[1] if resto[:1] == ["pr"] and len(resto) > 1 and resto[1] not in GH_LEE else None
    if programa != "git":
        return None
    while resto and resto[0].startswith("-"):
        resto = resto[2 if resto[0] in CON_VALOR else 1:]
    if not resto:
        return None
    sub, args = resto[0], resto[1:]
    lee = (sub == "tag" and (not args or args[0] in ("-l", "--list"))) or (sub == "stash" and args[:1] in (["list"], ["show"]))
    nueva = len(args) == 2 and args[0] == {"switch": "-c", "checkout": "-b"}.get(sub)
    if sub in PROHIBIDOS and not lee and not nueva:
        return "git " + sub
    if sub == "branch" and any(re.match(r"-\w*[dDmMcCfu]|--(delete|move|copy|force|set-upstream|unset|edit)", a) for a in args):
        return "git branch " + args[0]
    return None
