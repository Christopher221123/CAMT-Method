"""Pruebas de la revisión de hooks que ya existen en un proyecto."""
import json
import subprocess
import sys
import unittest

from tests.test_worktrees import ENTORNO, RAIZ, Base


class Inventario(Base):
    def setUp(self):
        super().setUp()
        self.casa = self.repo.parent / "casa"
        self.casa.mkdir()

    def correr(self, programa, *a, bien=True):
        r = subprocess.run([sys.executable, str(RAIZ / "camt" / programa), *a], cwd=self.repo, env=dict(ENTORNO, HOME=str(self.casa)),
                           capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, bien, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def hook_propio(self, evento, orden, archivo=".claude/settings.json"):
        p = self.repo / archivo
        datos = json.loads(p.read_text()) if p.exists() else {"hooks": {}}
        datos["hooks"].setdefault(evento, []).append({"matcher": "Bash", "hooks": [{"type": "command", "command": orden}]})
        self.escribir(archivo, json.dumps(datos))

    def linea(self, salida, texto):
        return next((l for l in salida.splitlines() if texto in l), "")

    def test_proyecto_sin_hooks(self):
        salida = self.correr("inventario.py")
        self.assertIn("No hay hooks propios", salida)

    def test_clasifica(self):
        self.escribir("scripts/hooks/guardia.py", "PROHIBIDOS = {'commit', 'push', 'merge'}\n")
        self.escribir("scripts/hooks/supuestos.py", "# NEEDS CLARIFICATION\n")
        self.escribir("scripts/legal/avisar.py", "# avisa\n")
        base = '"$CLAUDE_PROJECT_DIR/scripts/pixi" run --manifest-path "$CLAUDE_PROJECT_DIR/pixi.toml" python "$CLAUDE_PROJECT_DIR/%s"'
        self.hook_propio("PreToolUse", base % "scripts/hooks/guardia.py")
        self.hook_propio("PostToolUse", base % "scripts/hooks/supuestos.py")
        self.hook_propio("PostToolUse", (base % "scripts/legal/avisar.py") + " --hook")
        self.hook_propio("Stop", base % "scripts/no-existe.py")
        salida = self.correr("inventario.py")
        for archivo, estado in (("guardia.py", "REPETIDO"), ("supuestos.py", "REPETIDO"), ("avisar.py", "PROPIO"), ("no-existe.py", "ROTO")):
            self.assertIn(estado, self.linea(salida, archivo), archivo)

    def test_no_confunde_un_archivo_que_solo_nombra_commits(self):
        self.escribir("scripts/estado.py", "# se ejecuta después del commit y del push\n")
        self.hook_propio("Stop", "python3 scripts/estado.py")
        self.assertIn("PROPIO", self.linea(self.correr("inventario.py"), "estado.py"))

    def test_orden_sin_archivo(self):
        self.hook_propio("Stop", "echo listo")
        self.assertIn("PROPIO", self.linea(self.correr("inventario.py"), "echo listo"))

    def test_configuracion_rota_no_detiene_la_revision(self):
        self.escribir(".claude/settings.json", "{roto")
        self.assertIn("ROTO", self.linea(self.correr("inventario.py"), "settings.json"))

    def test_hooks_de_git_sin_conectar(self):
        p = self.escribir(".githooks/pre-commit", "#!/bin/sh\n")
        p.chmod(0o755)
        self.assertIn("SIN CONECTAR", self.linea(self.correr("inventario.py"), "pre-commit"))
        self.git("config", "core.hooksPath", ".githooks")
        self.assertIn("PROPIO", self.linea(self.correr("inventario.py"), "pre-commit"))
        p.chmod(0o644)
        self.assertIn("ROTO", self.linea(self.correr("inventario.py"), "pre-commit"))

    def test_hooks_del_equipo(self):
        (self.casa / ".claude").mkdir()
        (self.casa / ".claude/settings.json").write_text('{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mio"}]}]}}')
        self.assertIn("tu equipo", self.linea(self.correr("inventario.py"), "echo mio"))

    def test_activar_no_duplica_lo_que_ya_existe(self):
        self.escribir("scripts/hooks/guardia.py", "PROHIBIDOS = {'commit', 'push', 'merge'}\n")
        self.hook_propio("PreToolUse", 'python3 "$CLAUDE_PROJECT_DIR/scripts/hooks/guardia.py"')
        self.assertIn("/camt:hooks", self.correr("worktrees.py", "activar"))
        hooks = json.loads((self.repo / ".camt/config.json").read_text())["hooks"]
        self.assertEqual((hooks["git"], hooks["supuestos"]), ("apagado", "bloquea"))

    def test_iniciar_tampoco_duplica(self):
        self.escribir("scripts/hooks/supuestos.py", "# NEEDS CLARIFICATION\n")
        self.hook_propio("PostToolUse", 'python3 "$CLAUDE_PROJECT_DIR/scripts/hooks/supuestos.py"')
        self.correr("iniciar.py", "--sin-instalar", "--tipo", "otro")
        self.assertEqual(json.loads((self.repo / ".camt/config.json").read_text())["hooks"]["supuestos"], "apagado")

    def test_avisa_de_hooks_nuevos_de_camt(self):
        self.escribir(".camt/config.json", '{"hooks": {"carpeta": "bloquea", "git": "apagado"}}')
        salida = self.correr("inventario.py")
        self.assertIn("NUEVO", self.linea(salida, "supuestos"))
        self.assertIn("apagado", self.linea(salida, "  git"))
        self.assertIn("/camt:hooks", self.inicio(self.repo))

    def test_poner(self):
        self.correr("worktrees.py", "activar")
        self.correr("inventario.py", "poner", "git", "avisa")
        config = json.loads((self.repo / ".camt/config.json").read_text())
        self.assertEqual((config["hooks"]["git"], config["hooks"]["carpeta"]), ("avisa", "bloquea"))
        self.correr("inventario.py", "poner", "git", "nada", bien=False)
        self.correr("inventario.py", "poner", "inventado", "avisa", bien=False)


if __name__ == "__main__":
    unittest.main()
