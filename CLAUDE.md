# CLAUDE.md — desarrollo de CAMT Method

Reglas para trabajar **en este repositorio**. `plantillas/CLAUDE.md` es otra cosa: es para los proyectos que usan CAMT.
El flujo completo está en [CONTRIBUTING.md](CONTRIBUTING.md).

- Responde en español, con los términos técnicos en inglés.
- Spec Kit y SDD son lo que CAMT ofrece a otros. **No** se usan para desarrollar CAMT, y ese comportamiento no se cambia.
- Commit, push, merge, issues, PR, board y borrados son de la persona. Deja los cambios sin commit y explica los pasos en GitHub Desktop (en Linux, Desktop Plus).
- Nunca trabajes en `main`.
- Cambio en `camt/` o `hooks/`: primero el test. Cambio en un skill o agent: primero el eval. Comprueba que falla.
- `claude plugin eval` gasta el límite de la persona: pregunta antes de ejecutarlo.
- `hooks/hooks.json` llega a quienes usan CAMT: nada de desarrollo ahí.
- Sin dependencias. Python 3.9 o superior.
- En este repo se une **solo por Pull Request**. Si CAMT sugiere unir en `main` desde la aplicación, ignóralo.
- Los hooks de CAMT solo vigilan las herramientas de Claude Code. Estas reglas valen aunque ningún hook te detenga.

## Comandos

```bash
python3 -m unittest discover -s tests -t .
```

```bash
claude plugin validate .
```
