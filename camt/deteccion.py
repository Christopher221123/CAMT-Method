"""Hook 23, primera parte: nota que la persona quiere empezar un proyecto y propone CAMT Method."""
import re
from pathlib import Path

from comun import DISPONIBLES, configuracion, git, raiz_de

VERBO = r"(inici(ar|emos|amos|a|o)|empe(zar|cemos|zamos)|comen(zar|cemos|zamos)|cre(ar|emos|a)|arran(car|quemos)|hac(er|emos)|hagamos)"
COSA = r"(proyecto|repositorio|app|aplicaci[oó]n|p[aá]gina|sitio|web|programa|sistema)"
INICIO = re.compile(rf"\b{VERBO}\s+(con\s+)?(un|una|el|la|otro|otra|mi|nuestro)\s+(nuev[oa]\s+)?{COSA}\b", re.I)
SOLO_BASE = {".git", ".gitignore", ".gitattributes", "readme.md", "license", "license.md", ".ds_store"}
COMO = ("Usa la skill camt:iniciar, que lo prepara con Pixi, Spec-Driven Development y los hooks. No escribas código antes. "
        "Si la persona se refería a otra cosa, ignora este aviso.")


def _usa_camt(cwd):
    raiz = raiz_de(cwd)
    return bool(raiz) and (raiz / ".camt" / "config.json").is_file()


def mensaje(datos):
    texto = (datos.get("prompt") or "").strip()[:400]
    if texto.startswith(("<", "/")) or not INICIO.search(texto) or _usa_camt(datos.get("cwd") or "."):
        return None
    return "Parece que la persona quiere empezar un proyecto. " + COMO


def novedades(datos):
    """Hooks que trae esta versión de CAMT y el proyecto todavía no ha decidido si usa."""
    raiz = raiz_de(datos.get("cwd") or ".")
    config = configuracion(raiz) if raiz else None
    nuevos = [h for h in DISPONIBLES if h not in config.get("hooks", {})] if config else []
    return f"CAMT trae hooks nuevos para este proyecto: {', '.join(nuevos)}. Escribe /camt:hooks para conocerlos." if nuevos else None


def al_abrir(datos):
    """Un repositorio recién creado: sin commits o solo con los archivos que pone GitHub."""
    raiz = raiz_de(datos.get("cwd") or ".")
    if not raiz or configuracion(raiz) is not None or {p.name.lower() for p in Path(raiz).iterdir()} - SOLO_BASE:
        return None
    if int(git("rev-list", "--count", "--all", en=raiz) or 0) > 2:
        return None
    return "Este repositorio está recién creado. Si la persona quiere empezar aquí un proyecto: " + COMO
