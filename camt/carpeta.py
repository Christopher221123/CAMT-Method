"""Hook 22, Carpeta correcta: ubica la sesión al abrir y evita que Claude escriba en la carpeta de otra rama.

Es un control contra descuidos, no una barrera de seguridad: no analiza lo que hace un script por dentro.
"""
import json
import re
import shlex
import time
from pathlib import Path

from comun import cambiados, carpetas, configuracion, duena, en_uso, ficha, git, modo, origen, puertos, raiz_de, rama_principal, sesion_de, trabajo_ajeno

CAMBIAN = {"rm", "mv", "tee", "truncate", "touch", "chmod", "chown", "rmdir", "mkdir", "unlink"}  # cualquier argumento
COPIAN = {"cp", "rsync", "install", "ln"}  # solo el destino, que va al final
PREFIJOS = {"env", "command", "sudo", "nohup", "time", "exec", "then", "do", "else", "{", "!", "if", "elif", "while", "until",
            "setsid", "builtin"}
# Programas que ejecutan otra orden: cuáles de sus opciones llevan un valor aparte.
ENVOLTORIOS = {"timeout": {"-s", "-k", "--signal", "--kill-after"}, "nice": {"-n", "--adjustment"}, "ionice": {"-c", "-n", "-p"},
               "stdbuf": {"-i", "-o", "-e"}, "xargs": {"-n", "-P", "-L", "-I", "-d", "-E", "-s", "-a"}, "env": {"-u", "--unset", "-C"},
               "sudo": {"-u", "-g", "-C", "-D"}, "time": set(), "command": set(), "exec": {"-a"}, "nohup": set(), "setsid": set()}
GIT_LEE = {"status", "log", "diff", "show", "branch", "rev-parse", "ls-files", "ls-tree", "blame", "grep", "fetch", "remote",
           "config", "worktree", "merge-base", "rev-list", "describe", "shortlog", "cat-file", "for-each-ref", "reflog"}
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?\n\s*\2(?=\n|$)", re.S)
REDIRIGE = re.compile(r"(?:\d*|&)>{1,2}\|?(.*)")


# ------------------------------------------------------------ carpeta de la sesión
def carpeta_de_sesion(datos, lista):
    """Dónde trabaja la sesión. Se anota al empezar: ni `cd` ni CLAUDE_PROJECT_DIR sirven para saberlo después."""
    nota = ficha(lista[0]["ruta"], sesion_de(datos))
    if nota.is_file():
        anotada = Path(nota.read_text(encoding="utf-8"))
        if any(c["ruta"] == anotada for c in lista):
            return anotada
    actual = raiz_de(datos.get("cwd") or ".")
    if actual:
        nota.write_text(str(actual), encoding="utf-8")
    return actual


def olvidar(datos):
    """EnterWorktree y ExitWorktree cambian de carpeta a propósito: la siguiente acción anota la nueva."""
    raiz = raiz_de(datos.get("cwd") or ".")
    nota = ficha(raiz, sesion_de(datos)) if raiz else None
    if nota and nota.exists():
        nota.unlink()


