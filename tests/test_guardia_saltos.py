"""Pruebas de las formas de esconder una orden de git que el hook debe ver."""
import unittest

from tests.test_worktrees import Base


class Saltos(Base):
    def setUp(self):
        super().setUp()
        self.escribir(".camt/config.json", '{"hooks": {"git": "bloquea"}}')
        self.guardar("activa")

    def comprobar(self, codigo, ordenes):
        for orden in ordenes:
            with self.subTest(orden):
                self.assertEqual(self.bash(self.repo, orden), codigo)

    def test_fetch_que_mueve_una_rama_local(self):
        self.comprobar(2, ("git fetch . rama:refs/heads/main", "git fetch . rama:main", "git fetch . 005/x:main",
                           "git fetch . refs/heads/rama:refs/heads/main", "git fetch origin +feat/a:main", "git fetch . HEAD:refs/heads/main"))

    def test_fetch_que_solo_consulta(self):
        self.comprobar(0, ("git fetch", "git fetch --prune origin", "git fetch origin main",
                           "git fetch origin main:refs/remotes/origin/main", "git fetch https://github.com/a/b.git",
                           "git fetch git@github.com:a/b.git", "git fetch ssh://host:22/a.git"))

    def test_dentro_de_una_condicion(self):
        self.comprobar(2, ("if git push; then echo ok; fi", "while git commit -m x; do :; done", "if true; then :; elif git push; then :; fi",
                           "until git push; do sleep 1; done"))

    def test_detras_de_otro_programa(self):
        self.comprobar(2, ("timeout 60 git push", "timeout -s KILL 5m git push", "nice git push", "nice -n 5 git push",
                           "echo main | xargs git push", "xargs -n 1 git push", "echo push | xargs git", "env -i git push",
                           "stdbuf -oL git commit -m x", "setsid git push", "timeout 5 nice git push", "find . -exec git add {} ;"))

    def test_entre_backticks_o_parentesis(self):
        self.comprobar(2, ("echo `git push`", 'echo "salida: `git push`"', 'x="$(git push)"', 'echo "$(echo "$(git commit -m x)")"',
                           "y=$(git push)"))

    def test_lo_que_no_se_ejecuta_no_se_bloquea(self):
        self.comprobar(0, ("echo 'usa `git push`'", "echo 'con $(git push)'", "grep -r 'git push' .", "echo \"\\`git push\\`\"",
                           "timeout 60 git status", "git log | xargs -n 1 echo", "echo x | xargs git log", "echo `git log -1`",
                           "if git diff --quiet; then echo limpio; fi"))


if __name__ == "__main__":
    unittest.main()
