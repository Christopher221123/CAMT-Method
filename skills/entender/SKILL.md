---
name: entender
description: Analiza un pedido antes de actuar - separa objetivos, problemas, restricciones y contexto, y encuentra contradicciones y huecos. Úsala cuando el pedido sea largo, ambiguo o tenga varios temas, antes de /speckit-specify, o cuando la persona diga «analiza esto» o «mira si me explico». No programa nada.
---

# Entender antes de actuar

Es el paso previo a Spec Kit. Reemplaza a `superpowers:brainstorming` en los proyectos con specs, porque aquí el resultado va a `/speckit-specify` y no a un documento aparte.

Lo que no está dicho, no está dicho: se pregunta. Antes de preguntar, busca la respuesta en el proyecto.

1. **Separa** el pedido: objetivo, problemas que resuelve, resultado esperado, restricciones, contexto y para quién es. Lo que falte, márcalo «no especificado».
2. **Busca contradicciones:** dos frases que no pueden cumplirse a la vez, o metas que se estorban. Cita ambas, explica el choque y recomienda cómo resolverlo.
3. **Busca huecos:** palabras vagas sin medida («rápido», «moderno», «ordenado»), falta de criterio de éxito y cosas que tendrían que existir antes.
4. **Pregunta** de una en una, primero lo que impide avanzar. En cada pregunta di por qué importa y qué recomiendas. No preguntes lo que no cambiaría el resultado.
5. **Muestra dos o tres caminos** si hay más de una forma razonable: qué gana y qué pierde cada uno, y cuál recomiendas. Las tecnologías se dejan para `/speckit-plan`.
6. **Resume** cuando no queden dudas y pide confirmación:

   | Parte | Qué entendí |
   |---|---|
   | Objetivo | |
   | Entregables y cuándo están hechos | |
   | Qué no se hará | |
   | Restricciones | |
   | Riesgos | |
   | Decisiones de la persona, con fecha | |

Con el resumen confirmado, sigue con `/speckit-specify` y pásaselo completo. Si el pedido mezcla trabajos independientes, propón una spec para cada uno y un orden.

Si es algo pequeño y claro, dilo en una línea y no hagas todo el proceso.
