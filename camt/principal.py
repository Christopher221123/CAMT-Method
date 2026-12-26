"""Hook 26, Fuera de main: Claude trabaja en su propia rama y no en la principal.

La persona puede permitirlo para un solo pedido si empieza su mensaje, o una línea de él, con «permito main».
"""
import re
from pathlib import Path

from carpeta import escribe_en, ordenes
from comun import carpetas, configuracion, duena, ficha, git, modo, raiz_de, rama_principal

PERMISO = re.compile(r"^\s*permito main\b", re.I | re.M)


def _permiso(raiz, datos):
    return ficha(raiz, "permiso-" + str(datos.get("session_id")))


def mensaje(datos):
    """Guarda el permiso de este pedido y retira el del anterior. Los avisos automáticos, que empiezan con «<», no cuentan."""
    texto, raiz = datos.get("prompt") or "", raiz_de(datos.get("cwd") or ".")
    permite = bool(PERMISO.search(texto))
    # El permiso se guarda aunque el proyecto no use CAMT todavía: puede activarse en este mismo pedido.
    if not raiz or texto.lstrip().startswith("<") or not permite and configuracion(raiz) is None:
        return
    nota = _permiso(raiz, datos)
    if permite:
        nota.write_text("sí", encoding="utf-8")
    elif nota.exists():
        nota.unlink()


def antes(datos):
    cwd = Path(datos.get("cwd") or ".")
    raiz = raiz_de(cwd)
    como = modo(configuracion(raiz), "principal") if raiz else "apagado"
    if como == "apagado" or _permiso(raiz, datos).exists():
        return None
    entrada = datos.get("tool_input") or {}
    ruta = entrada.get("file_path") or entrada.get("notebook_path")
    if ruta:
        destinos = [cwd / ruta]
    else:  # las órdenes de git las cuida el hook «git»; crear una rama es justo lo que se busca
        destinos = [d for orden, donde in ordenes(entrada.get("command") or "", cwd)
                    if orden[0].rsplit("/", 1)[-1] != "git" for d in escribe_en(orden, donde)]
    if not destinos:
        return None
    base, lista = rama_principal(raiz), carpetas(raiz)
    for destino in destinos:
        c = duena(destino, lista)
        if c and c["rama"] == base and not git("check-ignore", "--", str(destino), en=c["ruta"]):
            return como, (f"No trabajes directo en {base}. Usa la skill camt:worktree: crea tu rama con «crear NOMBRE --claude», entra con "
                          "EnterWorktree y sigue ahí; no hace falta pedir permiso. Lo que esté sin commit aquí no pasa a la rama nueva: "
                          f"si lo necesitas, dilo. Solo la persona puede permitir {base}, escribiendo «permito main» en su pedido.")
    return None
