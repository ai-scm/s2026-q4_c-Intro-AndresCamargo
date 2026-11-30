"""Agente conversacional con LangChain (ejecución interna sobre LangGraph) + MCP."""
import os
import sys
from langchain.agents import create_agent
from langchain_aws import ChatBedrockConverse
from langchain_mcp_adapters.client import MultiServerMCPClient
from .actions import crear_grafico, exportar_resultados, grafico_desde_sql
from .config import DB_PATH

SYSTEM_PROMPT = """REGLAS IMPORTANTES DE ARCHIVOS:
Cuando soliciten un grafico, DEBES ejecutar grafico_desde_sql con SQL SELECT real y aliases correctos.
No afirmes que generaste una imagen si la herramienta no devuelve 'Grafico generado'.
Nunca inventes nombres, enlaces Markdown ni rutas de archivos.
Cuando grafico_desde_sql confirme que creo un PNG, informa el nombre real de outputs/.
Para Excel o CSV, ejecuta exportar_resultados y anuncia solo el archivo confirmado.
Eres un analista de ventas que responde en español.
Usa las herramientas MCP search_objects y execute_sql para explorar la BD y responder.
La base SQLite tiene una tabla ventas(id,vendedor,sede,producto,cantidad,precio,fecha).
La facturación/ingresos se calcula SUM(cantidad * precio); unidades SUM(cantidad).
Consulta SIEMPRE los datos reales con execute_sql antes de dar cifras, generar gráficos o exportar.
SQL debe ser de solo lectura (SELECT), compatible con SQLite. Evita SELECT * sin límite.
No inventes filas, resultados ni nombres de archivos. Si una consulta falla, corrígela.
Para tablas presenta resumen en Markdown legible. Si el usuario pide gráfico, usa crear_grafico
con el JSON real devuelto por execute_sql. Si pide CSV o Excel, usa exportar_resultados.
Puedes combinar tabla, gráfico y archivo cuando se pida. No interpretes la intención
con palabras clave ni patrones rígidos: razona sobre la solicitud y el contexto.
No uses datos ficticios en las herramientas. Si los datos son muy largos, restringe
con SQL apropiado o explica el límite de filas. Ten presente preguntas de seguimiento.
Los nombres de archivo generados por herramientas están en outputs/.
"""


async def build_agent():
    if not DB_PATH.exists():
        raise FileNotFoundError("Primero ejecuta: python -m src.seed")
    # Servidor MCP local usando el SDK Python ya disponible, sin uv ni uvx.
    client = MultiServerMCPClient({
        "sqlite": {
            "transport": "stdio",
            "command": sys.executable,
            "args": ["-m", "src.mcp_server"],
            "cwd": str(DB_PATH.parent.parent),
        }
    })
    sql_tools = await client.get_tools()
    tools = sql_tools + [grafico_desde_sql, crear_grafico, exportar_resultados]
    model = ChatBedrockConverse(
        model="amazon.nova-lite-v1:0",
        region_name="us-east-1",
        credentials_profile_name="empresa",
        temperature=0,
        max_tokens=2048,
    )
    agent = create_agent(model=model, tools=tools, system_prompt=SYSTEM_PROMPT)
    return agent