# ------------------------------------------------------------ al abrir Claude
def al_abrir(datos):
    raiz = raiz_de(datos.get("cwd") or ".")
    if not raiz:
        return None
    if configuracion(raiz) is None:
        return _hooks_en_otra_rama(raiz)
    if modo(configuracion(raiz), "carpeta") == "apagado":
        return None
    lista = carpetas(raiz)
    for vieja in ficha(raiz, "x").parent.iterdir():
        if time.time() - vieja.stat().st_mtime > 30 * 86400:
            vieja.unlink()
    if datos.get("source") in ("startup", "clear", "fork"):
        olvidar(datos)
    mia = carpeta_de_sesion(datos, lista)
    persona, claude = puertos(mia, lista)
    rama = next(c["rama"] for c in lista if c["ruta"] == mia)
    vuelve = origen(raiz, rama)
    texto = [f"Carpeta: {mia}", f"Rama: {rama}" + ("" if vuelve == rama else f" (sale de y vuelve a {vuelve})"), f"Spec activa: {_spec(mia) or 'ninguna'}",
             f"Puertos: {persona} para el servidor de la persona, {claude} para el de Claude"]
    ajeno = trabajo_ajeno(raiz, next(c for c in lista if c["ruta"] == mia), lista)
    if ajeno:
        texto.append(f"Atención: esta carpeta es de la rama {ajeno}, pero tiene abierta {rama}. Díselo a la persona antes de trabajar.")
    if not (mia / ".camt" / "config.json").is_file():
        texto.append(f"Esta rama no tiene configuración de CAMT: usa la de {rama_principal(raiz)}.")
    otras = [c for c in lista if c["ruta"] != mia]
    if otras:
        texto.append("Otras carpetas de este repositorio, donde no debes escribir:")
        base = rama_principal(raiz)
        propios = cambiados(mia, base)
        for c in otras:
            texto.append(f"  - {c['rama']}: {c['ruta']}")
            comunes = sorted(propios & cambiados(c["ruta"], base))
            if comunes:
                texto.append(f"    Las dos cambian los mismos archivos, y habrá que resolverlo al unirlas: {', '.join(comunes[:8])}"
                             + (f" y {len(comunes) - 8} más" if len(comunes) > 8 else ""))
    return "\n".join(texto)


def _spec(raiz):
    try:
        return json.loads((raiz / ".specify" / "feature.json").read_text(encoding="utf-8")).get("feature_directory")
    except (OSError, ValueError, AttributeError):
        return None


def _hooks_en_otra_rama(raiz):
    for ref in git("for-each-ref", "--format=%(refname:short)", "refs/heads", en=raiz).splitlines():
        if git("ls-tree", "--name-only", ref, ".camt/config.json", en=raiz):
            return f"Los hooks de camt no actúan en esta rama: su configuración está en la rama {ref}. Avísale a la persona."
    return None


# ------------------------------------------------------------ antes de actuar
def antes(datos):
    """(modo, motivo) si la acción escribe en otra carpeta del repositorio; None si puede seguir."""
    cwd = Path(datos.get("cwd") or ".")
    raiz = raiz_de(cwd)
    if not raiz or not en_uso(raiz) and configuracion(raiz) is None:
        return None
    lista = carpetas(raiz)
    if not lista:
        return None
    mia = carpeta_de_sesion(datos, lista)
    como = modo(configuracion(mia), "carpeta")
    if como == "apagado":
        return None
    entrada = datos.get("tool_input") or {}
    ruta = entrada.get("file_path") or entrada.get("notebook_path")
    if ruta:
        ajena = _ajena(cwd / ruta, mia, lista)
        return (como, _motivo(ajena, mia)) if ajena else None
    for orden, donde in ordenes(entrada.get("command") or "", cwd):
        if _borra_worktree(orden):
            return como, ("Mover o borrar una carpeta de trabajo lo hace la persona. Usa «worktrees.py revisar NOMBRE» para decirle "
                          "qué se perdería.")
        for destino in escribe_en(orden, donde):
            ajena = _ajena(destino, mia, lista)
            if ajena:
                return como, _motivo(ajena, mia)
    return None


def _ajena(ruta, mia, lista):
    c = duena(ruta, lista)
    return c if c and c["ruta"] != mia else None


def _motivo(ajena, mia):
    return (f"Esa carpeta es de otra rama ({ajena['rama']}): {ajena['ruta']}\nEsta sesión trabaja en {mia}. Haz el cambio aquí; "
            "si de verdad va en la otra, dile a la persona que abra Claude en esa carpeta. Leer sí se puede.")


def _desenvolver(orden):
    """La orden que de verdad se ejecuta, sin lo que va delante: «timeout 60 git push» es «git push»."""
    while orden:
        programa = orden[0].rsplit("/", 1)[-1]
        if re.match(r"\w+=", orden[0]) or orden[0] in PREFIJOS and programa not in ENVOLTORIOS:
            orden = orden[1:]
            continue
        if programa not in ENVOLTORIOS:
            break
        con_valor, resto = ENVOLTORIOS[programa], orden[1:]
        while resto and resto[0].startswith("-"):
            resto = resto[2 if resto[0] in con_valor else 1:]
        if programa == "timeout":
            resto = resto[1:]  # la duración
        if programa == "xargs" and resto:
            resto = resto + ["{}"]  # lo que llegue por la entrada se añade al final
        orden = resto
    return orden


