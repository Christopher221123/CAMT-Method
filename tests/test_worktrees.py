"""Pruebas del hook 22 y de los comandos de worktrees. Cada una usa un repositorio temporal."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ENTORNO = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CLAUDE_"))}
ENTORNO.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, GIT_AUTHOR_NAME="p", GIT_AUTHOR_EMAIL="p@p",
               GIT_COMMITTER_NAME="p", GIT_COMMITTER_EMAIL="p@p")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name).resolve() / "Mi Página"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.escribir(".gitignore", ".env\n.pixi/\nnotas.txt\n")
        self.escribir("app.py", "x = 1\n")
        self.guardar("inicio")
        self.hermanas = self.repo.parent / "Mi Página-worktrees"

    def git(self, *a, en=None):
        r = subprocess.run(["git", *a], cwd=en or self.repo, env=ENTORNO, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def escribir(self, ruta, texto, en=None):
        p = (en or self.repo) / ruta
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")
        return p

    def guardar(self, mensaje, en=None):
        self.git("add", "-A", en=en)
        self.git("commit", "-qm", mensaje, en=en)

    def camt(self, *a, en=None, bien=True):
        r = subprocess.run([sys.executable, str(RAIZ / "camt/worktrees.py"), *a], cwd=en or self.repo, env=ENTORNO,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, bien, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def activar(self):
        self.camt("activar")
        p = self.repo / ".camt/config.json"  # estas pruebas editan main; ese hook tiene las suyas en test_principal.py
        p.write_text(p.read_text().replace('"principal": "bloquea"', '"principal": "apagado"'))
        self.guardar("activa camt")

    def crear(self, nombre, **k):
        self.camt("crear", nombre, **k)
        return self.hermanas / nombre

    def hook(self, evento, cwd, proyecto=None, sesion="s1", **datos):
        datos.update(cwd=str(cwd), session_id=sesion)
        r = subprocess.run([sys.executable, str(RAIZ / "camt/evento.py"), evento], input=json.dumps(datos), cwd=cwd,
                           env=dict(ENTORNO, CLAUDE_PROJECT_DIR=str(proyecto or cwd)), capture_output=True, text=True)
        return r

    def inicio(self, cwd, **k):
        r = self.hook("inicio", cwd, source=k.pop("source", "startup"), **k)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"] if r.stdout else ""

    def editar(self, cwd, ruta, **k):
        return self.hook("antes", cwd, tool_name="Edit", tool_input={"file_path": str(ruta)}, **k).returncode

    def bash(self, cwd, orden, **k):
        return self.hook("antes", cwd, tool_name="Bash", tool_input={"command": orden}, **k).returncode


class Comandos(Base):
    def test_crea_carpeta_y_rama_con_el_mismo_nombre(self):
        w = self.crear("001-portada")
        self.assertTrue((w / "app.py").is_file())
        self.assertEqual(self.git("branch", "--show-current", en=w), "001-portada")

    def test_parte_de_main_aunque_se_este_en_otra_rama(self):
        self.git("switch", "-qc", "otra")
        self.escribir("medio.py", "")
        self.guardar("a medias")
        self.assertFalse((self.crear("001-portada") / "medio.py").exists())

    def test_usa_una_rama_que_ya_existe(self):
        self.git("branch", "001-portada")
        self.assertEqual(self.git("branch", "--show-current", en=self.crear("001-portada")), "001-portada")

    def test_rama_que_solo_esta_en_github(self):
        remoto = self.repo.parent / "remoto.git"
        self.git("clone", "-q", "--bare", str(self.repo), str(remoto))
        self.git("remote", "add", "origin", str(remoto))
        self.git("push", "-q", "origin", "main:002-lector")
        self.git("fetch", "-q", "origin")
        w = self.crear("002-lector")
        self.assertEqual(self.git("rev-parse", "--abbrev-ref", "@{upstream}", en=w), "origin/002-lector")

    def test_desde_un_worktree_crea_junto_al_principal(self):
        a = self.crear("001-portada")
        self.camt("crear", "002-lector", en=a)
        self.assertTrue((self.hermanas / "002-lector").is_dir())

    def test_rechaza_numero_de_spec_repetido(self):
        self.crear("001-portada")
        self.assertIn("002", self.camt("crear", "001-lector", bien=False))
        self.assertFalse((self.hermanas / "001-lector").exists())

    def test_rechaza_numero_usado_en_specs_de_otra_rama(self):
        self.git("switch", "-qc", "otra")
        self.escribir("specs/005-voz/spec.md", "# voz\n")
        self.guardar("spec")
        self.git("switch", "-q", "main")
        self.assertIn("006", self.camt("crear", "005-mapa", bien=False))

    def test_carpeta_para_claude_dentro_del_proyecto(self):
        a = self.crear("001-portada")
        self.camt("crear", "prueba-uno", "--claude", en=a)
        w = self.repo / ".claude/worktrees/prueba-uno"
        self.assertEqual(self.git("branch", "--show-current", en=w), "prueba-uno")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.camt("crear", "prueba-dos", "--claude")
        self.assertEqual((self.repo / ".git/info/exclude").read_text().count(".claude/worktrees/"), 1)

    def test_rama_con_barra(self):
        self.git("branch", "feature/pagos")
        self.camt("crear", "feature/pagos")
        w = self.hermanas / "feature-pagos"
        self.assertEqual(self.git("branch", "--show-current", en=w), "feature/pagos")
        self.assertIn("nada pendiente", self.camt("revisar", "feature/pagos"))

    def test_rechaza_nombres_peligrosos(self):
        for malo in ("../fuera", "-f", "a b", "", "/raiz", "a//b", "a/../b", "a/"):
            self.camt("crear", malo, bien=False)

    def test_copia_env_y_no_lo_que_git_ya_guarda(self):
        self.escribir(".env", "CLAVE=secreta\n")
        salida = self.camt("crear", "001-portada")
        self.assertEqual((self.hermanas / "001-portada/.env").read_text(), "CLAVE=secreta\n")
        self.assertNotIn("secreta", salida)

    def test_worktreeinclude_manda_sobre_env(self):
        self.escribir(".env", "A=1\n")
        self.escribir("notas.txt", "n")
        self.escribir(".worktreeinclude", "notas.txt\n")
        w = self.crear("001-portada")
        self.assertTrue((w / "notas.txt").exists())
        self.assertFalse((w / ".env").exists())

    def test_avisa_si_compartirian_base_de_datos(self):
        self.escribir(".env", f'DB_DATABASE="{self.repo}/base.sqlite"\n')
        self.assertIn("base de datos", self.camt("crear", "001-portada"))

    def test_avisa_si_la_base_es_un_servidor(self):
        self.escribir(".env", "DB_CONNECTION=mysql\n")
        self.assertIn("base de datos", self.camt("crear", "001-portada"))

    def test_puertos_distintos_estables_y_reutilizables(self):
        a, b = self.crear("001-portada"), self.crear("002-lector")
        antes = self.camt("lista")
        for puerto in ("8000", "8001", "8002"):
            self.assertIn(puerto, antes)
        self.assertEqual(antes, self.camt("lista"))
        self.git("worktree", "remove", str(a))
        self.crear("003-voz")
        self.assertIn("8001", self.camt("lista"))
        self.assertTrue(b.is_dir())

    def test_revisar_dice_lo_que_se_perderia_y_no_borra(self):
        w = self.crear("001-portada")
        self.escribir("nuevo.py", "", en=w)
        self.escribir("notas.txt", "mías", en=w)
        self.escribir(".pixi/x", "", en=w)
        salida = self.camt("revisar", "001-portada", bien=False)
        self.assertIn("nuevo.py", salida)
        self.assertIn("notas.txt", salida)
        self.assertNotIn(".pixi", salida)
        self.assertTrue(w.is_dir())

    def test_revisar_avisa_de_commits_sin_unir(self):
        w = self.crear("001-portada")
        self.escribir("nuevo.py", "", en=w)
        self.guardar("algo", en=w)
        self.assertIn("1 commit", self.camt("revisar", "001-portada", bien=False))

    def test_revisar_limpio(self):
        self.crear("001-portada")
        self.assertIn("puede borrar la carpeta", self.camt("revisar", "001-portada"))

    def test_activar_no_pisa_la_configuracion(self):
        self.escribir(".camt/config.json", '{"hooks": {"carpeta": "avisa"}, "otro": 1}')
        self.camt("activar")
        self.assertEqual(json.loads((self.repo / ".camt/config.json").read_text())["otro"], 1)


class Inicio(Base):
    def test_sin_activar_no_dice_nada(self):
        self.assertEqual(self.inicio(self.repo), "")

    def test_fuera_de_git_no_falla(self):
        self.assertEqual(self.inicio(self.repo.parent), "")

    def test_ubica_la_sesion(self):
        self.activar()
        w = self.crear("001-portada")
        self.escribir(".specify/feature.json", '{"feature_directory": "specs/001-portada"}', en=w)
        texto = self.inicio(w)
        for dato in ("001-portada", "specs/001-portada", "8001", "8101", str(self.repo)):
            self.assertIn(dato, texto)

    def test_avisa_de_archivos_en_comun(self):
        self.activar()
        a, b = self.crear("001-portada"), self.crear("002-lector")
        self.escribir("app.py", "x = 2\n", en=a)
        self.guardar("a", en=a)
        self.assertNotIn("app.py", self.inicio(b))
        self.escribir("app.py", "x = 3\n", en=b)
        self.assertIn("app.py", self.inicio(b))

    def test_avisa_si_los_hooks_estan_en_otra_rama(self):
        self.git("switch", "-qc", "con-hooks")
        self.activar()
        self.git("switch", "-q", "main")
        self.assertIn("con-hooks", self.inicio(self.repo))


class Guardia(Base):
    def setUp(self):
        super().setUp()
        self.activar()
        self.a, self.b = self.crear("001-portada"), self.crear("002-lector")
        self.inicio(self.a)

    def test_edita_lo_suyo_y_no_lo_ajeno(self):
        self.assertEqual(self.editar(self.a, self.a / "app.py"), 0)
        self.assertEqual(self.editar(self.a, self.b / "app.py"), 2)
        self.assertEqual(self.editar(self.a, self.b / "carpeta/nueva.py"), 2)
        self.assertEqual(self.editar(self.a, self.repo / "app.py"), 2)
        self.assertEqual(self.editar(self.a, self.repo.parent / "suelto.txt"), 0)

    def test_la_variable_del_proyecto_apunta_a_la_principal(self):
        self.inicio(self.a, proyecto=self.repo, sesion="app")
        self.assertEqual(self.editar(self.a, self.a / "app.py", proyecto=self.repo, sesion="app"), 0)
        self.assertEqual(self.editar(self.a, self.repo / "app.py", proyecto=self.repo, sesion="app"), 2)

    def test_cd_no_cambia_la_carpeta_de_la_sesion(self):
        self.assertEqual(self.editar(self.b, self.b / "app.py"), 2)
        self.inicio(self.b, source="compact")
        self.assertEqual(self.editar(self.b, self.b / "app.py"), 2)

    def test_enterworktree_si_la_cambia(self):
        self.hook("despues", self.a, tool_name="EnterWorktree", tool_input={})
        self.assertEqual(self.editar(self.b, self.b / "app.py"), 0)
        self.assertEqual(self.editar(self.b, self.a / "app.py"), 2)

    def test_worktree_dentro_del_repositorio(self):
        dentro = self.repo / ".claude/worktrees/azul"
        self.git("worktree", "add", "-q", "-b", "azul", str(dentro))
        self.inicio(self.repo, sesion="p")
        self.assertEqual(self.editar(self.repo, dentro / "app.py", sesion="p"), 2)
        self.assertEqual(self.editar(self.repo, self.repo / "app.py", sesion="p"), 0)

    def test_terminal(self):
        b = self.b
        for orden in (f"rm '{b}/app.py'", f"echo hola > '{b}/app.py'", f"echo hola >'{b}/app.py'", f"cp app.py '{b}/'",
                      f"cd '{b}' && touch x", f"cd '{b}'\nrm app.py", f"sed -i s/1/2/ '{b}/app.py'", f"git -C '{b}' add .",
                      f"cd '{b}' && git commit -m x", f"cat app.py | tee '{b}/app.py'",
                      f"env A=1 rm '{b}/app.py'", "rm ../002-lector/app.py"):
            self.assertEqual(self.bash(self.a, orden), 2, orden)
        for orden in ("rm app.py", f"cat '{b}/app.py'", f"cp '{b}/app.py' copia.py", f"diff app.py '{b}/app.py'",
                      f"git -C '{b}' status", f"cd '{b}' && git log 2>/dev/null", f"echo \"rm {b}/app.py\"",
                      f"grep x '{b}/app.py' 2>&1 > salida.txt", f"sed -n 1p '{b}/app.py'", "echo 'sin cerrar"):
            self.assertEqual(self.bash(self.a, orden), 0, orden)

    def test_no_borra_worktrees(self):
        self.assertEqual(self.bash(self.repo, f"git worktree remove '{self.b}'"), 2)
        self.assertEqual(self.bash(self.a, "git worktree list"), 0)

    def test_modo_avisa_no_bloquea(self):
        self.escribir(".camt/config.json", '{"hooks": {"carpeta": "avisa"}}', en=self.a)
        r = self.hook("antes", self.a, tool_name="Edit", tool_input={"file_path": str(self.b / "app.py")})
        self.assertEqual(r.returncode, 0)
        self.assertIn("002-lector", r.stdout)

    def test_modo_apagado(self):
        todos = {h: "apagado" for h in ("carpeta", "git", "supuestos", "modelo", "pasos", "principal", "respuestas", "metodo")}
        self.escribir(".camt/config.json", json.dumps({"hooks": todos}), en=self.a)
        self.assertEqual(self.editar(self.a, self.b / "app.py"), 0)
        self.assertEqual(self.inicio(self.a), "")

    def test_configuracion_rota_avisa_y_deja_continuar(self):
        self.escribir(".camt/config.json", "{roto", en=self.a)
        r = self.hook("antes", self.a, tool_name="Edit", tool_input={"file_path": str(self.b / "app.py")})
        self.assertEqual(r.returncode, 0)
        self.assertIn("config.json", json.loads(r.stdout)["systemMessage"])


if __name__ == "__main__":
    unittest.main()
