"""Pruebas de fallos vistos al usar CAMT en proyectos reales."""
import json
import os
import subprocess
import sys
import time

from tests import test_inventario, test_metodo, test_pasos, test_worktrees
from tests.test_worktrees import RAIZ


def sin_pruebas(clase):
    """Una base con sus utilidades, sin repetir sus pruebas."""
    return type(clase.__name__ + "Utiles", (clase,), {n: None for n in dir(clase) if n.startswith("test_")})


class RamaDeCadaCarpeta(sin_pruebas(test_pasos.Pasos)):
    def descolocar(self):
        w = self.crear("005-mapa")
        self.git("switch", "-qc", "otra-cosa", en=w)
        return w

    def test_no_propone_borrar_la_carpeta_de_otro_trabajo(self):
        self.descolocar()
        p = self.comprobar("otra-cosa", "descolocada")
        self.assertIn("005-mapa", p["explica"])

    def test_con_cambios_sigue_pidiendo_commit_y_avisa(self):
        self.escribir("n.py", "", en=self.descolocar())
        self.assertIn("005-mapa", self.comprobar("otra-cosa", "commit")["explica"])

    def test_avisa_al_abrir_y_al_revisar(self):
        w = self.descolocar()
        self.assertIn("es de la rama 005-mapa", self.inicio(w))
        self.assertIn("es de la rama 005-mapa", self.camt("revisar", "005-mapa", bien=False))

    def test_claude_no_cambia_la_rama_de_un_worktree(self):
        w = self.crear("005-mapa")
        self.escribir(".camt/config.json", '{"hooks": {"git": "bloquea"}}', en=w)
        for orden in ("git switch -c otra", "git checkout -b otra", f"cd '{w}' && git switch -c otra"):
            self.assertEqual(self.bash(w, orden), 2, orden)
        self.assertEqual(self.bash(w, "git branch otra"), 0)
        self.assertEqual(self.bash(self.repo, "git switch -c otra", sesion="s2"), 0)


class ConsultaGitHub(sin_pruebas(test_pasos.Pasos)):
    def envejecer(self):
        viejo = time.time() - 5 * 3600
        for p in [*(self.repo / ".git").rglob("FETCH_HEAD"), *(self.repo / ".git/logs/refs/remotes").rglob("*")]:
            os.utime(p, (viejo, viejo))

    def test_no_dice_al_dia_con_datos_viejos(self):
        self.envejecer()
        self.assertIn("hace 5 h", self.pasos("main")["explica"])
        self.assertNotIn("al día", self.pasos("main")["explica"])

    def test_un_fetch_fallido_no_cuenta(self):
        self.envejecer()
        self.git("remote", "set-url", "origin", str(self.repo.parent / "no-existe.git"))
        subprocess.run(["git", "fetch", "-q"], cwd=self.repo, capture_output=True)
        self.assertNotIn("al día", self.pasos("main")["explica"])

    def test_recien_consultado(self):
        self.assertIn("al día", self.pasos("main")["explica"])

    def test_no_repite_el_aviso_en_otra_sesion(self):
        self.escribir("app.py", "x = 9\n")
        self.assertIn("commit", self.hook("fin", self.repo, sesion="a").stdout)
        self.assertEqual(self.hook("fin", self.repo, sesion="b").stdout, "")


class AlTerminar(test_worktrees.Base):
    def setUp(self):
        super().setUp()
        self.escribir(".camt/config.json", json.dumps({"persona": "Ana", "aplicacion": "Mi App", "documentos": ["docs/**/*.md"],
                                                       "hooks": {"respuestas": "bloquea", "supuestos": "bloquea"}}))
        self.guardar("activa")

    def fin(self, texto="listo", **k):
        return self.hook("fin", self.repo, last_assistant_message=texto, **k)

    def test_no_da_ordenes_de_git_a_la_persona(self):
        r = self.fin("Haz esto:\n\n```bash\ngit add .\ngit commit -m x\n```\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Mi App", r.stderr)
        self.assertEqual(self.fin("```bash\n$ git push\n```").returncode, 2)

    def test_lo_que_si_puede_decir(self):
        for texto in ("Haz commit y push.", "El hook bloqueó `git push`.", "```bash\ngit status\n```", "```bash\nnpm test\n```",
                      "```text\nAñade git commit al registro\n```", "```python\nx = 'git push'\n```"):
            self.assertEqual(self.fin(texto).returncode, 0, texto)

    def test_solo_insiste_una_vez(self):
        self.assertEqual(self.fin("```bash\ngit push\n```", stop_hook_active=True).returncode, 0)

    def test_supuestos_en_otros_documentos_aunque_se_escriban_por_terminal(self):
        self.escribir("docs/guia/uso.md", "Se asume que hay red.\n")
        r = self.fin()
        self.assertEqual(r.returncode, 2)
        self.assertIn("uso.md", r.stderr)
        self.guardar("ya estaba")
        self.assertEqual(self.fin().returncode, 0)


class Heredar(test_worktrees.Base):
    def test_una_rama_sin_configuracion_usa_la_de_main(self):
        vieja = self.crear("001-vieja")
        self.activar()
        self.assertFalse((vieja / ".camt").exists())
        self.assertEqual(self.editar(vieja, self.repo / "app.py"), 2)
        self.assertIn("001-vieja", self.inicio(vieja))

    def test_el_bloqueo_dice_que_no_se_ejecuto_nada(self):
        self.activar()
        r = self.hook("antes", self.repo, tool_name="Bash", tool_input={"command": "echo x && git push"})
        self.assertIn("No se ejecutó nada", r.stderr)


class InventarioYVersion(sin_pruebas(test_inventario.Inventario)):
    def test_archivo_que_actua_en_varios_momentos(self):
        self.escribir("scripts/reglas.py", "# NEEDS CLARIFICATION\n")
        self.hook_propio("PostToolUse", "python3 scripts/reglas.py editar")
        self.hook_propio("Stop", "python3 scripts/reglas.py fin")
        salida = self.correr("inventario.py")
        self.assertNotIn("REPETIDO", salida)
        self.assertEqual(salida.count("COMPARAR"), 2)

    def test_muestra_la_version(self):
        self.assertRegex(self.correr("inventario.py"), r"CAMT Method \d+\.\d+\.\d+")


class IniciarConPixi(sin_pruebas(test_metodo.Iniciar)):
    def test_no_crea_otro_pixi(self):
        self.escribir("pyproject.toml", "[tool.pixi.workspace]\nname = 'x'\n")
        r = subprocess.run([sys.executable, str(RAIZ / "camt/iniciar.py"), "--sin-instalar", "--tipo", "otro"], cwd=self.repo,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ya usa Pixi", r.stdout)
        self.assertFalse((self.repo / "pixi.toml").exists() or (self.repo / "scripts/pixi").exists())
