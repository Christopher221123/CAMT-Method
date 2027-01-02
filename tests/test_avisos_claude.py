"""Pruebas de que los avisos de `pasos` y `modelo` llegan también a Claude."""
import json
import unittest

from tests.test_worktrees import Base


class AvisosParaClaude(Base):
    def setUp(self):
        super().setUp()
        self.escribir(".camt/config.json", '{"persona": "Ana", "hooks": {"pasos": "avisa", "modelo": "avisa"}}')
        self.guardar("activa")

    def contexto(self, r):
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout).get("hookSpecificOutput", {}).get("additionalContext", "") if r.stdout else ""

    def test_el_aviso_de_git_llega_en_el_siguiente_pedido_una_sola_vez(self):
        self.escribir("app.py", "x = 2\n")
        self.assertIn("Haz commit", self.hook("fin", self.repo).stdout)
        contexto = self.contexto(self.hook("mensaje", self.repo, prompt="sigue"))
        self.assertIn("Haz commit", contexto)
        self.assertIn("Ana", contexto)
        self.assertNotIn("Haz commit", self.contexto(self.hook("mensaje", self.repo, prompt="otra cosa")))

    def test_otra_sesion_no_lo_recibe(self):
        self.escribir("app.py", "x = 2\n")
        self.hook("fin", self.repo)
        self.assertNotIn("Haz commit", self.contexto(self.hook("mensaje", self.repo, prompt="hola", sesion="s2")))

    def test_modelo_cuando_la_etapa_la_lanza_claude(self):
        r = self.hook("antes", self.repo, tool_name="Skill", tool_input={"skill": "speckit-plan"})
        self.assertIn("Opus", self.contexto(r))

    def test_modelo_no_habla_de_otras_skills(self):
        r = self.hook("antes", self.repo, tool_name="Skill", tool_input={"skill": "camt:git"})
        self.assertEqual(r.stdout, "")


if __name__ == "__main__":
    unittest.main()
