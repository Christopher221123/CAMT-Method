---
name: informe
description: Anota los problemas que aparecen al usar CAMT y prepara un informe para mejorar el método. Úsala cuando un hook estorbe, se equivoque o llegue tarde, cuando falte un control, al terminar un proyecto o una spec, o cuando la persona pida un informe de CAMT.
---

# Informe para mejorar CAMT

CAMT anota solo sus bloqueos, avisos y fallos. Se guardan en `.git/camt`, en este equipo: no se suben a GitHub.

## Anotar en el momento

Cada vez que el método estorbe, confunda o deje pasar algo, sin esperar al final:

```bash
/usr/bin/python3 "${CLAUDE_PLUGIN_ROOT}/camt/informe.py" anotar "qué se hacía, qué pasó y qué se esperaba"
```

No escribas claves, direcciones, rutas personales ni código.

## Preparar el informe

```bash
/usr/bin/python3 "${CLAUDE_PLUGIN_ROOT}/camt/informe.py"
```

Combínalo con lo que viste en la conversación y escríbelo en el chat:

1. Versión y hooks activos.
2. Bloqueos y avisos: qué se intentaba, si el hook tenía razón y cómo se siguió.
3. Lo repetido, confuso o tardío.
4. Lo que CAMT dejó pasar y debió detener.
5. Lo que hace este proyecto y serviría en cualquiera.
6. Problemas del sistema o del equipo.
7. Las tres mejoras más importantes, con su motivo.

Separa lo comprobado de lo que solo sospechas. Si algo no pasó, dilo: no rellenes. Antes de entregarlo, quita nombres de personas, proyectos y servidores, porque el informe puede acabar en un repositorio público.
