"""Pruebas de las ramas por niveles: main → feat/NNN-nombre → tarea/NNN-nombre/parte."""
import json
import subprocess
import sys
import unittest

from tests.test_worktrees import ENTORNO, RAIZ, Base

FEAT, TAREA = "feat/005-acceso", "tarea/005-acceso/login"


class Niveles(Base):
    def setUp(self):
        super().setUp()
        self.activar()

    def crear(self, nombre, **k):
        self.camt("crear", nombre, **k)
        return self.hermanas / nombre.replace("/", "-")

    def pasos(self, rama):
        r = subprocess.run([sys.executable, str(RAIZ / "camt/pasos.py"), "--json"], cwd=self.repo, env=ENTORNO, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return next(p for p in json.loads(r.stdout) if p["rama"] == rama)

    def commit(self, carpeta, archivo):
        self.escribir(archivo, archivo, en=carpeta)
        self.guardar(archivo, en=carpeta)

    def niveles(self):
        feat = self.crear(FEAT)
        self.commit(feat, "feat.py")
        tarea = self.crear(TAREA)
        return feat, tarea

    def test_la_tarea_sale_de_su_feat_y_vuelve_ahi(self):
        feat, tarea = self.niveles()
        self.assertTrue((tarea / "feat.py").is_file())
        self.assertEqual(tarea.name, "tarea-005-acceso-login")
        self.assertEqual(self.git("config", f"branch.{TAREA}.camt-origen"), FEAT)
        self.commit(tarea, "login.py")
        self.assertIn(f"merge de esta rama en {FEAT}", self.pasos(TAREA)["explica"])
        self.git("merge", "-q", "--no-ff", TAREA, en=feat)
        p = self.pasos(TAREA)
        self.assertEqual((p["paso"], p["borrar_rama"]), ("borrar", True), p)
        self.assertIn(FEAT, p["explica"])

    def test_la_feat_no_se_une_con_tareas_pendientes(self):
        _, tarea = self.niveles()
        self.commit(tarea, "login.py")
        p = self.pasos(FEAT)
        self.assertEqual((p["paso"], p["borrar_rama"]), ("seguir", False), p)
        self.assertIn(TAREA, p["explica"])

    def test_tarea_sin_su_feat_no_se_crea(self):
        self.assertIn(FEAT, self.camt("crear", TAREA, bien=False))

    def test_desde_otra_rama(self):
        self.git("branch", "DDP")
        self.camt("crear", "006-roles", "--desde", "DDP")
        self.assertEqual(self.git("config", "branch.006-roles.camt-origen"), "DDP")
        self.camt("crear", "007-x", "--desde", "no-existe", bien=False)

    def test_si_claude_la_crea_con_git_se_sabe_por_el_nombre(self):
        self.niveles()
        self.git("branch", "tarea/005-acceso/roles", FEAT)
        self.commit(self.crear("tarea/005-acceso/roles"), "roles.py")
        self.assertIn(FEAT, self.pasos("tarea/005-acceso/roles")["explica"])

    def test_siempre_se_dice_en_que_rama_se_trabaja(self):
        _, tarea = self.niveles()
        r = self.hook("mensaje", tarea, prompt="sigue")
        contexto = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn(TAREA, contexto)
        self.assertIn(FEAT, contexto)
        self.assertIn(f"vuelve a {FEAT}", self.inicio(tarea))


if __name__ == "__main__":
    unittest.main()
