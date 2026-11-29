# Seguridad y uso responsable (diseño)

Material para IE8 y para el apartado ético del informe. No reemplaza la reflexión personal del equipo.

## Qué sale del equipo hacia el proveedor de LLM

Con el proveedor cloud actual (Groq), en cada consulta con generación se envían:

- el prompt de sistema (`prompts/sistema_agente.md`);
- el prompt de usuario armado con la consulta del analista, **hechos de tracking ya calculados** y **fragmentos documentales** etiquetados `[F#]`;
- si hay plan, un bloque textual con acción, prioridad y si requiere aprobación.

No se envían: el CSV completo de envíos, el índice vectorial, la base SQLite de memoria, ni el archivo `.env`.

Los embeddings (`nomic-embed-text`) corren en **Ollama local**: la búsqueda RAG no sube documentos al proveedor cloud.

## Qué queda en local

| Activo | Ubicación | ¿Git? |
|---|---|---|
| Índice RAG | `data/vectorstore/` | No |
| Memoria / gestiones | SQLite local | No |
| Eventos crudos de observabilidad | `data/observabilidad/crudo/` | No |
| Resúmenes agregados | `data/observabilidad/resumenes/` | Opcional (sin prompts ni respuestas) |
| Claves API | `.env` | No (solo `.env.example` sin secretos) |

El esquema del evento (`docs/esquema_evento.md`) trunca la consulta a 160 caracteres y **no persiste** prompt completo, respuesta del modelo ni claves.

## Protección de la clave

- `GROQ_API_KEY` / `GOOGLE_API_KEY` solo en `.env` local.
- La UI muestra el proveedor y el modelo, no la clave.
- Si falta la clave, la recuperación documental puede funcionar; la generación no.

## Límite de la aprobación humana simulada

El planner puede marcar `requiere_aprobacion` y dejar la gestión en `PENDIENTE_APROBACION`. La interfaz permite marcar aprobada o cerrar sin aprobar, pero:

- no ejecuta pagos, reembolsos ni cambios en sistemas reales de LogiRuta;
- no afirma que una compensación ya fue autorizada cuando falta el cargo correspondiente;
- una acción ya `CERRADA` no se vuelve a registrar con los mismos hechos.

Eso acota el riesgo de que el agente “cierre” un beneficio al consumidor sin control humano.

## Relación con la normativa de consumidor que el agente recupera

El RAG incluye fuentes externas (p. ej. normativa de ecommerce / SERNAC) y el agente debe citarlas. En el diseño responsable eso implica:

- no inventar plazos ni extensiones de temporada si no constan en hechos + fragmentos (control ESC-07 y verificaciones de ESC-05);
- tratar los datos de envío de la demo como **simulados**; en un despliegue real habría que minimizar PII en el prompt (código de seguimiento y hechos operativos, no datos personales innecesarios);
- documentar ante el consumidor que la respuesta de la Mesa de Control está asistida por IA y sujeta a revisión cuando hay compensación o escalamiento.

## Criterios operativos resumidos

1. Preferir cómputo local (tracking, planner, embeddings) y limitar lo que cruza a la nube.  
2. Registrar observabilidad sin prompts ni respuestas completas.  
3. Mantener un humano en el loop para compensaciones y casos `revision_humana`.  
4. Separar controles sin LLM (envío inexistente) de fallos reales del modelo.
