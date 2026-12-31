#!/usr/bin/env python3
"""Registro de lo que pasa al usar CAMT, para mejorar el método. Vive en .git/camt: es de este equipo y nunca se sube.

  informe.py [--desde AAAA-MM-DD]   resume bloqueos, avisos, fallos y notas
  informe.py anotar "TEXTO"         añade un problema o una idea
"""
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from comun import DISPONIBLES, Aviso, configuracion, en_uso, estado, git, mal_escritos, modo, raiz_de, version

NOMBRE = {"guardia": "git"}  # el archivo del hook «git»
TOPE = 1_000_000


def anotar(datos, hook, tipo, que):
    """Guarda un hecho. Nunca la orden ni el contenido, que podrían llevar claves. Si falla, no molesta."""
    try:
        raiz = raiz_de(datos.get("cwd") or ".")
        if not raiz or not (raiz / ".camt").is_dir() and not en_uso(raiz):
            return
        p = estado(raiz) / "bitacora.jsonl"
        if p.is_file() and p.stat().st_size > TOPE:
            lineas = p.read_text(encoding="utf-8").splitlines()
            p.write_text("\n".join(lineas[len(lineas) // 2:]) + "\n", encoding="utf-8")
        hecho = {"fecha": datetime.now().isoformat(timespec="seconds"), "hook": NOMBRE.get(hook, hook), "tipo": tipo,
                 "rama": git("branch", "--show-current", en=raiz), "herramienta": datos.get("tool_name") or "", "que": que}
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(hecho, ensure_ascii=False) + "\n")
    except Exception:  # noqa: BLE001  el registro es una ayuda: no debe parar nada
        pass


def leer(raiz, desde=""):
    p = estado(raiz) / "bitacora.jsonl"
    hechos = []
    for linea in p.read_text(encoding="utf-8").splitlines() if p.is_file() else []:
        try:
            h = json.loads(linea)
        except ValueError:
            continue
        if h.get("fecha", "") >= desde:
            hechos.append(h)
    return hechos


def mostrar(raiz, desde):
    config, hechos = configuracion(raiz), leer(raiz, desde)
    print(version())
    print("Hooks: " + ", ".join(f"{h} {modo(config, h)}" for h in DISPONIBLES))
    for texto in mal_escritos:
        print("Atención: " + texto)
    if not hechos:
        print("Registro sin nada anotado" + (f" desde {desde}." if desde else "."))
        return 0
    print(f"\nDel {hechos[0]['fecha'][:10]} al {hechos[-1]['fecha'][:10]}")
    for (hook, tipo), n in Counter((h["hook"], h["tipo"]) for h in hechos).most_common():
        print(f"  {hook:<12}{tipo:<10}{n}")
    print("\nLo último:")
    for h in hechos[-40:]:
        print(f"  {h['fecha'][5:16].replace('T', ' ')}  {h['hook']} · {h['tipo']} · {h['rama']}: {h['que']}")
    return 0


def main(args):
    try:
        raiz = raiz_de(Path.cwd())
        if not raiz or configuracion(raiz) is None:
            raise Aviso("Este proyecto no usa CAMT.")
        if len(args) == 2 and args[0] == "anotar" and args[1].strip():
            estado(raiz)
            anotar({"cwd": str(raiz)}, "nota", "nota", " ".join(args[1].split())[:600])
            print("Anotado.")
            return 0
        if not args or len(args) == 2 and args[0] == "--desde":
            return mostrar(raiz, args[1] if args else "")
        print(__doc__.strip(), file=sys.stderr)
    except Aviso as e:
        print(e, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
