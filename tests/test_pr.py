"""Pruebas del consejo de `pasos` en un proyecto que une por Pull Request («pr»: true)."""
import json
import subprocess
import sys
import unittest

from tests.test_worktrees import ENTORNO, RAIZ, Base


class ConPullRequest(Base):
    def setUp(self):
        super().setUp()
        self.escribir(".camt/config.json", '{"pr": true, "hooks": {"carpeta": "bloquea"}}')
        self.guardar("activa")
        remoto = self.repo.parent / "remoto.git"
        self.git("clone", "-q", "--bare", str(self.repo), str(remoto))
        self.git("remote", "add", "origin", str(remoto))
        self.git("fetch", "-q")
        self.git("branch", "-q", "-u", "origin/main", "main")

    def pasos(self, rama):
        r = subprocess.run([sys.executable, str(RAIZ / "camt/pasos.py"), "--json"], cwd=self.repo, env=ENTORNO, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return next(p for p in json.loads(r.stdout) if p["rama"] == rama)

    def publicada(self, nombre):
        self.git("switch", "-qc", nombre)
        self.escribir(nombre.replace("/", "-") + ".py", "1\n")
        self.guardar(nombre)
        self.git("push", "-q", "-u", "origin", nombre)

    def test_a_main_se_une_con_pull_request(self):
        self.publicada("001-portada")
        p = self.pasos("001-portada")
        self.assertEqual(p["paso"], "pr", p)
        self.assertIn("Pull Request", p["explica"])

    def test_no_aconseja_push_de_main(self):
        self.escribir("app.py", "x = 2\n")
        self.guardar("directo en main")
        p = self.pasos("main")
        self.assertEqual(p["paso"], "rama", p)
        self.assertNotIn("Haz push:", p["explica"])

    def test_entre_niveles_sigue_siendo_merge(self):
        self.publicada("feat/005-acceso")
        self.publicada("tarea/005-acceso/login")
        self.assertEqual(self.pasos("tarea/005-acceso/login")["paso"], "merge")


if __name__ == "__main__":
    unittest.main()
