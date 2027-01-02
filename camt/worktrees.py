#!/usr/bin/env python3
"""Trabajar en dos ramas a la vez, cada una en su carpeta.

  activar             prepara el proyecto para usar los hooks de camt
  crear NOMBRE        crea la rama NOMBRE en ../<proyecto>-worktrees/NOMBRE (una barra pasa a guion)
  crear NOMBRE --claude   lo mismo en .claude/worktrees/, donde Claude puede entrar sin pedir permiso
  crear NOMBRE --desde RAMA   la rama sale de RAMA y vuelve a ella; tarea/NNN-x/parte ya sale de feat/NNN-x
  lista               muestra las carpetas, sus ramas, sus cambios y sus puertos
  revisar NOMBRE      dice qué se perdería al borrar esa carpeta. Nunca borra
"""
import json
import re
import shutil
import sys
from pathlib import Path

from comun import TAREA, Aviso, carpetas, git, origen, puertos, raiz_de, rama_principal, trabajo_ajeno
from inventario import aviso_repetidos, inicial
from pasos import ignorados

NOMBRE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*(/[A-Za-z0-9][A-Za-z0-9_-]*)*")
NUMERO = re.compile(r"(\d{3,})-")
FORMATO = re.compile(r"(feat/)?\d{3,}-[\w-]+|tarea/\d{3,}-[\w-]+/[\w-]+|prueba-[\w-]+")


def activar(raiz):
    p = raiz / ".camt" / "config.json"
    if p.exists():
        print("Este proyecto ya estaba activado. No cambié su configuración.")
        return 0
    p.parent.mkdir(exist_ok=True)
    config, repetidos = inicial(raiz)
    p.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Creado {p}. Inclúyelo en un commit para que llegue a todas las ramas.")
    if repetidos:
        print(aviso_repetidos(repetidos))
    return 0


def specs_por_numero(raiz):
    """{número: nombres} de las specs que hay en cualquier rama y en las carpetas abiertas."""
    nombres = set()
    for ref in git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes", en=raiz).splitlines():
        nombres.add(ref.rsplit("/", 1)[-1])
        nombres.update(r.rsplit("/", 1)[-1] for r in git("ls-tree", "--name-only", ref, "specs/", en=raiz).splitlines())
    for c in carpetas(raiz):
        nombres.update(p.name for p in (c["ruta"] / "specs").glob("*") if p.is_dir())
    usados = {}
    for n in nombres:
        m = NUMERO.match(n)
        if m:
            usados.setdefault(int(m.group(1)), set()).add(n)
    return usados


def copiar_locales(origen, destino):
    """Copia los archivos que git ignora y el proyecto necesita: los de .worktreeinclude o, si no hay, .env."""
    lista = origen / ".worktreeinclude"
    regla = ["--exclude-from=" + str(lista)] if lista.is_file() else ["--exclude=/.env"]
    copiados = []
    for rel in git("ls-files", "--others", "--ignored", "-z", *regla, en=origen).split("\0"):
        de, a = origen / rel, destino / rel
        if not rel or de.is_symlink() or not de.is_file() or a.exists() or not git("check-ignore", "--", rel, en=origen):
            continue
        a.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(de), str(a))
        copiados.append(rel)
    return copiados


def comparte_base(origen, destino, copiados):
    """Si algún .env copiado llevaría a las dos carpetas a la misma base de datos. No muestra sus valores."""
    for rel in copiados:
        if not Path(rel).name.startswith(".env"):
            continue
        texto = (destino / rel).read_text(encoding="utf-8", errors="replace")
        if str(origen) in texto or re.search(r"^\s*(DB_CONNECTION\s*=\s*[\"']?(mysql|mariadb|pgsql|sqlsrv)|DATABASE_URL\s*=\s*[\"']?(mysql|postgres))", texto, re.M):
            return True
    return False


def ocultar_a_git(raiz):
    """Que las carpetas de Claude no aparezcan como cambios. Solo en este equipo: no modifica el .gitignore."""
    p = Path(raiz, git("rev-parse", "--git-common-dir", en=raiz)) / "info" / "exclude"
    texto = p.read_text(encoding="utf-8") if p.is_file() else ""
    if ".claude/worktrees/" not in texto.splitlines():
        p.parent.mkdir(exist_ok=True)
        p.write_text(texto + ("" if not texto or texto.endswith("\n") else "\n") + ".claude/worktrees/\n", encoding="utf-8")


