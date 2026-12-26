"""Pruebas del hook que evita que Claude trabaje en la rama principal."""
import unittest

from tests.test_worktrees import Base


class Principal(Base):
    def setUp(self):
        super().setUp()
        self.escribir(".camt/config.json", '{"persona": "Ana", "hooks": {"principal": "bloquea"}}')
        self.guardar("activa")

    def decir(self, texto, sesion="s1"):
        self.assertEqual(self.hook("mensaje", self.repo, prompt=texto, sesion=sesion).returncode, 0)

    def test_bloquea_en_main_y_dice_como_seguir(self):
        r = self.hook("antes", self.repo, tool_name="Edit", tool_input={"file_path": str(self.repo / "app.py")})
        self.assertEqual(r.returncode, 2)
        self.assertIn("--claude", r.stderr)
        self.assertEqual(self.editar(self.repo, self.repo / "nuevo/archivo.py"), 2)

    def test_deja_trabajar_en_otra_rama_o_worktree(self):
        w = self.crear("001-portada")
        self.assertEqual(self.editar(w, w / "app.py"), 0)
        self.git("switch", "-qc", "otra")
        self.assertEqual(self.editar(self.repo, self.repo / "app.py", sesion="s2"), 0)

    def test_deja_lo_que_no_es_del_proyecto(self):
        self.assertEqual(self.editar(self.repo, self.repo.parent / "fuera.txt"), 0)
        self.assertEqual(self.editar(self.repo, self.repo / ".env"), 0)

    def test_terminal(self):
        for orden in ("rm app.py", "echo x > app.py", "sed -i s/1/2/ app.py", "mkdir -p src && touch src/a.py"):
            self.assertEqual(self.bash(self.repo, orden), 2, orden)
        for orden in ("cat app.py", "git switch -c 004-voz", "git worktree add ../x -b x", "git fetch", "ls > /dev/null", "cp app.py /tmp/x"):
            self.assertEqual(self.bash(self.repo, orden), 0, orden)

    def test_permiso_solo_para_ese_pedido(self):
        self.decir("permito main: cambia el título")
        self.assertEqual(self.editar(self.repo, self.repo / "app.py"), 0)
        self.assertEqual(self.editar(self.repo, self.repo / "app.py", agent_id="a1"), 0)
        self.assertEqual(self.editar(self.repo, self.repo / "app.py", sesion="s2"), 2)
        self.decir("<task-notification>terminó</task-notification>")
        self.assertEqual(self.editar(self.repo, self.repo / "app.py"), 0)
        self.decir("ahora otra cosa")
        self.assertEqual(self.editar(self.repo, self.repo / "app.py"), 2)

    def test_el_permiso_vale_aunque_camt_se_active_en_ese_mismo_pedido(self):
        config = self.repo / ".camt/config.json"
        texto = config.read_text()
        config.unlink()
        self.decir("permito main\n\nactiva CAMT aquí")
        config.write_text(texto)
        self.assertEqual(self.editar(self.repo, self.repo / "app.py"), 0)
        self.decir("ahora otra cosa")
        self.assertEqual(self.editar(self.repo, self.repo / "app.py"), 2)

    def test_sin_camt_ni_permiso_no_deja_rastro(self):
        (self.repo / ".camt/config.json").unlink()
        self.decir("hola")
        self.assertFalse((self.repo / ".git/camt").exists())

    def test_no_se_confunde_con_el_permiso(self):
        for texto in ("no permito main", "¿qué hace permito main?", "<doc>\npermito main\n</doc>"):
            self.decir(texto)
            self.assertEqual(self.editar(self.repo, self.repo / "app.py"), 2, texto)

    def test_proyecto_recien_creado_sin_commits(self):
        n = self.repo.parent / "nuevo"
        n.mkdir()
        self.git("init", "-q", "-b", "main", en=n)
        self.escribir(".camt/config.json", '{"hooks": {"principal": "bloquea"}}', en=n)
        self.assertEqual(self.editar(n, n / "README.md"), 0)


if __name__ == "__main__":
    unittest.main()
