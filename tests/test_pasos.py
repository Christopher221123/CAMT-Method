"""Pruebas de la guía de git: qué hacer ahora y qué se puede borrar."""
import json
import subprocess
import sys
import unittest

from tests.test_worktrees import ENTORNO, RAIZ, Base


class Pasos(Base):
    def setUp(self):
        super().setUp()
        self.activar()
        self.remoto = self.repo.parent / "remoto.git"
        self.git("clone", "-q", "--bare", str(self.repo), str(self.remoto))
        self.git("remote", "add", "origin", str(self.remoto))
        self.git("fetch", "-q")
        self.git("branch", "-q", "-u", "origin/main", "main")

    def pasos(self, rama):
        r = subprocess.run([sys.executable, str(RAIZ / "camt/pasos.py"), "--json"], cwd=self.repo, env=ENTORNO, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return next(p for p in json.loads(r.stdout) if p["rama"] == rama)

    def con_commit(self, nombre="001-portada", archivo="nuevo.py"):
        w = self.crear(nombre)
        self.escribir(archivo, nombre, en=w)
        self.guardar("trabajo", en=w)
        return w

    def comprobar(self, rama, paso, carpeta=False, borrar=False):
        p = self.pasos(rama)
        self.assertEqual((p["paso"], p["borrar_carpeta"], p["borrar_rama"]), (paso, carpeta, borrar), p)
        return p

    def test_todo_al_dia(self):
        self.comprobar("main", "nada")

    def test_commit(self):
        self.escribir("app.py", "x = 9\n")
        self.comprobar("main", "commit")

    def test_push_de_main(self):
        self.escribir("app.py", "x = 9\n")
        self.guardar("cambio")
        self.comprobar("main", "push")

    def test_pull_de_main(self):
        self.escribir("app.py", "x = 9\n")
        self.guardar("cambio")
        self.git("push", "-q", "origin", "main")
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.comprobar("main", "pull")

    def test_rama_recien_creada(self):
        self.crear("001-portada")
        self.comprobar("001-portada", "empezar", True, True)

    def test_rama_nueva_con_cambios(self):
        self.escribir("a.py", "", en=self.crear("001-portada"))
        self.comprobar("001-portada", "commit")

    def test_publicar_y_luego_unir(self):
        w = self.con_commit()
        self.comprobar("001-portada", "push")
        self.git("push", "-q", "-u", "origin", "001-portada", en=w)
        self.comprobar("001-portada", "merge")

    def test_sin_github_pasa_directo_a_unir(self):
        self.git("remote", "remove", "origin")
        self.con_commit()
        self.comprobar("001-portada", "merge")

    def test_tareas_pendientes(self):
        w = self.con_commit(archivo="specs/001-portada/tasks.md")
        self.escribir("specs/001-portada/tasks.md", "- [x] T001\n- [ ] T002\n", en=w)
        self.guardar("tareas", en=w)
        self.git("push", "-q", "-u", "origin", "001-portada", en=w)
        self.assertIn("1 tarea", self.comprobar("001-portada", "seguir")["explica"])

    def test_choques(self):
        w = self.con_commit(archivo="app.py")
        self.git("push", "-q", "-u", "origin", "001-portada", en=w)
        self.escribir("app.py", "otra cosa\n")
        self.guardar("en main")
        self.git("push", "-q", "origin", "main")
        self.assertIn("app.py", self.comprobar("001-portada", "choque")["explica"])

    def test_unida_pero_main_sin_subir(self):
        self.con_commit()
        self.git("merge", "-q", "--no-ff", "-m", "une", "001-portada")
        self.comprobar("main", "push")
        self.comprobar("001-portada", "esperar")

    def test_unida_y_subida(self):
        for modo in ("--no-ff", "--ff-only", "--squash"):
            with self.subTest(modo):
                nombre = {"--no-ff": "001-a", "--ff-only": "002-b", "--squash": "003-c"}[modo]
                self.con_commit(nombre, nombre + ".py")
                self.git("merge", "-q", modo, nombre)
                if modo == "--squash":
                    self.git("commit", "-qm", "junta")
                self.git("push", "-q", "origin", "main")
                self.comprobar(nombre, "borrar", True, True)

    def test_no_borrar_la_carpeta_con_archivos_que_git_no_guarda(self):
        w = self.con_commit()
        self.git("merge", "-q", "001-portada")
        self.git("push", "-q", "origin", "main")
        self.escribir("notas.txt", "mías", en=w)
        self.assertIn("notas.txt", self.comprobar("001-portada", "rescatar")["explica"])

    def test_rama_unida_abierta_en_la_carpeta_principal(self):
        self.git("switch", "-qc", "001-portada")
        self.escribir("n.py", "")
        self.guardar("n")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "001-portada")
        self.git("push", "-q", "origin", "main")
        self.git("switch", "-q", "001-portada")
        self.comprobar("001-portada", "cambiar")

    def test_hook_al_terminar_avisa_una_vez_por_cambio(self):
        fin = lambda: self.hook("fin", self.repo).stdout
        self.assertEqual(fin(), "")
        self.escribir("app.py", "x = 9\n")
        self.assertIn("commit", json.loads(fin())["systemMessage"])
        self.escribir("app.py", "x = 10\n")
        self.assertEqual(fin(), "")
        self.guardar("cambio")
        self.assertIn("push", json.loads(fin())["systemMessage"])


class Ayudantes(Base):
    def test_un_ayudante_trabaja_en_su_propio_worktree(self):
        self.activar()
        self.inicio(self.repo)
        w = self.repo / ".claude/worktrees/agente"
        self.git("worktree", "add", "-q", "-b", "agente", str(w))
        self.assertEqual(self.editar(w, w / "app.py", agent_id="a1"), 0)
        self.assertEqual(self.editar(w, self.repo / "app.py", agent_id="a1"), 2)
        self.assertEqual(self.editar(self.repo, w / "app.py"), 2)

    def test_claude_puede_crear_rama_y_worktree(self):
        self.activar()
        self.inicio(self.repo)
        for orden in ("git worktree add ../x -b x", "git switch -c 004-voz", "git branch 004-voz", "git fetch --prune"):
            self.assertEqual(self.bash(self.repo, orden), 0, orden)


if __name__ == "__main__":
    unittest.main()
