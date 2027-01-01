#!/usr/bin/env python3
"""Revisa los hooks que ya tiene un proyecto y los compara con los de CAMT. Solo lee, salvo con «poner».

  inventario.py                    muestra los hooks del proyecto, de git, del equipo y de CAMT
  inventario.py poner HOOK MODO    cambia un hook de CAMT a bloquea, avisa o apagado
"""
import json
import os
import re
import shlex
import sys
from pathlib import Path

from comun import DISPONIBLES, INICIAL, MODOS, Aviso, configuracion, git, mal_escritos, raiz_de, version

GUION = re.compile(r"\.(py|sh|bash|js|mjs|cjs|ts|rb|php|lua)$")
# Cómo reconocer un hook propio que hace lo mismo que uno de CAMT: evento donde actúa, nombre del archivo y contenido.
PARECIDOS = {
    "git": ("PreToolUse", re.compile(r"guardia|git[-_]?guard|no[-_]?commit"), re.compile(r"[\"']commit[\"'].*[\"']push[\"']|git (commit|push)\b.*git (push|commit)\b", re.S)),
    "supuestos": ("PostToolUse", re.compile(r"supuesto|assumption"), re.compile(r"NEEDS CLARIFICATION")),
    "carpeta": ("PreToolUse", re.compile(r"worktree"), re.compile(r"worktree list")),
}


def _archivo(orden, raiz):
    """El guion que ejecuta una orden, o None si es una orden suelta."""
    orden = re.sub(r"\$\{?CLAUDE_PROJECT_DIR\}?", lambda _: str(raiz), orden)
    try:
        palabras = shlex.split(orden)
    except ValueError:
        palabras = orden.split()
    guiones = [p for p in palabras if GUION.search(p)]
    return Path(raiz, os.path.expandvars(os.path.expanduser(guiones[-1]))) if guiones else None


def _parecido(evento, archivo):
    if not archivo or not archivo.is_file():
        return None
    texto = archivo.read_text(encoding="utf-8", errors="replace")
    for hook, (cuando, nombre, contenido) in PARECIDOS.items():
        if evento == cuando and (nombre.search(archivo.name.lower()) or contenido.search(texto)):
            return hook
    return None


def _de_claude(ajustes, origen, raiz):
    if not ajustes.is_file():
        return
    try:
        eventos = json.loads(ajustes.read_text(encoding="utf-8")).get("hooks") or {}
        lista = [(e, h) for e, grupos in eventos.items() for g in grupos for h in g.get("hooks", [])]
    except (ValueError, AttributeError, TypeError):
        yield {"estado": "ROTO", "donde": origen, "cuando": "-", "que": str(ajustes), "nota": "el archivo está mal escrito"}
        return
    momentos = {}
    for evento, h in lista:
        momentos.setdefault(_archivo(str(h.get("command")), raiz), set()).add(evento)
    parecidos = {a: next((x for x in (_parecido(e, a) for e in es) if x), None) for a, es in momentos.items() if a}
    for evento, h in lista:
        orden = " ".join([str(h.get("command") or h.get("prompt") or h.get("url") or h.get("type")), *map(str, h.get("args") or [])])
        archivo = _archivo(orden, raiz) if h.get("command") else None
        igual = _parecido(evento, archivo)
        ficha = {"donde": origen, "cuando": evento, "que": _corta(archivo, raiz) if archivo else orden[:80], "camt": igual, "nota": ""}
        if archivo and not archivo.is_file():
            ficha.update(estado="ROTO", nota="el archivo no existe")
        elif parecidos.get(archivo) and len(momentos[archivo]) > 1:
            igual = ficha["camt"] = parecidos[archivo]
            ficha.update(estado="COMPARAR", nota=f"actúa en varios momentos y alguna parte se parece a «{igual}» de CAMT")
        elif igual:
            ficha.update(estado="REPETIDO", nota=f"CAMT tiene «{igual}»; compáralos antes de retirar uno")
        else:
            ficha["estado"] = "PROPIO"
        yield ficha


def _corta(archivo, raiz):
    try:
        return str(archivo.relative_to(raiz))
    except ValueError:
        return str(archivo)


