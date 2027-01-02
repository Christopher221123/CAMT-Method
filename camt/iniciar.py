#!/usr/bin/env python3
"""Prepara la carpeta actual con CAMT Method: Pixi, Spec Kit y hooks. Nunca reemplaza un archivo que ya existe.

  iniciar.py --tipo web|escritorio|dotfiles|otro [--nombre "Mi app"] [--persona "Ana"] [--sin-instalar]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

from comun import Aviso, git, raiz_de
from inventario import aviso_repetidos, inicial

PLANTILLAS = Path(__file__).resolve().parents[1] / "plantillas"
IGNORAR = [".claude/worktrees/", ".pixi/*", "!.pixi/config.toml", ".tools/", ".env", ".DS_Store", "__pycache__/", ".claude/settings.local.json"]


def identificador(nombre):
    plano = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plano.lower()).strip("-") or "proyecto"


def usa_pixi(raiz):
    pyproject = raiz / "pyproject.toml"
    return (raiz / "pixi.toml").exists() or pyproject.is_file() and "[tool.pixi" in pyproject.read_text(encoding="utf-8")


def pixi_de(raiz):
    """La orden de Pixi del proyecto: la suya o la del equipo."""
    return "scripts/pixi" if (raiz / "scripts/pixi").exists() else shutil.which("pixi")


def preparar(raiz, tipo, nombre, persona):
    hechos, estaban = [], []
    config, repetidos = inicial(raiz, persona=persona, tipo=tipo)

    def escribir(rel, texto, ejecutable=False):
        p = raiz / rel
        if p.exists():
            estaban.append(rel)
            return
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")
        if ejecutable:
            p.chmod(0o755)
        hechos.append(rel)

    ya_pixi = usa_pixi(raiz)
    propio = not ya_pixi or (raiz / "scripts/pixi").exists()  # si no, las guías no pueden mandar a un archivo que no existe
    specs = "specs/       # qué se construye, su plan y sus tareas"
    valores = {"nombre": nombre, "identificador": identificador(nombre), "persona": persona,
               "pixi": "scripts/pixi" if propio else "pixi",
               "gui": "\nPara verlas en una ventana:\n\n```bash\nscripts/pixi-gui\n```\n" if propio else "",
               "arbol": f"├── {specs}\n└── scripts/     # pixi del proyecto" if propio else f"└── {specs}"}
    for rel in (() if ya_pixi else ("pixi.toml",)) + ("README.md", "CLAUDE.md"):
        texto = (PLANTILLAS / rel).read_text(encoding="utf-8")
        escribir(rel, re.sub(r"\{\{(\w+)\}\}", lambda m: valores[m.group(1)], texto))
    if ya_pixi:
        print("Este proyecto ya usa Pixi: respeté su configuración.")
    for rel in () if ya_pixi else ("pixi", "pixi-gui"):
        escribir("scripts/" + rel, (PLANTILLAS / rel).read_text(encoding="utf-8"), True)
    escribir(".camt/config.json", json.dumps(config, indent=2, ensure_ascii=False) + "\n")

    cambiados = []
    p = raiz / ".gitignore"
    actual = p.read_text(encoding="utf-8") if p.exists() else ""
    faltan = [l for l in IGNORAR if l not in actual.splitlines()]
    if faltan:
        separador = "" if not actual else "\n" if actual.endswith("\n") else "\n\n"
        p.write_text(actual + separador + "# Entorno local y secretos\n" + "\n".join(faltan) + "\n", encoding="utf-8")
        (cambiados if actual else hechos).append(".gitignore")
    return hechos, estaban, cambiados, aviso_repetidos(repetidos) if ".camt/config.json" in hechos else ""


def main():
    p = argparse.ArgumentParser(description="Prepara la carpeta actual con CAMT Method")
    p.add_argument("--tipo", required=True, choices=("web", "escritorio", "dotfiles", "otro"))
    p.add_argument("--nombre")
    p.add_argument("--persona", default="la persona")
    p.add_argument("--sin-instalar", action="store_true", help="no descarga Pixi ni Spec Kit")
    a = p.parse_args()
    aqui = Path.cwd().resolve()
    if aqui in (Path.home().resolve(), Path(aqui.anchor)):
        raise Aviso("Esta es tu carpeta personal. Crea una carpeta para el proyecto y ejecútalo ahí.")
    raiz = raiz_de(aqui)
    if raiz and raiz != aqui:
        raise Aviso(f"Esta carpeta está dentro de otro repositorio: {raiz}. Ejecútalo en su carpeta principal o fuera de él.")
    if not raiz:
        git("init", "-q", "-b", "main", en=aqui, falla=True)
    hechos, estaban, cambiados, repetidos = preparar(aqui, a.tipo, a.nombre or aqui.name, a.persona)
    print("Creado: " + (", ".join(hechos) or "nada"))
    if cambiados:
        print("Cambiado: " + ", ".join(cambiados))
    if estaban:
        print("Ya existía y no lo toqué: " + ", ".join(estaban))
    if repetidos:
        print(repetidos)
    if a.sin_instalar:
        return 0
    if (aqui / ".specify").exists():
        print("Spec Kit ya estaba instalado.")
        return 0
    suyo = "pixi.toml" if (aqui / "pixi.toml").exists() else "pyproject.toml"
    if not re.search(r"spec-kit|specify-cli", (aqui / suyo).read_text(encoding="utf-8")):
        raise Aviso(f'Falta Spec Kit en el Pixi de este proyecto. Añade spec-kit = "==1.5.1" a sus dependencias en {suyo} y repite.')
    pixi = pixi_de(aqui)
    if not pixi:
        raise Aviso("Este proyecto usa Pixi, pero no encontré el programa. Instálalo o abre la terminal donde funcione, y repite.")
    print("Instalando Pixi y Spec Kit dentro del proyecto. La primera vez tarda unos minutos.", flush=True)
    r = subprocess.run([pixi, "run", "specify", "init", "--here", "--force", "--integration", "claude", "--script", "sh",
                        "--ignore-agent-tools"], cwd=str(aqui), stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if r.returncode or not (aqui / ".specify").is_dir():
        raise Aviso("Spec Kit no se pudo instalar. Lo demás sí quedó listo; puedes repetir esta orden.\n" + (r.stderr + r.stdout)[-1500:])
    print("Listo: Pixi y Spec Kit instalados. Falta que la persona haga el primer commit.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Aviso as e:
        print(e, file=sys.stderr)
        sys.exit(1)
