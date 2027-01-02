"""Pruebas de `pasos` con un git que no sabe detectar choques (anterior a 2.38)."""
import unittest
from unittest import mock

from tests.test_worktrees import RAIZ, Base

import sys

sys.path.insert(0, str(RAIZ / "camt"))
import comun  # noqa: E402
import pasos  # noqa: E402


class GitViejo(Base):
    def setUp(self):
        super().setUp()
        self.git("switch", "-qc", "001-portada")
        self.escribir("app.py", "x = 2\n")
        self.guardar("rama")
        self.git("switch", "-q", "main")
        self.escribir("app.py", "x = 3\n")
        self.guardar("main avanza")

    def paso(self):
        real = comun.git

        def viejo(*args, en, **k):  # un git anterior a 2.38 no entiende «merge-tree --write-tree»
            if args[0] == "merge-tree":
                return 129 if k.get("codigo") else ""
            return real(*args, en=en, **k)

        with mock.patch.object(pasos, "git", viejo):
            return pasos.de_rama(self.repo, "001-portada", "main", comun.carpetas(self.repo))

    def test_no_aconseja_unir_sin_saber_si_hay_choques(self):
        p = self.paso()
        self.assertEqual(p["paso"], "revisar", p)
        self.assertIn("2.38", p["explica"])
        self.assertFalse(p["borrar_rama"])


if __name__ == "__main__":
    unittest.main()
