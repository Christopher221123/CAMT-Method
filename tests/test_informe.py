"""Pruebas del registro de problemas y su informe."""
import json
import subprocess
import sys

from tests import test_worktrees
from tests.test_worktrees import ENTORNO, RAIZ


class Informe(test_worktrees.Base):
    def informe(self, *a, en=None, bien=True):
        r = subprocess.run([sys.executable, str(RAIZ / "camt/informe.py"), *a], cwd=en or self.repo, env=ENTORNO, capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, bien, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def registro(self):
        p = self.repo / ".git/camt/bitacora.jsonl"
        return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []

    def test_anota_cada_bloqueo_sin_guardar_la_orden(self):
        self.activar()
        self.bash(self.repo, "TOKEN=abc123 git push https://usuario:clave@sitio/x")
        (hecho,) = self.registro()
        self.assertEqual((hecho["hook"], hecho["tipo"], hecho["rama"]), ("git", "bloqueo", "main"))
        texto = json.dumps(hecho)
        self.assertNotIn("abc123", texto)
        self.assertNotIn("clave", texto)

    def test_lo_permitido_no_se_anota(self):
        self.activar()
        self.bash(self.repo, "git status")
        self.assertEqual(self.registro(), [])

    def test_sin_camt_no_deja_rastro(self):
        self.bash(self.repo, "git push")
        self.assertFalse((self.repo / ".git/camt").exists())

    def test_nota_a_mano_compartida_entre_worktrees(self):
        self.activar()
        w = self.crear("001-portada")
        self.informe("anotar", "el aviso de merge llegó tarde", en=w)
        self.assertIn("el aviso de merge llegó tarde", self.informe())
        self.informe("anotar", "", bien=False)

    def test_resumen(self):
        self.activar()
        for _ in range(3):
            self.bash(self.repo, "git push")
        salida = self.informe()
        self.assertRegex(salida, r"git\s+bloqueo\s+3")
        self.assertRegex(salida, r"CAMT Method \d")
        self.assertIn("sin nada anotado", self.informe("--desde", "2999-01-01"))

    def test_los_fallos_internos_tambien_se_anotan(self):
        self.activar()
        self.escribir(".camt/config.json", "{roto")
        self.assertEqual(self.editar(self.repo, self.repo / "app.py"), 2)  # rota, sigue protegiendo
        self.assertIn("fallo", [h["tipo"] for h in self.registro()])

    def test_al_abrir_dice_como_anotar(self):
        self.activar()
        r = json.loads(self.hook("inicio", self.repo, source="startup").stdout)
        self.assertIn("informe.py", r["hookSpecificOutput"]["additionalContext"])
        self.assertNotIn("informe.py", r["systemMessage"])
