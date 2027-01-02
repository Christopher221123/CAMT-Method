"""Hook 24, Modelo adecuado: recomienda un modelo al empezar cada etapa de Spec Kit.

Claude Code no permite que un hook cambie el modelo de la sesión: lo cambia la persona. Detalle: skills/modelo/SKILL.md.
"""
import re

from comun import configuracion, ficha, modo, raiz_de

ETAPAS = {
    "constitution": ("opus", "son las reglas de todo el proyecto"),
    "specify": ("opus", "un error aquí se repite en todo lo que sigue"),
    "clarify": ("opus", "hay que notar lo que falta"),
    "plan": ("opus", "se decide cómo se construye"),
    "analyze": ("opus", "busca contradicciones entre documentos"),
    "converge": ("opus", "compara el código con la spec"),
    "checklist": ("sonnet", "es una tarea acotada"),
    "tasks": ("sonnet", "ordena un plan que ya está decidido"),
    "implement": ("sonnet", "las tareas ya están definidas"),
}
ORDEN = re.compile(r"\s*/(?:[\w-]+:)?speckit[-.](\w+)")


def anotar(datos, nuevo):
    raiz = raiz_de(datos.get("cwd") or ".")
    if raiz and nuevo and configuracion(raiz) is not None:
        ficha(raiz, "modelo-" + str(datos.get("session_id"))).write_text(str(nuevo), encoding="utf-8")


def antes(datos):
    """La etapa que lanza Claude como skill, que la persona no escribe."""
    if datos.get("tool_name") != "Skill":
        return None
    skill = str((datos.get("tool_input") or {}).get("skill") or "")
    consejo = _consejo(datos, ORDEN.match("/" + skill))
    return ("avisa", consejo + " Díselo a la persona en tu respuesta.") if consejo else None


def mensaje(datos):
    return _consejo(datos, ORDEN.match(datos.get("prompt") or ""))


def _consejo(datos, m):
    raiz = raiz_de(datos.get("cwd") or ".") if m and m.group(1) in ETAPAS else None
    if not raiz or modo(configuracion(raiz), "modelo") == "apagado":
        return None
    ideal, motivo = ETAPAS[m.group(1)]
    nota = ficha(raiz, "modelo-" + str(datos.get("session_id")))
    actual = nota.read_text(encoding="utf-8") if nota.is_file() else ""
    if ideal in actual:
        return None
    usas = re.search(r"(opus|sonnet|haiku)", actual)
    return (f"Para esta etapa recomiendo {ideal.capitalize()}: {motivo}."
            + (f" Ahora usas {usas.group(1).capitalize()}." if usas else "")
            + " Puedes cambiarlo en el selector de modelo; conviene hacerlo en una sesión nueva. Si no, sigo con el actual.")
