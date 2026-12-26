#!/usr/bin/env python3
"""Lo que ejecuta Claude Code en cada momento. Recibe los datos por la entrada estándar.

  inicio    se abre la sesión             mensaje   la persona escribe
  antes     Claude va a usar algo         despues   Claude ya lo usó
  modelo    la persona cambió de modelo  fin       Claude terminó de responder

Si algo falla por dentro, avisa y deja continuar: un error de camt no debe parar el trabajo.
"""
import json
import sys

import carpeta
import deteccion
import guardia
import modelo
import pasos
import principal
import respuestas
import supuestos
from comun import Aviso


def decir(evento=None, contexto=None, persona=None):
    salida = {}
    if persona:
        salida["systemMessage"] = persona
    if contexto:
        salida["hookSpecificOutput"] = {"hookEventName": evento, "additionalContext": contexto}
    print(json.dumps(salida, ensure_ascii=False))


def resolver(evento, revisiones, datos):
    """Ejecuta las revisiones en orden. La primera que bloquea detiene la acción; las que avisan se juntan."""
    avisos = []
    for revisar in revisiones:
        problema = revisar(datos)
        if problema and problema[0] == "bloquea":
            entera = " No se ejecutó nada de esa orden, tampoco lo que iba antes." if evento == "PreToolUse" and datos.get("tool_name") == "Bash" else ""
            print(problema[1] + entera, file=sys.stderr)
            return 2
        if problema:
            avisos.append(problema[1])
    if avisos:
        decir(evento, contexto="\n".join(avisos), persona="camt: " + "\n".join(avisos))
    return 0


def main(evento):
    datos = json.load(sys.stdin)
    if evento == "inicio":
        modelo.anotar(datos, datos.get("model"))
        texto, nuevo = carpeta.al_abrir(datos), deteccion.al_abrir(datos)
        texto = "\n".join(t for t in (texto, deteccion.novedades(datos)) if t)
        if texto or nuevo:
            decir("SessionStart", contexto="\n".join(t for t in (texto, nuevo) if t), persona="CAMT\n" + texto if texto else None)
    elif evento == "mensaje":
        principal.mensaje(datos)
        consejo, nuevo = modelo.mensaje(datos), deteccion.mensaje(datos)
        if consejo or nuevo:
            decir("UserPromptSubmit", contexto=nuevo or consejo, persona="CAMT: " + consejo if consejo else None)
    elif evento == "modelo":
        modelo.anotar(datos, datos.get("to_model"))
    elif evento == "fin":
        if not datos.get("stop_hook_active"):  # si ya se le pidió corregir una vez, no se insiste
            for revisar in (respuestas.al_terminar, supuestos.al_terminar):
                problema = revisar(datos)
                if problema and problema[0] == "bloquea":
                    print(problema[1], file=sys.stderr)
                    return 2
        texto = pasos.al_terminar(datos)
        if texto:
            decir(persona=texto)
    elif evento == "antes":
        return resolver("PreToolUse", (carpeta.antes, principal.antes, guardia.antes), datos)
    elif evento == "despues":
        if datos.get("tool_name") in ("EnterWorktree", "ExitWorktree"):
            carpeta.olvidar(datos)
        else:
            return resolver("PostToolUse", (supuestos.despues,), datos)
    return 0


if __name__ == "__main__":
    for flujo in (sys.stdin, sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    try:
        codigo = main(sys.argv[1])
    except Aviso as e:
        decir(persona=f"camt: {e}")
        codigo = 0
    except Exception as e:  # noqa: BLE001
        decir(persona=f"camt falló y dejó continuar ({type(e).__name__}: {e})")
        codigo = 0
    sys.exit(codigo)
