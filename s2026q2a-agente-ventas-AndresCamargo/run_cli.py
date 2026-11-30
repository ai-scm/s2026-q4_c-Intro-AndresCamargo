"""Interfaz CLI para el agente de análisis de ventas con AWS Bedrock y MCP."""

import asyncio

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage

from src.agent import build_agent
from src.seed import initialize_database
from src.config import DB_PATH


def limpiar_respuesta(contenido):
    """Convierte la respuesta de Bedrock en texto legible."""

    if isinstance(contenido, str):
        return contenido

    if isinstance(contenido, list):
        textos = []

        for bloque in contenido:
            if isinstance(bloque, dict):
                if bloque.get("type") == "text":
                    textos.append(bloque.get("text", ""))

        return "\n".join(textos)

    return str(contenido)


async def main():
    load_dotenv()

    # Inicializar la base de datos si todavía no existe.
    if not DB_PATH.exists():
        initialize_database()

    print("\n" + "=" * 55)
    print("       AGENTE INTELIGENTE DE ANÁLISIS DE VENTAS")
    print("       LangGraph + AWS Bedrock + MCP + SQLite")
    print("=" * 55)

    print("\nIniciando agente...\n")

    try:
        agent = await build_agent()
    except Exception as error:
        print(f"\n❌ Error inicializando el agente: {error}")
        return

    history = []

    print("✅ Agente iniciado correctamente.")
    print("Escribe 'salir' para finalizar.\n")

    while True:
        try:
            query = input("👤 Tú: ").strip()

            if query.lower() in {"salir", "exit", "quit"}:
                print("\n¡Hasta pronto! 👋")
                break

            if not query:
                continue

            print("\n🔎 Analizando tu solicitud...\n")

            result = await agent.ainvoke(
                {
                    "messages": history[-16:] + [
                        HumanMessage(content=query)
                    ]
                },
                config={"recursion_limit": 20}
            )

            contenido = result["messages"][-1].content

            response = limpiar_respuesta(contenido)

            print("-" * 55)
            print("🤖 AGENTE:")
            print(response)
            print("-" * 55 + "\n")

            # Conservar el historial para consultas posteriores.
            history.extend([
                HumanMessage(content=query),
                AIMessage(content=response)
            ])

        except KeyboardInterrupt:
            print("\n\nPrograma detenido por el usuario.")
            break

        except Exception as error:
            print(f"\n❌ Error procesando la consulta: {error}\n")
            print("Puedes intentar otra pregunta.\n")


if __name__ == "__main__":
    asyncio.run(main())