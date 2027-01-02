"""Hook 5, Sin supuestos: una spec, un plan o una investigación no da por hecho algo que la persona no confirmó.

Señala los puntos de «Assumptions» o «Supuestos» sin confirmar, las marcas [NEEDS CLARIFICATION] y frases como «se asume».
"""
import os
import re
from fnmatch import fnmatch
from pathlib import Path

from carpeta import escribe_en, ordenes
from comun import configuracion, ficha, git, modo, persona, raiz_de

SECCION = re.compile(r"^##+\s+(assumptions|supuestos)\b", re.I)
FRASE = re.compile(r"\b(se (asume|supone|da por hecho)|asumimos|asumiendo|suponemos|suponiendo|we assume|assuming)\b", re.I)
FIRMA = re.compile(r"confirmado por [^()\n]+?, \d{4}-\d{2}-\d{2}")
CONFIRMA = re.compile(r"^\s*confirmo\b", re.I | re.M)
NINGUNO = re.compile(r"[-*]\s+(ninguno|none)\.?", re.I)


def _vigilado(raiz, config, rel):
    patrones = ["specs/*/spec.md", "specs/*/plan.md", "specs/*/research.md", *config.get("documentos", [])]
    return any(fnmatch(rel, p) or fnmatch(rel, p.replace("**/", "")) for p in patrones)


def _nota(raiz, datos):
    return ficha(raiz, "confirma-" + str(datos.get("session_id")))


def mensaje(datos):
    """Recuerda, solo para este pedido, que la persona empezó una línea con «confirmo»."""
    texto, raiz = datos.get("prompt") or "", raiz_de(datos.get("cwd") or ".")
    if not raiz or texto.lstrip().startswith("<") or configuracion(raiz) is None:
        return
    nota = _nota(raiz, datos)
    if CONFIRMA.search(texto):
        nota.write_text("sí", encoding="utf-8")
    elif nota.exists():
        nota.unlink()


def antes(datos):
    """No deja que Claude escriba una confirmación que la persona no dio."""
    cwd = Path(datos.get("cwd") or ".")
    raiz = raiz_de(cwd)
    config = configuracion(raiz) if raiz else None
    como = modo(config, "supuestos")
    if como == "apagado" or _nota(raiz, datos).is_file():
        return None

    def vigilado(ruta):
        ruta = Path(os.path.realpath(str(ruta)))
        dentro = raiz_de(next(p for p in ruta.parents if p.is_dir()))
        return bool(dentro) and _vigilado(dentro, config, ruta.relative_to(dentro).as_posix())

    entrada = datos.get("tool_input") or {}
    if entrada.get("file_path"):
        ruta = cwd / entrada["file_path"]
        if datos.get("tool_name") == "Write":
            nuevo, viejo = entrada.get("content"), ruta.read_text(encoding="utf-8", errors="replace") if ruta.is_file() else ""
        else:
            nuevo, viejo = entrada.get("new_string"), entrada.get("old_string")
        firma = len(FIRMA.findall(str(nuevo or ""))) > len(FIRMA.findall(str(viejo or ""))) and vigilado(ruta)
    else:
        comando = entrada.get("command") or ""
        firma = bool(FIRMA.search(comando)) and any(vigilado(d) for orden, donde in ordenes(comando, cwd) for d in escribe_en(orden, donde))
    if not firma:
        return None
    quien = persona(config)
    return como, (f"Solo {quien} confirma un supuesto. Pregúntale y pídele que responda empezando con «confirmo»; con esa respuesta "
                  "ya puedes anotarlo.")


def al_terminar(datos):
    """Revisa los documentos sin commit, también los escritos desde la terminal. «documentos» añade otros a las specs."""
    raiz = raiz_de(datos.get("cwd") or ".")
    config = configuracion(raiz) if raiz else None
    como = modo(config, "supuestos")
    if como == "apagado":
        return None
    cambios = git("diff", "--name-only", "-z", "HEAD", en=raiz) + "\0" + git("ls-files", "--others", "--exclude-standard", "-z", en=raiz)
    hallados = []
    for rel in sorted(set(cambios.split("\0"))):
        if rel and (raiz / rel).is_file() and _vigilado(raiz, config, rel):
            hallados += [f"{rel}:{n}: {l[:160]}" for n, l in revisar((raiz / rel).read_text(encoding="utf-8", errors="replace"), persona(config))]
    if not hallados:
        return None
    return como, (f"Quedan supuestos sin confirmar. Pregúntale a {persona(config)}, pídele que responda empezando con «confirmo» y anota "
                  f"su respuesta con «(confirmado por {persona(config)}, AAAA-MM-DD)».\n  " + "\n  ".join(hallados[:20]))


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
    return como, (f"Hay supuestos sin confirmar en {p}. No elijas tú: pregúntale a {quien}, pídele que responda empezando con «confirmo» "
                  f"y anota su respuesta con «(confirmado por {quien}, AAAA-MM-DD)».\n  " + "\n  ".join(f"línea {n}: {l[:160]}" for n, l in faltan[:20]))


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
