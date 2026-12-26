#!/usr/bin/env python3
"""Lo que ejecuta Claude Code en cada momento. Recibe los datos por la entrada estándar.

  inicio    se abre la sesión             mensaje   la persona escribe
  antes     Claude va a usar algo         despues   Claude ya lo usó
  modelo    la persona cambió de modelo  fin       Claude terminó de responder

Si algo falla por dentro, avisa y deja continuar: un error de camt no debe parar el trabajo.
"""
import json
import sys
from pathlib import Path

import carpeta
import deteccion
import guardia
import informe
import metodo
import modelo
import pasos
import principal
import respuestas
import supuestos
from comun import Aviso

QUE = {  # qué se anota de cada hook: el tipo de problema, sin datos
    "carpeta": "quiso escribir en la carpeta de otra rama, o moverla o borrarla",
    "principal": "quiso trabajar en la rama principal",
    "guardia": "quiso hacer algo que le toca a la persona en git, o cambiar la rama de un worktree",
    "metodo": "quiso usar una skill de superpowers que repite a Spec Kit",
    "supuestos": "dejó supuestos sin confirmar",
    "respuestas": "le dio a la persona órdenes de git para la terminal",
}
datos_del_evento = {}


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
        if problema:
            hook = revisar.__module__
            informe.anotar(datos, hook, "bloqueo" if problema[0] == "bloquea" else "aviso", QUE[hook])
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
    datos_del_evento.update(datos)
    if evento == "inicio":
        modelo.anotar(datos, datos.get("model"))
        texto, nuevo = carpeta.al_abrir(datos), deteccion.al_abrir(datos)
        texto = "\n".join(t for t in (texto, deteccion.novedades(datos)) if t)
        if texto or nuevo or metodo.al_abrir(datos):
            nota = f"/usr/bin/python3 '{Path(informe.__file__).resolve()}' anotar 'TEXTO'"
            ayuda = f"Si CAMT estorba, se equivoca o le falta algo, anótalo en el momento con: {nota}" if texto else None
            decir("SessionStart", contexto="\n".join(t for t in (texto, metodo.al_abrir(datos), ayuda, nuevo) if t), persona="CAMT\n" + texto if texto else None)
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
                if problema:
                    informe.anotar(datos, revisar.__module__, "bloqueo" if problema[0] == "bloquea" else "aviso", QUE[revisar.__module__])
                if problema and problema[0] == "bloquea":
                    print(problema[1], file=sys.stderr)
                    return 2
        texto = pasos.al_terminar(datos)
        if texto:
            informe.anotar(datos, "pasos", "aviso", texto.split(": ", 1)[-1].split(".")[0].split(" (")[0])
            decir(persona=texto)
    elif evento == "antes":
        return resolver("PreToolUse", (metodo.antes, carpeta.antes, principal.antes, guardia.antes), datos)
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
        informe.anotar(datos_del_evento, "camt", "fallo", "la configuración o el repositorio no permitieron actuar")
        decir(persona=f"camt: {e}")
        codigo = 0
    except Exception as e:  # noqa: BLE001
        informe.anotar(datos_del_evento, "camt", "fallo", f"error interno {type(e).__name__}")
        decir(persona=f"camt falló y dejó continuar ({type(e).__name__}: {e})")
        codigo = 0
    sys.exit(codigo)
