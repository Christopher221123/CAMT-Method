"""Hook 5, Sin supuestos: una spec, un plan o una investigación no da por hecho algo que la persona no confirmó.

Señala los puntos de «Assumptions» o «Supuestos» sin confirmar, las marcas [NEEDS CLARIFICATION] y frases como «se asume».
"""
import re
from pathlib import Path

from comun import configuracion, modo, persona, raiz_de

SECCION = re.compile(r"^##+\s+(assumptions|supuestos)\b", re.I)
FRASE = re.compile(r"\b(se (asume|supone|da por hecho)|asumimos|asumiendo|suponemos|suponiendo|we assume|assuming)\b", re.I)
NINGUNO = re.compile(r"[-*]\s+(ninguno|none)\.?", re.I)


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
