"""Pruebas de que un hook que falla no desactiva los demás, y de los modos mal escritos."""
import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from tests.test_worktrees import ENTORNO, RAIZ, Base

sys.path.insert(0, str(RAIZ / "camt"))
import evento  # noqa: E402


def falla(datos):
    raise RuntimeError("boom")


def bloquea(datos):
    return "bloquea", "no se puede"


bloquea.__module__ = "guardia"


class Configurada(Base):
    def configurar(self, **hooks):
        self.escribir(".camt/config.json", json.dumps({"hooks": hooks}))
        self.guardar("configura")

    def aviso(self, r):
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)["systemMessage"]


class ModoMalEscrito(Configurada):
    def commit(self):
        return self.hook("antes", self.repo, tool_name="Bash", tool_input={"command": "git commit -m x"})

    def test_en_git_se_bloquea_el_commit_y_dice_que_corregir(self):
        self.configurar(git="bloqea")
        r = self.commit()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("«git» debe decir", r.stderr)

    def test_en_otro_hook_no_deja_pasar_commit(self):
        for hook in ("carpeta", "principal"):
            with self.subTest(hook):
                self.escribir(".camt/config.json", json.dumps({"hooks": {hook: "bloqea", "git": "bloquea"}}))
                r = self.commit()
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"«{hook}»", r.stderr)

    def test_avisa_y_deja_hacer_lo_permitido(self):
        self.configurar(git="bloqea")
        r = self.hook("antes", self.repo, tool_name="Bash", tool_input={"command": "git status"})
        self.assertIn("actúa como bloquea", self.aviso(r))

    def test_avisa_al_abrir(self):
        self.configurar(carpeta="bloqea")
        self.assertIn("«carpeta»", self.aviso(self.hook("inicio", self.repo, source="startup")))

    def test_avisa_al_terminar(self):
        self.configurar(respuestas="bloqea", pasos="avisa")
        self.escribir("app.py", "x = 2\n")
        aviso = self.aviso(self.hook("fin", self.repo, last_assistant_message="Listo."))
        self.assertIn("«respuestas»", aviso)
        self.assertIn("Git · main", aviso)

    def test_avisa_al_escribir_la_persona(self):
        self.configurar(modelo="bloqea")
        self.assertIn("«modelo»", self.aviso(self.hook("mensaje", self.repo, prompt="/speckit-plan")))

    def test_el_informe_lo_dice(self):
        self.configurar(git="bloqea")
        r = subprocess.run([sys.executable, str(RAIZ / "camt/informe.py")], cwd=self.repo, env=ENTORNO, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("«git» debe decir", r.stdout)


class UnHookQueFalla(Configurada):
    def ejecutar(self, funcion, *args):
        salida, errores = io.StringIO(), io.StringIO()
        with redirect_stdout(salida), redirect_stderr(errores):
            codigo = funcion(*args)
        return codigo, salida.getvalue(), errores.getvalue()

    def test_antes_siguen_las_demas_revisiones(self):
        codigo, _, errores = self.ejecutar(evento.resolver, "PreToolUse", (falla, bloquea), {"cwd": str(self.repo)})
        self.assertEqual(codigo, 2)
        self.assertIn("no se puede", errores)

    def test_al_terminar_siguen_las_demas_revisiones(self):
        self.configurar(pasos="avisa")
        self.escribir("app.py", "x = 2\n")
        datos = io.StringIO(json.dumps({"cwd": str(self.repo), "session_id": "s1"}))
        with mock.patch.object(evento.respuestas, "al_terminar", falla), mock.patch("sys.stdin", datos):
            _, salida, _ = self.ejecutar(evento.main, "fin")
        aviso = json.loads(salida)["systemMessage"]
        self.assertIn("boom", aviso)
        self.assertIn("Git · main", aviso)


if __name__ == "__main__":
    unittest.main()
