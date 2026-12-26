"""Pruebas de los hooks git, supuestos y modelo, y del inicio de proyectos (sin internet)."""
import json
import re
import subprocess
import sys
import unittest

from tests.test_worktrees import ENTORNO, RAIZ, Base


class Hooks(Base):
    def setUp(self):
        super().setUp()
        self.escribir(".camt/config.json", json.dumps({"persona": "Ana", "hooks": {
            "carpeta": "bloquea", "git": "bloquea", "supuestos": "bloquea", "modelo": "avisa"}}))

    def test_git_lo_hace_la_persona(self):
        for orden in ("git commit -m x", "git add . && git commit -m x", "git push", "git -C . merge otra", "git branch -D x",
                      "gh pr create", "git reset --hard", "git checkout main", "cd . && git stash", "/usr/bin/git pull"):
            self.assertEqual(self.bash(self.repo, orden), 2, orden)
        for orden in ("git status", "git log --oneline", "git switch -c 004-voz", "git checkout -b 004-voz", "git branch 004-voz",
                      "git branch --list", "git stash list", "git tag", "gh pr view 3", "echo 'git commit'", "git diff main"):
            self.assertEqual(self.bash(self.repo, orden), 0, orden)

    def test_solo_puede_leer_y_crear_ramas_o_worktrees(self):
        for orden in ("gh repo delete x/y --yes", "gh repo edit --visibility public", "gh repo create x", "gh api -X DELETE repos/x/y",
                      "gh api repos/x/y/issues -f title=x", "gh api --method=POST repos/x", "gh issue create -t x", "gh release create v1",
                      "gh secret set X", "gh workflow run x", "gh auth token", "git remote add o u", "git remote set-url o u",
                      "git config user.name x", "git config --global core.editor vi", "git worktree remove x", "git worktree add -B main x",
                      "git fetch origin main:main", "git notes add -m x", "git branch -f main", "git inventado",
                      "bash -c 'git push'", "sh -lc 'cd x && git commit -m y'", "eval 'git push'", "git -c a.b=c push"):
            self.assertEqual(self.bash(self.repo, orden), 2, orden)
        for orden in ("gh repo view", "gh issue list", "gh run view 3 --log", "gh auth status", "gh api repos/x/y", "gh --version",
                      "gh search repos hooks", "git remote -v", "git remote get-url origin", "git config user.name", "git config --get user.name",
                      "git config --list", "git worktree add ../x -b x", "git worktree list", "git fetch --prune origin", "git --version",
                      "git merge-base a b", "git ls-remote origin", "bash -c 'git status'", "git clone https://x/y z", "git"):
            self.assertEqual(self.bash(self.repo, orden), 0, orden)

    def test_git_nombra_a_la_persona(self):
        r = self.hook("antes", self.repo, tool_name="Bash", tool_input={"command": "git push"})
        self.assertIn("Ana", r.stderr)

    def supuestos(self, texto, nombre="spec.md"):
        p = self.escribir("specs/001-voz/" + nombre, texto)
        return self.hook("despues", self.repo, tool_name="Write", tool_input={"file_path": str(p)})

    def test_supuestos(self):
        malo = "# Spec\n\n## Assumptions\n\n- Hay internet siempre.\n"
        r = self.supuestos(malo)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Hay internet", r.stderr)
        self.assertEqual(self.supuestos("## Notas\n\nSe asume que hay red.\n", "plan.md").returncode, 2)
        self.assertEqual(self.supuestos("Falta [NEEDS CLARIFICATION: idioma]\n").returncode, 2)
        self.assertEqual(self.supuestos(malo.replace("siempre.", "siempre (confirmado por Ana, 2026-12-25).")).returncode, 0)
        self.assertEqual(self.supuestos("## Assumptions\n\n- Ninguno.\n").returncode, 0)
        self.assertEqual(self.supuestos(malo, "tasks.md").returncode, 0)

    def pedir(self, texto, **k):
        r = self.hook("mensaje", k.pop("cwd", self.repo), prompt=texto, **k)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_modelo_por_etapa(self):
        self.inicio(self.repo, model="claude-sonnet-5-6")
        self.assertIn("Opus", self.pedir("/speckit-plan con Laravel"))
        self.assertEqual(self.pedir("/speckit-implement"), "")
        self.assertEqual(self.pedir("explica /speckit-plan"), "")

    def test_modelo_sigue_los_cambios(self):
        self.inicio(self.repo, model="claude-sonnet-5-6")
        self.hook("modelo", self.repo, to_model="claude-opus-5-6")
        self.assertEqual(self.pedir("/speckit-plan"), "")

    def test_modelo_desconocido_tambien_recomienda(self):
        self.assertIn("Opus", self.pedir("/speckit-specify algo", sesion="nueva"))


