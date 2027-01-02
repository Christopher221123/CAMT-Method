"""Pruebas del formato de los nombres de rama."""
import unittest

from tests.test_worktrees import Base


class NombresDeRama(Base):
    def test_avisa_si_no_sigue_el_formato(self):
        self.assertIn("feat/NNN-nombre", self.camt("crear", "arreglos-varios"))

    def test_no_avisa_con_los_formatos(self):
        for nombre in ("feat/005-acceso", "tarea/005-acceso/login", "006-portada", "prueba-buscador"):
            with self.subTest(nombre):
                self.assertNotIn("feat/NNN-nombre", self.camt("crear", nombre))


if __name__ == "__main__":
    unittest.main()
