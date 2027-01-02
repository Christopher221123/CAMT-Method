"""Pruebas de que Claude no firma «confirmado por…» sin que la persona lo confirme."""
import unittest

from tests.test_worktrees import Base

FIRMA = "- La web está en español (confirmado por Ana, 2026-12-31)\n"


class Firma(Base):
    def setUp(self):
        super().setUp()
        self.escribir(".camt/config.json", '{"persona": "Ana", "documentos": ["docs/*.md"], "hooks": {"supuestos": "bloquea"}}')
        self.spec = self.escribir("specs/001-a/spec.md", "## Assumptions\n- La web está en español\n")
        self.guardar("activa")

    def escribe(self, ruta, texto, **k):
        return self.hook("antes", self.repo, tool_name="Write", tool_input={"file_path": str(self.repo / ruta), "content": texto}, **k).returncode

    def test_no_firma_sin_la_persona(self):
        self.assertEqual(self.escribe("specs/001-a/spec.md", "## Assumptions\n" + FIRMA), 2)
        self.assertEqual(self.escribe("docs/decisiones.md", FIRMA), 2)
        r = self.hook("antes", self.repo, tool_name="Edit", tool_input={
            "file_path": str(self.spec), "old_string": "- La web está en español\n", "new_string": FIRMA})
        self.assertEqual(r.returncode, 2)
        self.assertIn("confirmo", r.stderr)

    def test_no_firma_desde_la_terminal(self):
        self.assertEqual(self.bash(self.repo, f"cat >> specs/001-a/spec.md <<'EOF'\n{FIRMA}EOF"), 2)
        self.assertEqual(self.bash(self.repo, f"echo '{FIRMA.strip()}' >> specs/001-a/spec.md"), 2)

    def test_firma_cuando_la_persona_confirma(self):
        self.hook("mensaje", self.repo, prompt="confirmo: en español")
        self.assertEqual(self.escribe("specs/001-a/spec.md", "## Assumptions\n" + FIRMA), 0)
        self.hook("mensaje", self.repo, prompt="sigue")
        self.assertEqual(self.escribe("specs/001-a/spec.md", "## Assumptions\n" + FIRMA), 2)

    def test_deja_editar_sin_firmas_nuevas(self):
        self.spec.write_text("## Assumptions\n" + FIRMA, encoding="utf-8")
        self.assertEqual(self.escribe("specs/001-a/spec.md", "# Spec\n## Assumptions\n" + FIRMA), 0)
        self.assertEqual(self.escribe("tests/ejemplo.py", FIRMA), 0)
        self.assertEqual(self.bash(self.repo, "grep 'confirmado por Ana, 2026-12-31' specs/001-a/spec.md"), 0)


if __name__ == "__main__":
    unittest.main()
