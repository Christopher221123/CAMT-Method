"""Pruebas de `iniciar` en un proyecto que ya usa Pixi."""
import subprocess
import sys
import unittest

from tests.test_worktrees import ENTORNO, RAIZ, Base


class PixiExistente(Base):
    def iniciar(self):
        r = subprocess.run([sys.executable, str(RAIZ / "camt/iniciar.py"), "--sin-instalar", "--tipo", "otro"], cwd=self.repo,
                           env=ENTORNO, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_no_manda_usar_un_archivo_que_no_existe(self):
        self.escribir("pixi.toml", "[workspace]\n")
        self.iniciar()
        for rel in ("CLAUDE.md", "README.md"):
            texto = (self.repo / rel).read_text(encoding="utf-8")
            self.assertNotIn("scripts/pixi", texto, rel)
            self.assertNotIn("{{", texto, rel)
        self.assertIn("`pixi run", (self.repo / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_sin_pixi_sigue_usando_el_del_proyecto(self):
        self.iniciar()
        self.assertIn("scripts/pixi run", (self.repo / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_dice_cambiado_y_no_creado(self):
        lineas = self.iniciar().splitlines()
        creado = next(l for l in lineas if l.startswith("Creado:"))
        self.assertNotIn(".gitignore", creado)
        self.assertIn("Cambiado: .gitignore", lineas)


if __name__ == "__main__":
    unittest.main()
