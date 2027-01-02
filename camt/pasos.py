#!/usr/bin/env python3
"""Hook 25, Pasos de git: dice qué toca en cada rama y qué se puede borrar. Solo lee; no usa internet.

  pasos.py          explica cada rama
  pasos.py --json   lo mismo, para programas
"""
import json
import re
import sys
import time
from pathlib import Path

from comun import SE_REINSTALA, Aviso, carpetas, configuracion, ficha, git, modo, origen, persona, raiz_de, rama_principal, trabajo_ajeno


def _lista(archivos, tope=5):
    return ", ".join(archivos[:tope]) + (f" y {len(archivos) - tope} más" if len(archivos) > tope else "")


def _cuenta(n, palabra):
    return f"{n} {palabra}{'' if n == 1 else 's'}"


def ignorados(carpeta):
    """Archivos que git no guarda y no se pueden volver a instalar."""
    todos = git("ls-files", "--others", "--ignored", "--exclude-standard", "--directory", "-z", en=carpeta).split("\0")
    return [i for i in todos if i and not SE_REINSTALA & set(Path(i).parts)]


def _numero(*args, en):
    return int(git("rev-list", "--count", *args, en=en) or 0)


def _tareas(raiz, rama):
    texto = git("show", f"{rama}:specs/{rama.rsplit('/', 1)[-1]}/tasks.md", en=raiz)
    return len(re.findall(r"^\s*- \[ \]", texto, re.M))


def _union(raiz, base, rama):
    """(ya está todo en base, archivos que chocarían). Sirve también si se unió juntando los commits en uno.

    Los choques son None si este git no puede saberlo: «merge-tree --write-tree» existe desde git 2.38."""
    if git("merge-base", "--is-ancestor", rama, base, en=raiz, codigo=True) == 0:
        return True, []
    if git("merge-tree", "--write-tree", "--name-only", "--no-messages", base, rama, en=raiz, codigo=True) not in (0, 1):
        return False, None
    salida = git("merge-tree", "--write-tree", "--name-only", "--no-messages", base, rama, en=raiz, siempre=True).splitlines()
    if len(salida) > 1:
        return False, [a for a in salida[1:] if a]
    return bool(salida) and salida[0] == git("rev-parse", base + "^{tree}", en=raiz), []


def _tuvo_trabajo(raiz, base, rama):
    punta = git("rev-parse", rama, en=raiz)
    if punta not in git("rev-list", "--first-parent", base, en=raiz).split():
        return True
    return any(": commit" in l for l in git("reflog", "show", rama, en=raiz).splitlines())


def sin_consultar(raiz):
    """Horas desde la última consulta a GitHub que funcionó: 0 si es reciente, None si no consta."""
    comun = Path(raiz, git("rev-parse", "--git-common-dir", en=raiz))
    # git vacía FETCH_HEAD al empezar: si sigue vacío, el fetch falló. Un push también deja constancia, en logs.
    pruebas = [p for p in [comun / "FETCH_HEAD", *comun.glob("worktrees/*/FETCH_HEAD")] if p.is_file() and p.stat().st_size]
    pruebas += [p for p in (comun / "logs/refs/remotes").rglob("*") if p.is_file()]
    return int((time.time() - max(p.stat().st_mtime for p in pruebas)) / 3600) if pruebas else None


def de_rama(raiz, rama, base, lista):
    """Qué toca en una rama. Añade las advertencias que cambian la respuesta."""
    p = _paso(raiz, rama, base, lista)
    if git("remote", en=raiz) and p["paso"] in ("nada", "merge", "borrar"):
        horas = sin_consultar(raiz)
        if horas != 0:
            cuando = "no consta que se haya consultado GitHub" if horas is None else f"hace {horas} h que no se consulta GitHub"
            p["explica"] = (f"No hay nada pendiente aquí, pero {cuando}." if p["paso"] == "nada" else f"{p['explica']} Ojo: {cuando}.") + " Haz fetch antes de decidir."
    carpeta = next((c for c in lista if c["rama"] == rama), None)
    ajeno = trabajo_ajeno(raiz, carpeta, lista) if carpeta else None
    if ajeno:
        aviso = f"La carpeta {carpeta['ruta'].name} es de la rama {ajeno}, pero tiene abierta {rama}."
        if p["paso"] in ("empezar", "borrar", "rescatar"):
            p.update(paso="descolocada", explica=aviso + f" Vuelve a abrir {ajeno} en ella antes de borrar nada.")
        else:
            p["explica"] += " Ojo: " + aviso
        p.update(borrar_carpeta=False, borrar_rama=False)
    return p