def _de_git(raiz):
    activa = git("config", "core.hooksPath", en=raiz)
    comunes = Path(raiz, git("rev-parse", "--git-common-dir", en=raiz)) / "hooks"
    activa = Path(raiz, os.path.expanduser(activa)) if activa else comunes
    carpetas = {p.resolve(): p for p in (activa, comunes, raiz / ".githooks", raiz / ".husky") if p.is_dir()}
    for real, carpeta in carpetas.items():
        for p in sorted(carpeta.iterdir()):
            if not p.is_file() or p.suffix or p.name.startswith((".", "_")):
                continue
            ficha = {"donde": "git", "cuando": p.name, "que": _corta(p, raiz), "camt": None, "nota": "", "estado": "PROPIO"}
            # Husky apunta core.hooksPath a .husky/_ y ejecuta los archivos de .husky.
            if real != activa.resolve() and not (carpeta.name == ".husky" and carpeta.resolve() in activa.resolve().parents):
                ficha.update(estado="SIN CONECTAR", nota="git no lo ejecuta en este equipo")
            elif carpeta.name != ".husky" and not os.access(str(p), os.X_OK):
                ficha.update(estado="ROTO", nota="no tiene permiso de ejecución")
            yield ficha
    for nombre in ("lefthook.yml", ".pre-commit-config.yaml"):
        if (raiz / nombre).is_file():
            yield {"donde": "git", "cuando": "commit", "que": nombre, "camt": None, "nota": "lo maneja otra herramienta", "estado": "PROPIO"}


def existentes(raiz):
    raiz = Path(raiz)
    return [*_de_claude(raiz / ".claude/settings.json", "proyecto", raiz),
            *_de_claude(raiz / ".claude/settings.local.json", "proyecto, solo aquí", raiz),
            *_de_claude(Path.home() / ".claude/settings.json", "tu equipo", raiz), *_de_git(raiz)]


def inicial(raiz, **datos):
    """Configuración para un proyecto nuevo. Lo que el proyecto ya hace por su cuenta queda apagado en CAMT, para no repetirlo."""
    repetidos = {h["camt"] for h in existentes(raiz) if h["estado"] in ("REPETIDO", "COMPARAR")}
    hooks = {k: "apagado" if k in repetidos else v for k, v in INICIAL["hooks"].items()}
    return dict(INICIAL, **datos, hooks=hooks), sorted(repetidos)


def aviso_repetidos(repetidos):
    return (f"Este proyecto ya tenía hooks que hacen lo mismo: {', '.join(repetidos)}. Dejé apagados los de CAMT para no "
            "repetirlos. Usa /camt:hooks para compararlos.") if repetidos else ""


def mostrar(raiz):
    propios = existentes(raiz)
    print(version() + "\n\nHOOKS QUE YA EXISTEN")
    for h in propios:
        print(f"  {h['estado']:<13}{h['cuando']:<18}{h['que']}  [{h['donde']}]" + (f"  → {h['nota']}" if h["nota"] else ""))
    if not propios:
        print("  No hay hooks propios.")
    config = configuracion(raiz)
    print("\nHOOKS DE CAMT")
    for nombre, para_que in DISPONIBLES.items():
        actual = "sin activar" if config is None else config.get("hooks", {}).get(nombre, "NUEVO")
        print(f"  {nombre:<11}{actual:<13}{para_que}")
    for texto in mal_escritos:
        print("Atención: " + texto)
    return 0


def poner(raiz, hook, modo):
    config = configuracion(raiz, estricta=True)
    if config is None:
        raise Aviso("Este proyecto todavía no usa CAMT.")
    if hook not in DISPONIBLES or modo not in MODOS:
        raise Aviso(f"Elige un hook ({', '.join(DISPONIBLES)}) y un modo ({', '.join(MODOS)}).")
    config.setdefault("hooks", {})[hook] = modo
    (raiz / ".camt").mkdir(exist_ok=True)
    (raiz / ".camt/config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"«{hook}» quedó en: {modo}.")
    return 0


def main(args):
    try:
        raiz = raiz_de(Path.cwd())
        if not raiz:
            raise Aviso("Esta carpeta no es un repositorio de git.")
        if not args:
            return mostrar(raiz)
        if len(args) == 3 and args[0] == "poner":
            return poner(raiz, args[1], args[2])
        print(__doc__.strip(), file=sys.stderr)
    except Aviso as e:
        print(e, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