def crear(raiz, nombre, para_claude=False, desde_rama=None):
    if not NOMBRE.fullmatch(nombre):
        raise Aviso("El nombre solo puede llevar letras sin tilde, números, guiones y barras. Ejemplo: 004-lectura-en-voz")
    lista = carpetas(raiz)
    principal = lista[0]["ruta"]
    abierta = next((c for c in lista if c["rama"] == nombre), None)
    if abierta:
        raise Aviso(f"La rama {nombre} ya está abierta en {abierta['ruta']}.")
    corto = nombre.rsplit("/", 1)[-1]
    numero = NUMERO.match(corto)
    if numero:
        usados = specs_por_numero(raiz)
        otros = usados.get(int(numero.group(1)), set()) - {corto}
        if otros:
            raise Aviso(f"El número {numero.group(1)} ya lo usa {', '.join(sorted(otros))}. El siguiente libre es {max(usados) + 1:03d}.")
    junto = principal / ".claude" / "worktrees" if para_claude else principal.parent / (principal.name + "-worktrees")
    destino = junto / nombre.replace("/", "-")
    if destino.exists():
        raise Aviso(f"Ya existe {destino}. No lo toqué.")
    existe = git("rev-parse", "--verify", "-q", "refs/heads/" + nombre, en=raiz)
    tarea = TAREA.fullmatch(nombre)
    base = desde_rama or ("feat/" + tarea.group(1) if tarea else rama_principal(raiz))
    if not existe and not git("rev-parse", "--verify", "-q", "refs/heads/" + base, en=raiz) and (desde_rama or tarea):
        raise Aviso(f"No existe la rama {base}. Créala primero: {nombre} sale de ella y vuelve a ella.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    if para_claude:
        ocultar_a_git(raiz)
    if existe:
        git("worktree", "add", str(destino), nombre, en=raiz, falla=True)
        desde = "la rama que ya existía"
    elif git("rev-parse", "--verify", "-q", "refs/remotes/origin/" + nombre, en=raiz):
        git("worktree", "add", "--track", "-b", nombre, str(destino), "origin/" + nombre, en=raiz, falla=True)
        desde = "la rama que estaba en GitHub"
    else:
        git("worktree", "add", "--no-track", "-b", nombre, str(destino), base, en=raiz, falla=True)
        git("config", f"branch.{nombre}.camt-origen", base, en=raiz, falla=True)
        desde = base
    copiados = copiar_locales(principal, destino)
    persona, claude = puertos(destino)
    print(f"Carpeta:  {destino}\nRama:     {nombre} (parte de {desde})\nPuertos:  {persona} para ti, {claude} para Claude")
    if copiados:
        print("Copiado:  " + ", ".join(copiados))
    if comparte_base(principal, destino, copiados):
        print("Atención: el .env copiado apunta a la misma base de datos que la carpeta principal. Cámbialo antes de probar.")
    if (destino / ".gitmodules").exists():
        print("Atención: este proyecto usa submódulos y hay que descargarlos en la carpeta nueva.")
    atras = git("rev-list", "--count", f"{base}..origin/{base}", en=raiz)
    if desde == base and atras not in ("", "0"):
        print(f"Atención: tu {base} está {atras} commits por detrás de la última copia descargada de GitHub.")
    if not existe and not FORMATO.fullmatch(nombre):
        print("Atención: el formato de las ramas es feat/NNN-nombre, tarea/NNN-nombre/parte o prueba-nombre.")
    print("Falta:    instalar las dependencias en esa carpeta y " + ("entrar con EnterWorktree." if para_claude else "abrirla en Claude."))
    return 0


def mostrar(raiz):
    lista = carpetas(raiz)
    for i, c in enumerate(lista):
        sin = len(git("status", "--porcelain", en=c["ruta"]).splitlines())
        persona, claude = puertos(c["ruta"], lista)
        print(f"{c['rama']}{' (principal)' if i == 0 else ''}\n  {c['ruta']}\n  cambios sin commit: {sin} · puertos: {persona} para ti, {claude} para Claude")
    return 0


def revisar(raiz, nombre):
    lista = carpetas(raiz)
    c = next((c for c in lista[1:] if nombre in (c["rama"], c["ruta"].name)), None)
    if not c:
        raise Aviso(f"No hay otra carpeta con la rama {nombre}. Mira las que hay con «lista».")
    w, base, perder = c["ruta"], origen(raiz, c["rama"]), []
    ajeno = trabajo_ajeno(raiz, c, lista)
    if ajeno:
        perder.append(f"La carpeta es de la rama {ajeno}, pero tiene abierta {c['rama']}: comprueba de qué trabajo es.")
    sucios = [l[3:] for l in git("-c", "core.quotePath=false", "status", "--porcelain", en=w).splitlines()]
    if sucios:
        perder.append("Cambios sin commit: " + ", ".join(sucios[:10]) + (" …" if len(sucios) > 10 else ""))
    n = int(git("rev-list", "--count", f"{base}..HEAD", en=w) or 0)
    if n:
        perder.append(f"{n} commit{'s' if n > 1 else ''} sin unir a {base}. Siguen en la rama aunque borres la carpeta, pero no si borras la rama.")
    locales = ignorados(w)
    if locales:
        perder.append("Archivos que git no guarda: " + ", ".join(locales[:10]) + (" …" if len(locales) > 10 else ""))
    print(f"{w}")
    if perder:
        print("Antes de borrarla, revisa:\n  - " + "\n  - ".join(perder))
        return 1
    print(f"No tiene nada pendiente. La persona puede borrar la carpeta desde su aplicación de git; la rama se conserva.")
    return 0


def main(args):
    raiz = raiz_de(Path.cwd())
    try:
        if not raiz:
            raise Aviso("Esta carpeta no es un repositorio de git.")
        if args == ["activar"]:
            return activar(raiz)
        if args == ["lista"]:
            return mostrar(raiz)
        if args[:1] == ["crear"] and len(args) >= 2:
            resto, desde = args[2:], None
            if "--desde" in resto[:-1]:
                i = resto.index("--desde")
                desde, resto = resto[i + 1], resto[:i] + resto[i + 2:]
            if resto in ([], ["--claude"]):
                return crear(raiz, args[1], bool(resto), desde)
        if len(args) == 2 and args[0] == "revisar":
            return revisar(raiz, args[1])
        print(__doc__.strip(), file=sys.stderr)
    except Aviso as e:
        print(e, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