def _pendientes(raiz, rama):
    """Ramas que salieron de `rama` y todavía no volvieron a ella."""
    ramas = git("for-each-ref", "--format=%(refname:short)", "refs/heads", en=raiz).splitlines()
    return [r for r in ramas if r != rama and origen(raiz, r) == rama and not _union(raiz, rama, r)[0]]


def _paso(raiz, rama, base, lista):
    carpeta = next((c for c in lista if c["rama"] == rama), None)
    principal = bool(carpeta) and carpeta["ruta"] == lista[0]["ruta"]
    donde = carpeta["ruta"] if carpeta else None
    hay_github = bool(git("remote", en=raiz))
    remota = git("rev-parse", "--abbrev-ref", rama + "@{upstream}", en=raiz)
    con_pr = hay_github and bool((configuracion(raiz) or {}).get("pr"))  # a la principal solo se une por Pull Request

    def paso(cual, explica, borrar_carpeta=False, borrar_rama=False):
        return {"rama": rama, "carpeta": str(donde) if donde else None, "paso": cual, "explica": explica,
                "borrar_carpeta": borrar_carpeta and bool(donde) and not principal, "borrar_rama": borrar_rama}

    sucios = [l[3:] for l in git("-c", "core.quotePath=false", "status", "--porcelain", en=donde).splitlines()] if donde else []
    if sucios:
        return paso("commit", f"Haz commit cuando lo hayas probado: {_cuenta(len(sucios), 'archivo')} con cambios ({_lista(sucios)}).")
    delante = _numero(f"{remota}..{rama}", en=raiz) if remota else 0
    detras = _numero(f"{rama}..{remota}", en=raiz) if remota else 0
    if rama == base:
        if detras:
            return paso("pull", f"Haz pull: GitHub tiene {_cuenta(detras, 'commit')} que aquí faltan.")
        if delante and con_pr:
            return paso("rama", f"No hagas push de {base}: este proyecto une por Pull Request. Pasa {_cuenta(delante, 'commit')} a una rama nueva.")
        if delante or (hay_github and not remota):
            return paso("push", "Haz push: " + (f"{_cuenta(delante, 'commit')} todavía no están en GitHub." if delante else "esta rama todavía no está en GitHub."))
        return paso("nada", "Está al día.")

    destino = origen(raiz, rama)  # a dónde vuelve: main, o la rama de la que salió
    hijas = _pendientes(raiz, rama)
    unida, choques = _union(raiz, destino, rama)
    if unida and hijas:
        return paso("seguir", f"No la borres todavía: faltan por unir a ella {_lista(hijas)}.")
    if unida and not _tuvo_trabajo(raiz, destino, rama):
        return paso("empezar", "Está recién creada, sin commits. Trabaja en ella o bórrala si ya no la necesitas.", True, True)
    if unida:
        if hay_github and _paso(raiz, destino, base, lista)["paso"] in ("push", "pull"):
            return paso("esperar", f"Ya está unida a {destino}, pero no la borres todavía: primero sube {destino} a GitHub.")
        if principal:
            return paso("cambiar", f"Ya está unida. Cambia la carpeta principal a {destino} y después borra la rama.")
        locales = ignorados(donde) if donde else []
        if locales:
            return paso("rescatar", f"Ya está unida, pero su carpeta tiene archivos que git no guarda: {_lista(locales)}. Copia los que "
                        "quieras conservar antes de borrarla.")
        return paso("borrar", f"Ya está unida a {destino}. Puedes borrar " + ("la carpeta y después la rama." if donde else "la rama."), True, True)
    if detras:
        return paso("pull", f"Haz pull en esta rama: GitHub tiene {_cuenta(detras, 'commit')} que aquí faltan.")
    if hay_github and (not remota or delante):
        return paso("push", "Haz push de esta rama para tener copia en GitHub" + (f": faltan {_cuenta(delante, 'commit')}." if delante else ": todavía no está publicada."))
    if choques is None:
        return paso("revisar", "No la unas todavía: no pude comprobar si hay choques. Hace falta git 2.38 o superior; actualízalo "
                    f"antes de unirla a {destino}.")
    if choques:
        return paso("choque", f"No la unas todavía. Une {destino} a esta rama y resuelve los choques aquí: {_lista(choques)}.")
    faltan = _tareas(raiz, rama)
    if faltan:
        return paso("seguir", f"No la unas todavía: queda{'n' if faltan > 1 else ''} {_cuenta(faltan, 'tarea')} sin terminar en tasks.md.")
    if hijas:
        return paso("seguir", f"No la unas todavía: faltan por unir a ella {_lista(hijas)}.")
    if con_pr and destino == base:
        return paso("pr", f"Si ya la probaste, abre un Pull Request hacia {base} y únelo en GitHub. Si ya lo uniste, haz Fetch y Pull en {base}.")
    return paso("merge", f"Si ya la probaste, haz merge de esta rama en {destino}. No la borres antes.")