def _sustituciones(comando):
    """Lo que la terminal ejecuta dentro de `…` o $(…). Entre comillas simples no ejecuta nada."""
    i, simples, dobles = 0, False, False
    while i < len(comando):
        c = comando[i]
        if simples:
            simples = c != "'"
        elif c == "\\":
            i += 1
        elif c == '"':
            dobles = not dobles
        elif c == "'" and not dobles:
            simples = True
        elif c == "`":
            fin = comando.find("`", i + 1)
            if fin > 0:
                yield comando[i + 1:fin]
                i = fin
        elif comando.startswith("$(", i) and not comando.startswith("$((", i):
            nivel, fin = 1, i + 2
            while fin < len(comando) and nivel:
                nivel += {"(": 1, ")": -1}.get(comando[fin], 0)
                fin += 1
            yield comando[i + 2:fin - 1 if not nivel else fin]
            i = fin - 1
        i += 1


def ordenes(comando, cwd, nivel=0):
    """Cada orden simple con la carpeta donde se ejecuta, siguiendo los `cd`."""
    comando = HEREDOC.sub(lambda m: m.group(3) + "\n", comando)
    if nivel < 4:
        for dentro in _sustituciones(comando):
            yield from ordenes(dentro, cwd, nivel + 1)
    lex = shlex.shlex(comando.replace("\n", " ; "), posix=True, punctuation_chars=";&|()<>")
    lex.whitespace_split = True
    lex.commenters = ""
    try:
        palabras = list(lex)
    except ValueError:  # comillas sin cerrar: la terminal tampoco lo ejecutaría
        return
    actual = []
    for p in palabras + [";"]:
        if p and set(p) <= set(";&|()"):
            actual = _desenvolver(actual)
            if actual:
                if actual[0] == "cd":
                    cwd = cwd / Path(actual[1] if len(actual) > 1 else "~").expanduser()
                else:
                    yield actual, cwd
            actual = []
        else:
            actual.append(p)


def escribe_en(orden, cwd):
    """Las rutas que la orden modifica."""
    args, i = [], 0
    while i < len(orden):
        m = REDIRIGE.fullmatch(orden[i])
        if m or orden[i] in (">&", "&>", "&>>"):
            destino = (m.group(1) if m else "") or (orden[i + 1] if i + 1 < len(orden) else "")
            i += 1 if m and m.group(1) else 2
            if destino and not re.fullmatch(r"&?\d+|&?-|/dev/.*", destino):
                yield cwd / Path(destino).expanduser()
            continue
        args.append(orden[i])
        i += 1
    if not args:
        return
    programa, resto = args[0].rsplit("/", 1)[-1], args[1:]
    if programa == "git":
        donde, sub = cwd, None
        while resto:
            if resto[0] == "-C" and len(resto) > 1:
                donde, resto = donde / Path(resto[1]).expanduser(), resto[2:]
            elif resto[0] == "-c":
                resto = resto[2:]
            elif resto[0].startswith("-"):
                resto = resto[1:]
            else:
                sub = resto[0]
                break
        if sub and sub not in GIT_LEE:
            yield donde
        return
    rutas = [a for a in resto if not a.startswith("-")]
    if programa in COPIAN:
        rutas = rutas[-1:]
    elif programa == "sed":
        rutas = rutas if any(re.match(r"-[a-zA-Z]*i|--in-place", a) for a in resto) else []
    elif programa not in CAMBIAN:
        rutas = []
    for r in rutas:
        yield cwd / Path(r).expanduser()


def _borra_worktree(orden):
    if orden[0].rsplit("/", 1)[-1] != "git" or "worktree" not in orden:
        return False
    return orden[orden.index("worktree") + 1:][:1] in (["remove"], ["prune"], ["move"])