class Deteccion(Base):
    def pedir(self, texto):
        r = self.hook("mensaje", self.repo, prompt=texto)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_detecta_el_inicio(self):
        for t in ("vamos a iniciar un proyecto", "Quiero empezar un proyecto nuevo de recetas", "creemos una página web para mi tía",
                  "Iniciemos el proyecto", "necesito crear una aplicación de escritorio"):
            self.assertIn("camt:iniciar", self.pedir(t), t)

    def test_no_se_confunde(self):
        for t in ("explica este proyecto", "crea una función en el proyecto", "inicia el servidor del proyecto", "arregla la página",
                  "<task-notification>iniciar un proyecto</task-notification>"):
            self.assertEqual(self.pedir(t), "", t)

    def test_calla_si_ya_usa_el_metodo(self):
        self.activar()
        self.assertEqual(self.pedir("vamos a iniciar un proyecto"), "")

    def test_repositorio_vacio(self):
        nuevo = self.repo.parent / "nuevo"
        nuevo.mkdir()
        self.git("init", "-q", en=nuevo)
        self.assertIn("camt:iniciar", self.inicio(nuevo))


class Iniciar(Base):
    def iniciar(self, carpeta, *a, bien=True):
        r = subprocess.run([sys.executable, str(RAIZ / "camt/iniciar.py"), "--sin-instalar", *a], cwd=carpeta, env=ENTORNO,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, bien, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def test_carpeta_vacia(self):
        n = self.repo.parent / "Recetas de Tía"
        n.mkdir()
        self.iniciar(n, "--tipo", "web", "--persona", "Ana")
        for f in ("pixi.toml", "scripts/pixi", "scripts/pixi-gui", "README.md", "CLAUDE.md", ".gitignore", ".camt/config.json", ".git"):
            self.assertTrue((n / f).exists(), f)
        self.assertTrue((n / "scripts/pixi").stat().st_mode & 0o100)
        config = json.loads((n / ".camt/config.json").read_text())
        self.assertEqual((config["persona"], config["tipo"], config["hooks"]["git"]), ("Ana", "web", "bloquea"))
        self.assertIn('name = "recetas-de-tia"', (n / "pixi.toml").read_text())
        self.assertIn("osx-arm64", (n / "pixi.toml").read_text())
        for f in ("README.md", "CLAUDE.md", "pixi.toml"):
            self.assertIsNone(re.search(r"\{\{|\}\}", (n / f).read_text()), f)
        self.assertEqual(self.git("check-ignore", ".env", ".tools/x", ".pixi/envs", en=n).count("\n"), 2)

    def test_no_pisa_nada_y_se_puede_repetir(self):
        self.escribir("README.md", "mío")
        self.escribir("pixi.toml", "[workspace]\nname = 'x'\n")
        self.iniciar(self.repo, "--tipo", "otro")
        ignorar = (self.repo / ".gitignore").read_text()
        self.iniciar(self.repo, "--tipo", "otro")
        self.assertEqual((self.repo / "README.md").read_text(), "mío")
        self.assertEqual((self.repo / "pixi.toml").read_text(), "[workspace]\nname = 'x'\n")
        self.assertEqual((self.repo / ".gitignore").read_text(), ignorar)
        self.assertTrue(ignorar.startswith(".env\n"))

    def test_rechaza_subcarpetas_y_la_carpeta_personal(self):
        sub = self.repo / "sub"
        sub.mkdir()
        self.assertIn("dentro", self.iniciar(sub, "--tipo", "web", bien=False))
        r = subprocess.run([sys.executable, str(RAIZ / "camt/iniciar.py"), "--sin-instalar", "--tipo", "web"], cwd=self.repo.parent,
                           env=dict(ENTORNO, HOME=str(self.repo.parent)), capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)


if __name__ == "__main__":
    unittest.main()
