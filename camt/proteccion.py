"""Hook de protección: Claude no apaga ni debilita los hooks. Eso lo hace la persona.

La persona puede permitirlo para un solo pedido si empieza su mensaje, o una línea de él, con «permito hooks».
No tiene modo: actúa siempre que el proyecto usa CAMT. Es un control contra descuidos, no una barrera: no mira lo que hace
un script por dentro.
"""
import json
import os
import re
from pathlib import Path

from carpeta import escribe_en, ordenes
from comun import DISPONIBLES, configuracion, ficha, persona, raiz_de

PERMISO = re.compile(r"^\s*permito hooks\b", re.I | re.M)
NIVEL = {"apagado": 0, "avisa": 1}  # «bloquea», y uno mal escrito, valen 2
INTERPRETES = re.compile(r"(python[\d.]*|node|perl|ruby|php|awk)")


def _nota(raiz, datos):
    return ficha(raiz, "permiso-hooks-" + str(datos.get("session_id")))


def mensaje(datos):
    """Guarda el permiso de este pedido y retira el del anterior. Los avisos automáticos, que empiezan con «<», no cuentan."""
    texto, raiz = datos.get("prompt") or "", raiz_de(datos.get("cwd") or ".")
    permite = bool(PERMISO.search(texto))
    if not raiz or texto.lstrip().startswith("<") or not permite and configuracion(raiz) is None:
        return
    nota = _nota(raiz, datos)
    if permite:
        nota.write_text("sí", encoding="utf-8")
    elif nota.exists():
        nota.unlink()


def _nivel(modo):
    return NIVEL.get(modo, 2) if isinstance(modo, str) else 2


def _que_protege(ruta):
    """«estado» (datos privados de CAMT), la raíz del proyecto cuya configuración toca, o None."""
    ruta = Path(os.path.realpath(str(ruta)))
    partes = [p.lower() for p in ruta.parts]
    if ".git" in partes and "camt" in partes[partes.index(".git") + 1:]:
        return "estado"
    if partes[-1] == ".camt":
        return ruta.parent
    if partes[-2:-1] == [".camt"] and (partes[-1] == "config.json" or "*" in partes[-1]):
        return ruta.parent.parent
    return None


def _usa_camt(raiz):
    """La configuración que rige en esa carpeta, o None si no es un proyecto con CAMT."""
    real = raiz_de(raiz) if raiz.is_dir() else None
    return configuracion(real) if real and real == raiz else None


def _debilita(antes, despues):
    viejos, nuevos = antes.get("hooks", {}), despues.get("hooks", {})
    if not isinstance(nuevos, dict):
        return "dejaría la configuración mal escrita"
    for hook in DISPONIBLES:
        if _nivel(nuevos.get(hook, "apagado")) < _nivel(viejos.get(hook, "apagado")):
            return f"apagaría o debilitaría el hook «{hook}»"
    if "persona" in antes and despues.get("persona") != antes["persona"]:
        return "cambiaría quién aprueba"
    if set(map(str, antes.get("documentos", []))) - set(map(str, despues.get("documentos", []))):
        return "dejaría de revisar documentos"
    return None


def _resultado(datos, ruta):
    """Cómo quedaría el archivo después de Write o Edit; None si la acción fallaría sola."""
    entrada = datos.get("tool_input") or {}
    if datos.get("tool_name") == "Write":
        return str(entrada.get("content") or "")
    actual = ruta.read_text(encoding="utf-8", errors="replace") if ruta.is_file() else ""
    viejo, nuevo = str(entrada.get("old_string") or ""), str(entrada.get("new_string") or "")
    if viejo not in actual:
        return None
    return actual.replace(viejo, nuevo) if entrada.get("replace_all") else actual.replace(viejo, nuevo, 1)


def _al_editar(datos, ruta):
    que = _que_protege(ruta)
    if que == "estado":
        return "tocaría los datos privados de CAMT"
    config = _usa_camt(que) if que else None
    if config is None:
        return None
    texto = _resultado(datos, Path(ruta))
    if texto is None:
        return None
    try:
        nueva = json.loads(texto)
        if not isinstance(nueva, dict):
            raise ValueError
    except ValueError:
        return "dejaría la configuración mal escrita"
    return _debilita(config, nueva)


def _en_la_orden(comando, cwd):
    for orden, donde in ordenes(comando, cwd):
        programa = orden[0].rsplit("/", 1)[-1]
        if "poner" in orden and any(a.endswith("inventario.py") for a in orden):
            args = orden[orden.index("poner") + 1:][:2]
            raiz = raiz_de(donde)
            config = configuracion(raiz) if raiz and len(args) == 2 else None
            if config is not None and _nivel(args[1]) < _nivel(config.get("hooks", {}).get(args[0], "apagado")):
                return f"apagaría o debilitaría el hook «{args[0]}»"
        if INTERPRETES.fullmatch(programa) and ".camt" in comando.lower() and (
                "<<" in comando or any(a in ("-c", "-e") for a in orden[1:]) or programa == "awk"):
            raiz = raiz_de(donde)
            if raiz and configuracion(raiz) is not None:
                return "podría cambiar la configuración desde un programa (para leerla usa «cat»)"
        for destino in escribe_en(orden, donde):
            que = _que_protege(destino)
            if que == "estado":
                return "tocaría los datos privados de CAMT"
            if que and _usa_camt(que) is not None:
                return "cambiaría o borraría la configuración de CAMT"
    return None


def antes(datos):
    cwd = Path(datos.get("cwd") or ".")
    raiz = raiz_de(cwd)
    if raiz and configuracion(raiz) is not None and _nota(raiz, datos).is_file():
        return None
    entrada = datos.get("tool_input") or {}
    ruta = entrada.get("file_path") or entrada.get("notebook_path")
    motivo = _al_editar(datos, cwd / ruta) if ruta else _en_la_orden(entrada.get("command") or "", cwd)
    if not motivo:
        return None
    quien = persona(configuracion(raiz) if raiz else None)
    return "bloquea", (f"Eso {motivo}, y solo {quien} puede hacerlo. Si de verdad hace falta, explícale por qué: puede cambiarlo por su "
                       "cuenta o escribir «permito hooks» al empezar su pedido.")
