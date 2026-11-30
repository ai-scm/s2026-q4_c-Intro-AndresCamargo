"""Interfaz Streamlit para demostración interactiva."""
import asyncio
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from .agent import build_agent
from .config import DB_PATH, OUTPUT_DIR
from .seed import initialize_database

load_dotenv()
st.set_page_config(page_title="Agente de ventas | MCP", page_icon="📊", layout="wide")
st.title("📊 Agente inteligente de análisis de ventas")
st.caption("LangChain + LangGraph + SQLite MCP | SQL en lenguaje natural, gráficos y exportación")

if not DB_PATH.exists():
    with st.spinner("Preparando base de datos de ejemplo..."):
        initialize_database()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.sidebar:
    st.header("Demostración")
    st.write("Ejemplos para probar:")
    st.code("Top 5 productos más vendidos en Medellín")
    st.code("¿Qué vendedor facturó más en Bogotá? Muéstralo en una tabla.")
    st.code("Compara ingresos por sede en un gráfico de barras")
    st.code("Exporta las ventas por vendedor a Excel")
    if st.button("Nueva conversación"):
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
        for name in message.get("files", []):
            path = OUTPUT_DIR / name
            if path.is_file():
                if path.suffix == ".png":
                    st.image(str(path))
                with path.open("rb") as f:
                    st.download_button(f"Descargar {name}", f.read(), file_name=name,
                                       key=f"previous_{message['id']}_{name}")

query = st.chat_input("Pregunta por tus ventas o solicita un archivo/gráfico...")
if query:
    st.session_state.messages.append({"id": len(st.session_state.messages), "role": "user", "text": query})
    with st.chat_message("user"):
        st.markdown(query)
    with st.chat_message("assistant"):
        try:
            before = {p.name for p in OUTPUT_DIR.iterdir() if p.is_file()}
            with st.spinner("Consultando la base de datos con el agente..."):
                async def run():
                    agent = await build_agent()
                    context = st.session_state.chat_history[-16:]
                    result = await agent.ainvoke({"messages": context + [HumanMessage(content=query)]},
                                                config={"recursion_limit": 20})
                    return result
                result = asyncio.run(run())
            response = result["messages"][-1].content
            if not isinstance(response, str):
                response = str(response)
            st.markdown(response)
            # Guardamos solo los turnos humano/asistente (los pasos de herramientas se
            # ejecutan de nuevo si son necesarios, sin duplicar tool_call_ids).
            st.session_state.chat_history.extend([HumanMessage(content=query), AIMessage(content=response)])
            new_files = sorted(p.name for p in OUTPUT_DIR.iterdir() if p.is_file() and p.name not in before)
            for name in new_files:
                path = OUTPUT_DIR / name
                if path.suffix == ".png":
                    st.image(str(path))
                with path.open("rb") as f:
                    st.download_button(f"Descargar {name}", f.read(), file_name=name,
                                       key=f"new_{len(st.session_state.messages)}_{name}")
            st.session_state.messages.append({"id": len(st.session_state.messages), "role": "assistant",
                                             "text": response, "files": new_files})
        except Exception as exc:
            st.error(f"No se pudo completar la solicitud: {exc}")
            st.info("Verifica el archivo .env, tu clave de API, el servidor MCP local y la conexión a Internet.")
