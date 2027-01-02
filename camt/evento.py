#!/usr/bin/env python3
"""Lo que ejecuta Claude Code en cada momento. Recibe los datos por la entrada estándar.

  inicio    se abre la sesión             mensaje   la persona escribe
  antes     Claude va a usar algo         despues   Claude ya lo usó
  modelo    la persona cambió de modelo  fin       Claude terminó de responder

Si algo falla por dentro, avisa y deja continuar: un error de camt no debe parar el trabajo.
El fallo de una revisión no desactiva las demás.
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
import proteccion
import respuestas
import supuestos
from comun import Aviso, mal_escritos

QUE = {  # qué se anota de cada hook: el tipo de problema, sin datos
    "carpeta": "quiso escribir en la carpeta de otra rama, o moverla o borrarla",
    "principal": "quiso trabajar en la rama principal",
    "proteccion": "quiso apagar o debilitar un hook",
    "guardia": "quiso hacer algo que le toca a la persona en git, o cambiar la rama de un worktree",
    "modelo": "lanzó una etapa con un modelo que no es el recomendado",
    "metodo": "quiso usar una skill de superpowers que repite a Spec Kit",
    "supuestos": "dejó supuestos sin confirmar o quiso confirmarlos",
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


def explicar(error, datos):
    """Anota un fallo de CAMT y devuelve lo que se le dice a la persona."""
    if isinstance(error, Aviso):
        informe.anotar(datos, "camt", "fallo", "la configuración o el repositorio no permitieron actuar")
        return f"camt: {error}"
    informe.anotar(datos, "camt", "fallo", f"error interno {type(error).__name__}")
    return f"camt falló y dejó continuar ({type(error).__name__}: {error})"


def de_configuracion(datos):
    """Lo que hay que decir de los modos mal escritos."""
    if mal_escritos:
        informe.anotar(datos, "camt", "fallo", "un modo mal escrito en la configuración")
    return [f"camt: {t}" for t in mal_escritos]


def intentar(revisar, datos, fallos):
    """El resultado de una revisión, o None si falló: el fallo se guarda en `fallos` y las demás siguen."""
    try:
        return revisar(datos)
    except Exception as e:  # noqa: BLE001
        texto = explicar(e, datos)
        if texto not in fallos:  # una configuración rota hace fallar a todas con el mismo mensaje
            fallos.append(texto)
        return None


def resolver(evento, revisiones, datos):
    """Ejecuta las revisiones en orden. La primera que bloquea detiene la acción; las que avisan se juntan."""
    avisos, fallos = [], []
    for revisar in revisiones:
        problema = intentar(revisar, datos, fallos)
        if problema:
            hook = revisar.__module__
            informe.anotar(datos, hook, "bloqueo" if problema[0] == "bloquea" else "aviso", QUE[hook])
        if problema and problema[0] == "bloquea":
            entera = " No se ejecutó nada de esa orden, tampoco lo que iba antes." if evento == "PreToolUse" and datos.get("tool_name") == "Bash" else ""
            print("\n".join([problema[1] + entera, *de_configuracion(datos)]), file=sys.stderr)
            return 2
        if problema:
            avisos.append(problema[1])
    persona = (["camt: " + "\n".join(avisos)] if avisos else []) + fallos + de_configuracion(datos)
    if persona:
        decir(evento, contexto="\n".join(avisos), persona="\n".join(persona))
    return 0


def main(evento):
    datos = json.load(sys.stdin)
    datos_del_evento.update(datos)
    if evento == "inicio":
        fallos = []
        intentar(lambda d: modelo.anotar(d, d.get("model")), datos, fallos)
        texto, nuevo, novedades, reparto = (intentar(f, datos, fallos) for f in
                                            (carpeta.al_abrir, deteccion.al_abrir, deteccion.novedades, metodo.al_abrir))
        texto = "\n".join(t for t in (texto, novedades) if t)
        nota = f"/usr/bin/python3 '{Path(informe.__file__).resolve()}' anotar 'TEXTO'"
        ayuda = f"Si CAMT estorba, se equivoca o le falta algo, anótalo en el momento con: {nota}" if texto else None
        contexto = "\n".join(t for t in (texto, reparto, ayuda, nuevo) if t)
        persona = (["CAMT\n" + texto] if texto else []) + fallos + de_configuracion(datos)
        if contexto or persona:
            decir("SessionStart", contexto=contexto, persona="\n".join(persona))
    elif evento == "mensaje":
        principal.mensaje(datos)
        proteccion.mensaje(datos)
        supuestos.mensaje(datos)
        consejo, nuevo = modelo.mensaje(datos), deteccion.mensaje(datos)
        fallos = []
        lugar = intentar(pasos.donde, datos, fallos)
        persona = (["CAMT: " + consejo] if consejo else []) + fallos + de_configuracion(datos)
        anterior = intentar(pasos.aviso_pendiente, datos, fallos)
        contexto = "\n".join(t for t in (nuevo or consejo, lugar, anterior) if t)
        if contexto or persona:
            decir("UserPromptSubmit", contexto=contexto, persona="\n".join(persona))
    elif evento == "modelo":
        modelo.anotar(datos, datos.get("to_model"))
    elif evento == "fin":
        fallos = []
        if not datos.get("stop_hook_active"):  # si ya se le pidió corregir una vez, no se insiste
            for revisar in (respuestas.al_terminar, supuestos.al_terminar):
                problema = intentar(revisar, datos, fallos)
                if problema:
                    informe.anotar(datos, revisar.__module__, "bloqueo" if problema[0] == "bloquea" else "aviso", QUE[revisar.__module__])
                if problema and problema[0] == "bloquea":
                    print("\n".join([problema[1], *de_configuracion(datos)]), file=sys.stderr)
                    return 2
        texto = intentar(pasos.al_terminar, datos, fallos)
        if texto:
            informe.anotar(datos, "pasos", "aviso", texto.split(": ", 1)[-1].split(".")[0].split(" (")[0])
            intentar(lambda d: pasos.guardar_aviso(d, texto), datos, fallos)
        persona = ([texto] if texto else []) + fallos + de_configuracion(datos)
        if persona:
            decir(persona="\n".join(persona))
    elif evento == "antes":
        return resolver("PreToolUse", (metodo.antes, modelo.antes, proteccion.antes, supuestos.antes, carpeta.antes, principal.antes, guardia.antes), datos)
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
    except Exception as e:  # noqa: BLE001
        decir(persona=explicar(e, datos_del_evento))
        codigo = 0
    sys.exit(codigo)
