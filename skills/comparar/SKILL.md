---
name: comparar
description: Compara tecnologías que ya se usan en producción y propone una con datos buscados en internet. Úsala cuando la persona pregunte qué framework, librería, base de datos, lenguaje o servicio usar, pida comparar opciones, o antes de elegirlos en /speckit-plan. No sirve para elegir el modelo de Claude ni para programar.
---

# Comparar tecnologías con datos

La propuesta sale de lo que se pueda comprobar hoy, no de la memoria.

1. **Qué se necesita.** Mira la spec y el proyecto. Si falta algo que cambie la elección, pregúntalo de una en una: qué debe hacer, cuántas personas la usarán, qué sabe ya quien la mantendrá, cuánto puede costar y dónde se va a publicar.
2. **Candidatas.** De dos a cuatro que ya se usen en producción. Incluye la que la persona ya conoce.
3. **Busca en internet** con `WebSearch` y `WebFetch`. Para cada una:

   | Dato | Dónde mirarlo |
   |---|---|
   | Versión actual y fecha de la última | Su página o sus releases |
   | Cuánto dura el soporte | Su política de versiones |
   | Licencia y coste | Su repositorio o sus precios |
   | Quién la usa en producción | El blog técnico o la documentación de esa empresa, no una lista sin fuente |
   | Uso | Una encuesta o un registro de paquetes, con su año |
   | Problemas conocidos | Avisos de seguridad y guías de migración |

4. **Presenta** una tabla con las candidatas y esos datos, con el enlace de cada uno y la fecha en que lo consultaste.
5. **Recomienda una** y di por qué para este caso, qué se pierde con ella y cuándo convendría otra.
6. **La persona decide.** Anota su decisión y la fecha donde el proyecto guarde decisiones. No instales nada antes.

## Reglas

- Sin fuente no hay dato. Si no lo encuentras, escribe «no encontrado».
- Si no hay un caso real para una candidata, dilo.
- Si no puedes buscar en internet, dilo al principio y no presentes la comparación como comprobada.
- Si la elección es pequeña y fácil de cambiar, responde en pocas líneas sin hacer todo el proceso.
