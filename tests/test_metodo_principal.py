"""Pruebas del reparto entre Spec Kit, superpowers y CAMT."""
import json

from tests import test_worktrees


class Reparto(test_worktrees.Base):
    def setUp(self):
        super().setUp()
        self.activar()
        self.escribir(".specify/memory/constitution.md", "# x\n")

    def usar(self, skill, **k):
        return self.hook("antes", self.repo, tool_name="Skill", tool_input={"skill": skill}, **k)

    def test_lo_que_pisa_a_spec_kit_se_reemplaza(self):
        for skill, en_su_lugar in (("superpowers:brainstorming", "speckit-specify"), ("superpowers:writing-plans", "speckit-plan"),
                                   ("superpowers:executing-plans", "speckit-implement"),
                                   ("superpowers:subagent-driven-development", "camt:implementador"),
                                   ("superpowers:using-git-worktrees", "camt:worktree"),
                                   ("superpowers:finishing-a-development-branch", "camt:git")):
            r = self.usar(skill)
            self.assertEqual(r.returncode, 2, skill)
            self.assertIn(en_su_lugar, r.stderr)

    def test_lo_que_ayuda_se_permite(self):
        for skill in ("superpowers:systematic-debugging", "superpowers:test-driven-development", "superpowers:requesting-code-review",
                      "superpowers:verification-before-completion", "camt:worktree", "speckit-plan", "otro:brainstorming"):
            self.assertEqual(self.usar(skill).returncode, 0, skill)

    def test_sin_spec_kit_superpowers_trabaja_libre(self):
        (self.repo / ".specify/memory/constitution.md").unlink()
        (self.repo / ".specify/memory").rmdir()
        (self.repo / ".specify").rmdir()
        self.assertEqual(self.usar("superpowers:brainstorming").returncode, 0)

    def test_al_abrir_explica_el_reparto_solo_a_claude(self):
        r = json.loads(self.hook("inicio", self.repo, source="startup").stdout)
        self.assertIn("systematic-debugging", r["hookSpecificOutput"]["additionalContext"])
        self.assertNotIn("systematic-debugging", r["systemMessage"])

    def test_se_puede_apagar(self):
        config = self.repo / ".camt/config.json"
        config.write_text(config.read_text().replace('"metodo": "bloquea"', '"metodo": "apagado"'))
        self.assertEqual(self.usar("superpowers:brainstorming").returncode, 0)
        self.assertNotIn("systematic-debugging", self.hook("inicio", self.repo, source="startup").stdout)