def todas(raiz):
    lista, base = carpetas(raiz), rama_principal(raiz)
    ramas = git("for-each-ref", "--format=%(refname:short)", "refs/heads", en=raiz).splitlines()
    return [de_rama(raiz, r, base, lista) for r in sorted(ramas, key=lambda r: (r != base, r))]


def _pendiente(raiz, datos):
    return ficha(raiz, "aviso-" + str(datos.get("session_id")))


def guardar_aviso(datos, texto):
    """El aviso de fin de respuesta solo lo ve la persona: se guarda para dárselo a Claude en el siguiente pedido."""
    raiz = raiz_de(datos.get("cwd") or ".")
    if raiz:
        _pendiente(raiz, datos).write_text(texto, encoding="utf-8")


def aviso_pendiente(datos):
    raiz = raiz_de(datos.get("cwd") or ".")
    if not raiz or (datos.get("prompt") or "").lstrip().startswith("<") or configuracion(raiz) is None:
        return None
    nota = _pendiente(raiz, datos)
    if not nota.is_file():
        return None
    texto = nota.read_text(encoding="utf-8")
    nota.unlink()
    return (f"Al terminar tu respuesta anterior CAMT avisó: «{texto}». {persona(configuracion(raiz))} quizá no lo vio: "
            "si sigue valiendo, díselo en tu respuesta.")


def donde(datos):
    """Para que Claude sepa, y diga, en qué rama se trabaja y a dónde vuelve."""
    raiz = raiz_de(datos.get("cwd") or ".")
    if not raiz or modo(configuracion(raiz), "pasos") == "apagado":
        return None
    rama = git("branch", "--show-current", en=raiz)
    if not rama or rama == rama_principal(raiz):  # en la principal no hay con qué confundirse
        return None
    return f"Rama actual: {rama}, que sale de y vuelve a {origen(raiz, rama)}. Nómbrala cuando hables de cambios, commits o merge."


def al_terminar(datos):
    """Aviso para la persona cuando cambia lo que toca hacer en su rama."""
    raiz = raiz_de(datos.get("cwd") or ".")
    if not raiz or modo(configuracion(raiz), "pasos") == "apagado":
        return None
    rama = git("branch", "--show-current", en=raiz)
    if not rama or not git("rev-parse", "--verify", "-q", "refs/heads/" + rama, en=raiz):
        return None
    p = de_rama(raiz, rama, rama_principal(raiz), carpetas(raiz))
    # Compartida entre sesiones: el mismo paso sobre el mismo commit se dice una vez, y se recuerda a las 12 horas.
    nota = ficha(raiz, "pasos-" + re.sub(r"\W", "-", rama))
    clave = f"{p['paso']} {git('rev-parse', 'HEAD', en=raiz)}"
    dichos = nota.read_text(encoding="utf-8").splitlines() if nota.is_file() else []
    if clave in dichos and time.time() - nota.stat().st_mtime < 12 * 3600:
        return None
    nota.write_text("\n".join([*dichos[-20:], clave]), encoding="utf-8")
    return None if p["paso"] in ("nada", "empezar") else f"Git · {rama}: {p['explica']}"


def main(args):
    try:
        raiz = raiz_de(Path.cwd())
        if not raiz:
            raise Aviso("Esta carpeta no es un repositorio de git.")
        pasos = todas(raiz)
    except Aviso as e:
        print(e, file=sys.stderr)
        return 1
    if args == ["--json"]:
        print(json.dumps(pasos, ensure_ascii=False))
        return 0
    si = {True: "sí", False: "no"}
    for p in pasos:
        print(f"{p['rama']}\n  {p['explica']}")
        if p["rama"] != rama_principal(raiz):
            print(f"  ¿Borrar? carpeta: {si[p['borrar_carpeta']] if p['carpeta'] else 'no tiene'} · rama: {si[p['borrar_rama']]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
