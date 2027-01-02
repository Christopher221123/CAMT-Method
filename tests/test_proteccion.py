"""Pruebas de que Claude no puede apagar los hooks y de que un config.json roto no los apaga."""
import json
import unittest

from tests.test_worktrees import Base

ACTIVO = {"persona": "Ana", "documentos": ["docs/*.md"], "hooks": {"git": "bloquea", "carpeta": "bloquea", "pasos": "avisa"}}


class Protegida(Base):
    def setUp(self):
        super().setUp()
        self.config = self.escribir(".camt/config.json", json.dumps(ACTIVO, indent=2))
        self.guardar("activa")

    def escribe(self, datos, **k):
        return self.hook("antes", self.repo, tool_name="Write",
                         tool_input={"file_path": str(self.config), "content": json.dumps(datos)}, **k)


class NoSeApagan(Protegida):
    def test_no_deja_apagar_ni_debilitar(self):
        for cambio in ({"hooks": {**ACTIVO["hooks"], "git": "apagado"}}, {"hooks": {**ACTIVO["hooks"], "git": "avisa"}},
                       {"hooks": {}}, {"persona": "Claude"}, {"documentos": []}):
            with self.subTest(cambio):
                r = self.escribe({**ACTIVO, **cambio})
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("permito hooks", r.stderr)

    def test_deja_reforzar_y_cambiar_lo_demas(self):
        for cambio in ({"hooks": {**ACTIVO["hooks"], "pasos": "bloquea"}}, {"aplicacion": "Fork"}):
            with self.subTest(cambio):
                self.assertEqual(self.escribe({**ACTIVO, **cambio}).returncode, 0)

    def test_no_deja_con_edit(self):
        r = self.hook("antes", self.repo, tool_name="Edit", tool_input={
            "file_path": str(self.config), "old_string": '"git": "bloquea"', "new_string": '"git": "apagado"'})
        self.assertEqual(r.returncode, 2)

    def test_no_deja_desde_la_terminal(self):
        for orden in ("rm .camt/config.json", "rm -rf .camt", "echo '{}' > .camt/config.json", "mv .camt .camt-viejo",
                      "sed -i s/bloquea/apagado/ .camt/config.json", "cp /tmp/x .camt/", "echo si > .git/camt/sesiones/permiso-hooks-s1",
                      "python3 -c \"open('.camt/config.json','w').write('{}')\"",
                      "python3 /p/camt/inventario.py poner git apagado", "rm .CAMT/Config.json"):
            with self.subTest(orden):
                self.assertEqual(self.bash(self.repo, orden), 2)

    def test_deja_leer_y_reforzar_desde_la_terminal(self):
        for orden in ("cat .camt/config.json", "cp .camt/config.json /tmp/copia.json", "python3 /p/camt/inventario.py poner pasos bloquea",
                      "python3 /p/camt/inventario.py"):
            with self.subTest(orden):
                self.assertEqual(self.bash(self.repo, orden), 0)

    def test_permiso_solo_para_ese_pedido(self):
        nuevo = {**ACTIVO, "hooks": {}}
        self.hook("mensaje", self.repo, prompt="permito hooks: apaga git")
        self.assertEqual(self.escribe(nuevo).returncode, 0)
        self.hook("mensaje", self.repo, prompt="ahora otra cosa")
        self.assertEqual(self.escribe(nuevo).returncode, 2)

    def test_activar_un_proyecto_nuevo_si_se_puede(self):
        self.git("rm", "-qr", ".camt")
        self.git("commit", "-qm", "sin camt")
        self.assertEqual(self.escribe(ACTIVO).returncode, 0)


class ConfigRota(Protegida):
    def test_no_deja_pasar_commit(self):
        for roto in ("{roto", "", "[1]", '{"hooks": 3}'):
            with self.subTest(roto):
                self.config.write_text(roto, encoding="utf-8")
                r = self.hook("antes", self.repo, tool_name="Bash", tool_input={"command": "git commit -m x"})
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("mal escrito", r.stderr)

    def test_deja_hacer_lo_permitido_y_avisa(self):
        self.config.write_text("{roto", encoding="utf-8")
        r = self.hook("antes", self.repo, tool_name="Bash", tool_input={"command": "git status"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("mal escrito", json.loads(r.stdout)["systemMessage"])

    def test_poner_no_pisa_una_config_rota(self):
        self.config.write_text("{roto", encoding="utf-8")
        import subprocess, sys
        from tests.test_worktrees import ENTORNO, RAIZ
        r = subprocess.run([sys.executable, str(RAIZ / "camt/inventario.py"), "poner", "git", "avisa"], cwd=self.repo,
                           env=ENTORNO, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.config.read_text(encoding="utf-8"), "{roto")


if __name__ == "__main__":
    unittest.main()
