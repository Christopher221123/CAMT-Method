"""Hook 28, Un solo método: Spec Kit dirige y superpowers ayuda donde Spec Kit no llega.

Solo actúa en proyectos con Spec Kit y cuando es Claude quien elige la skill. La persona puede escribir cualquiera.
"""
from comun import configuracion, modo, raiz_de

EN_SU_LUGAR = {
    "brainstorming": "crea su propio documento de diseño. Para aclarar la idea usa camt:entender y después /speckit-specify y /speckit-clarify",
    "writing-plans": "crea un plan aparte. Usa /speckit-plan y /speckit-tasks",
    "executing-plans": "hace commits y decide sin preguntar. Usa /speckit-implement",
    "subagent-driven-development": "hace commits y decide sin preguntar. Usa /speckit-implement y reparte las tareas independientes con camt:implementador",
    "using-git-worktrees": "no reparte puertos ni cuida las carpetas de otros trabajos. Usa camt:worktree",
    "finishing-a-development-branch": "une y borra ramas, y eso lo hace la persona. Usa camt:git",
}
REPARTO = """Método de este proyecto: Spec Kit dirige (constitution, specify, clarify, plan, tasks, analyze, implement, converge). No crees specs ni planes fuera de specs/.
superpowers solo ayuda: systematic-debugging si algo falla, test-driven-development al programar, verification-before-completion antes de decir «listo», requesting-code-review con el ayudante camt:revisor y receiving-code-review al recibir correcciones.
Ajustes: los commits los hace la persona aunque una skill los pida; ante una duda se pregunta, no se decide; dos intentos de corrección como máximo; si el error está en la spec o en el plan, se corrige ahí."""


def _dirige_spec_kit(datos):
    raiz = raiz_de(datos.get("cwd") or ".")
    if not raiz or not (raiz / ".specify").is_dir():
        return "apagado"
    return modo(configuracion(raiz), "metodo")


def antes(datos):
    if datos.get("tool_name") != "Skill":
        return None
    plugin, _, skill = str((datos.get("tool_input") or {}).get("skill") or "").rpartition(":")
    if plugin != "superpowers" or skill not in EN_SU_LUGAR:
        return None
    como = _dirige_spec_kit(datos)
    return None if como == "apagado" else (como, f"En este proyecto dirige Spec Kit, y superpowers:{skill} {EN_SU_LUGAR[skill]}.")


def al_abrir(datos):
    return REPARTO if _dirige_spec_kit(datos) != "apagado" else None
