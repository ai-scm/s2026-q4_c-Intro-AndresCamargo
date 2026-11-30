# Arquitectura técnica

## Componentes

```text
Usuario (Streamlit o CLI)
           |
           v
LLM OpenAI + LangChain create_agent (runtime LangGraph)
           |
           +-- MCP adapter --> servidor MCP Python local (stdio)
           |                                      |
           |                                 SQLite ventas.db
           |
           +-- crear_grafico --> Matplotlib --> outputs/*.png
           |
           +-- exportar_resultados --> Pandas --> outputs/*.csv / *.xlsx
```

## Flujo

1. El usuario pregunta en lenguaje natural.
2. El LLM decide si necesita consultar el esquema mediante `search_objects`.
3. El LLM formula SQL SQLite y llama `execute_sql` a través de MCP.
4. El modelo interpreta la respuesta JSON y elige si mostrar una tabla, llamar `crear_grafico` o `exportar_resultados`.
5. La interfaz identifica los archivos generados en la interacción, los muestra y ofrece descarga.
6. Para preguntas posteriores se conservan los últimos mensajes de usuario/asistente en sesión.

## Decisiones

- **Framework:** LangChain `create_agent`, ejecutado internamente por LangGraph. Se evita el API obsoleto `langgraph.prebuilt.create_react_agent`.
- **Protocolo:** MCP significa *Model Context Protocol*. El adaptador traduce las herramientas del servidor a herramientas de LangChain.
- **Servidor SQL MCP local:** `src.mcp_server`, construido con SDK MCP ya disponible; expone `execute_sql` y `search_objects`, SQLite en solo lectura. Esta variante elimina la descarga externa de uv/uvx.
- **Datos de práctica:** 180 transacciones ficticias en CSV, SQLite importado por `src.seed`.
- **Resultados:** PNG, CSV o XLSX locales; sin modificar los datos de ventas.
- **Límites:** máximo de 500 filas impuesto por el servidor MCP; no se recomienda usar datos sensibles reales sin controles adicionales.

## Riesgos y mitigaciones

- La interpretación SQL puede fallar: el agente recibe el error y puede corregir la consulta.
- El LLM puede alucinar: el prompt obliga a consultar datos reales, pero se recomienda revisar cifras críticas.
- La base se monta en solo lectura mediante el conector; el agente no recibe herramientas de escritura SQL.
- Los datos usados para archivos y gráficos proceden del resultado MCP, no de un diccionario de respuestas prediseñadas.
- Hay consumo y posibles costos de la API del modelo.
