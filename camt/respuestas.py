"""Hook 27, Sin órdenes de git: Claude explica los pasos en la aplicación de la persona y no le da órdenes de terminal.

Solo mira los bloques de terminal de la respuesta. Nombrar una orden en una frase sí se puede.
"""
import re

import guardia
from comun import aplicacion, configuracion, modo, raiz_de

BLOQUE = re.compile(r"^[ \t]*```(\w*)[^\n]*\n(.*?)^[ \t]*```", re.S | re.M)
DE_TERMINAL = {"bash", "sh", "shell", "zsh", "console", "terminal"}


def al_terminar(datos):
    raiz = raiz_de(datos.get("cwd") or ".")
    config = configuracion(raiz) if raiz else None
    como = modo(config, "respuestas")
    if como == "apagado":
        return None
    for lenguaje, texto in BLOQUE.findall(datos.get("last_assistant_message") or ""):
        if lenguaje.lower() not in DE_TERMINAL:
            continue
        que = guardia.buscar(re.sub(r"^\s*\$ ", "", texto, flags=re.M), raiz)
        if que:
            return como, (f"Tu respuesta le da a la persona la orden «{que}». Repite solo esa parte con los pasos en {aplicacion(config)}, "
                          "sin órdenes de git para la terminal.")
    return None
