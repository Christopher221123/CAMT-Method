"""Utilidades comunes: git, configuración del proyecto, carpetas (worktrees) y puertos."""
import json
import os
import re
import subprocess
from pathlib import Path

PUERTO_PERSONA = 8000
PUERTO_CLAUDE = 8100
MAX_CARPETAS = 100
SE_REINSTALA = {".pixi", ".tools", "node_modules", "vendor", "__pycache__", ".venv", "build", "dist", "target"}
INICIAL = {"persona": "la persona", "hooks": {"carpeta": "bloquea", "principal": "bloquea", "git": "bloquea", "supuestos": "bloquea", "modelo": "avisa", "pasos": "avisa"}}
MODOS = ("bloquea", "avisa", "apagado")
DISPONIBLES = {
    "carpeta": "evita que Claude escriba en la carpeta de otra rama",
    "principal": "Claude trabaja en su propia rama, no en main",
    "git": "en git y GitHub, Claude solo consulta y crea ramas o worktrees",
    "supuestos": "rechaza supuestos sin confirmar en las specs",
    "modelo": "recomienda un modelo en cada etapa de Spec Kit",
    "pasos": "dice cuándo hacer commit, push o merge y qué se puede borrar",
}


class Aviso(Exception):
    """Un problema que se explica a la persona, sin detalles técnicos de Python."""


def git(*args, en, falla=False, codigo=False, siempre=False):
    """Salida de git; vacía si falló. Con `codigo` devuelve el código de salida, y con `siempre`, la salida aunque falle."""
    r = subprocess.run(["git", *args], cwd=str(en), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode and falla:
        raise Aviso("git no pudo hacerlo: " + r.stderr.strip())
    if codigo:
        return r.returncode
    return "" if r.returncode and not siempre else r.stdout.rstrip("\n")


def raiz_de(carpeta):
    """Carpeta principal del worktree que contiene `carpeta`, o None si no es un repositorio."""
    if not Path(carpeta).is_dir():
        return None
    r = git("rev-parse", "--show-toplevel", en=carpeta)
    return Path(r).resolve() if r else None


def carpetas(raiz):
    """Los worktrees que existen en disco, con la carpeta principal primero: [{ruta, rama}]."""
    lista = []
    for bloque in git("worktree", "list", "--porcelain", en=raiz).split("\n\n"):
        datos = dict((l.split(" ", 1) + [""])[:2] for l in bloque.splitlines())
        if "worktree" in datos and "bare" not in datos and Path(datos["worktree"]).is_dir():
            lista.append({"ruta": Path(datos["worktree"]).resolve(),
                          "rama": datos.get("branch", "").replace("refs/heads/", "", 1) or "(sin rama)"})
    return lista


def duena(ruta, lista):
    """El worktree que contiene `ruta`. Si uno está dentro de otro, gana el más interno."""
    ruta = Path(os.path.realpath(str(ruta)))
    dentro = [c for c in lista if c["ruta"] == ruta or c["ruta"] in ruta.parents]
    return max(dentro, key=lambda c: len(c["ruta"].parts)) if dentro else None


def estado(raiz):
    """Carpeta privada de camt, dentro de .git: la comparten todos los worktrees y nunca se sube."""
    p = Path(git("rev-parse", "--git-common-dir", en=raiz, falla=True))
    p = (p if p.is_absolute() else Path(raiz) / p).resolve() / "camt"
    p.mkdir(exist_ok=True)
    return p


def rama_principal(raiz):
    remota = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD", en=raiz).replace("origin/", "", 1)
    for rama in (remota, "main", "master"):
        if rama and git("rev-parse", "--verify", "-q", "refs/heads/" + rama, en=raiz):
            return rama
    return "HEAD"


def configuracion(raiz):
    """La configuración del proyecto, o None si no está activado."""
    p = Path(raiz) / ".camt" / "config.json"
    if not p.is_file():
        return None
    try:
        datos = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(datos, dict) or not isinstance(datos.get("hooks", {}), dict):
            raise ValueError
        return datos
    except ValueError:
        raise Aviso(f"{p} está mal escrito. Mientras no se corrija, los hooks de camt no actúan en esta carpeta.")


def persona(config):
    return str((config or {}).get("persona") or "la persona")


def modo(config, hook):
    """bloquea, avisa o apagado."""
    valor = (config or {}).get("hooks", {}).get(hook, "apagado")
    if valor not in MODOS:
        raise Aviso(f"En .camt/config.json, «{hook}» debe decir bloquea, avisa o apagado.")
    return valor


def puertos(raiz, lista=None):
    """(puerto de la persona, puerto de Claude). Se reserva uno por carpeta y se libera cuando esa carpeta ya no existe."""
    raiz = Path(raiz).resolve()
    lista = lista or carpetas(raiz)
    if raiz == lista[0]["ruta"]:
        return PUERTO_PERSONA, PUERTO_CLAUDE
    vivas = {str(c["ruta"]) for c in lista}
    reservas = estado(raiz) / "puertos"
    reservas.mkdir(exist_ok=True)
    for r in reservas.iterdir():
        de = r.read_text(encoding="utf-8")
        if de == str(raiz):
            return PUERTO_PERSONA + int(r.name), PUERTO_CLAUDE + int(r.name)
        if de and de not in vivas:
            r.unlink()
    for n in range(1, MAX_CARPETAS):
        try:
            with open(reservas / str(n), "x", encoding="utf-8") as f:  # «x» evita que dos sesiones tomen el mismo
                f.write(str(raiz))
            return PUERTO_PERSONA + n, PUERTO_CLAUDE + n
        except FileExistsError:
            continue
    raise Aviso("No quedan puertos libres para otra carpeta.")


def sesion_de(datos):
    """Identifica quién actúa. Un ayudante comparte la sesión, pero puede trabajar en su propio worktree."""
    return "-".join(str(datos[k]) for k in ("session_id", "agent_id") if datos.get(k)) or "sin-id"


def ficha(raiz, nombre):
    """Archivo pequeño con un dato de una sesión de Claude."""
    carpeta = estado(raiz) / "sesiones"
    carpeta.mkdir(exist_ok=True)
    return carpeta / (re.sub(r"[^\w-]", "", str(nombre)) or "sin-id")


def cambiados(carpeta, base):
    """Archivos que esta carpeta cambió desde que se separó de `base`, con o sin commit."""
    punto = git("merge-base", base, "HEAD", en=carpeta) or "HEAD"
    salida = git("diff", "--name-only", "-z", punto, en=carpeta) + "\0"
    salida += git("ls-files", "--others", "--exclude-standard", "-z", en=carpeta)
    return {a for a in salida.split("\0") if a}
