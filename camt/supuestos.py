"""Hook 5, Sin supuestos: una spec, un plan o una investigación no da por hecho algo que la persona no confirmó.

Señala los puntos de «Assumptions» o «Supuestos» sin confirmar, las marcas [NEEDS CLARIFICATION] y frases como «se asume».
"""
import re
from fnmatch import fnmatch
from pathlib import Path

from comun import configuracion, git, modo, persona, raiz_de

SECCION = re.compile(r"^##+\s+(assumptions|supuestos)\b", re.I)
FRASE = re.compile(r"\b(se (asume|supone|da por hecho)|asumimos|asumiendo|suponemos|suponiendo|we assume|assuming)\b", re.I)
NINGUNO = re.compile(r"[-*]\s+(ninguno|none)\.?", re.I)


def al_terminar(datos):
    """Revisa los documentos sin commit, también los escritos desde la terminal. «documentos» añade otros a las specs."""
    raiz = raiz_de(datos.get("cwd") or ".")
    config = configuracion(raiz) if raiz else None
    como = modo(config, "supuestos")
    if como == "apagado":
        return None
    patrones = ["specs/*/spec.md", "specs/*/plan.md", "specs/*/research.md", *config.get("documentos", [])]
    cambios = git("diff", "--name-only", "-z", "HEAD", en=raiz) + "\0" + git("ls-files", "--others", "--exclude-standard", "-z", en=raiz)
    hallados = []
    for rel in sorted(set(cambios.split("\0"))):
        if rel and (raiz / rel).is_file() and any(fnmatch(rel, p) or fnmatch(rel, p.replace("**/", "")) for p in patrones):
            hallados += [f"{rel}:{n}: {l[:160]}" for n, l in revisar((raiz / rel).read_text(encoding="utf-8", errors="replace"), persona(config))]
    if not hallados:
        return None
    return como, (f"Quedan supuestos sin confirmar. Pregúntale a {persona(config)} y anota su respuesta con «(confirmado por "
                  f"{persona(config)}, AAAA-MM-DD)».\n  " + "\n  ".join(hallados[:20]))


def despues(datos):
    ruta = (datos.get("tool_input") or {}).get("file_path")
    if not ruta:
        return None
    p = Path(datos.get("cwd") or ".", ruta)
    if p.name not in ("spec.md", "plan.md", "research.md") or p.parent.parent.name != "specs" or not p.is_file():
        return None
    raiz = raiz_de(p.parent)
    config = configuracion(raiz) if raiz else None
    como = modo(config, "supuestos")
    if como == "apagado":
        return None
    quien = persona(config)
    faltan = revisar(p.read_text(encoding="utf-8"), quien)
    if not faltan:
        return None
    return como, (f"Hay supuestos sin confirmar en {p}. No elijas tú: pregúntale a {quien} y anota su respuesta con "
                  f"«(confirmado por {quien}, AAAA-MM-DD)».\n  " + "\n  ".join(f"línea {n}: {l[:160]}" for n, l in faltan[:20]))


def revisar(texto, quien):
    confirmado = re.compile(rf"confirmado por {re.escape(quien)}, \d{{4}}-\d{{2}}-\d{{2}}")
    faltan, dentro, codigo, punto = [], False, False, None

    def cerrar():
        if punto and not confirmado.search(punto[1]) and not NINGUNO.fullmatch(punto[1].strip()):
            faltan.append((punto[0], punto[1].strip()))

    for n, linea in enumerate(texto.splitlines(), 1):
        if linea.startswith("```"):
            codigo = not codigo
        if codigo:
            continue
        if linea.startswith("#"):
            cerrar()
            punto, dentro = None, bool(SECCION.match(linea))
        elif dentro and re.match(r"\s*([-*]|\d+\.)\s+\S", linea):
            cerrar()
            punto = (n, linea)
        elif dentro and punto and linea.strip():
            punto = (punto[0], punto[1] + " " + linea.strip())
        elif not dentro and ("[NEEDS CLARIFICATION" in linea or FRASE.search(linea)) and not confirmado.search(linea):
            faltan.append((n, linea.strip()))
    cerrar()
    return faltan
