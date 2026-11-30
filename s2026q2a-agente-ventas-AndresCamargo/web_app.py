"""Interfaz web para el agente MCP + Bedrock. Sin dependencias web adicionales.
Ejecutar desde la raiz del proyecto: ./.venv/bin/python web_app.py
"""
import asyncio
import json
import mimetypes
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from src.agent import build_agent
from src.config import DB_PATH, OUTPUT_DIR
from src.seed import initialize_database

HOST = "127.0.0.1"
PORT = int(os.environ.get("VENTAS_WEB_PORT", "8765"))
HISTORY = []
LOCK = threading.Lock()
MAX_BODY = 16384

HTML = r'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Sales Intelligence · Agente de Ventas</title>
<style>
:root{color-scheme:dark;--bg:#0b1020;--card:#141c30;--line:#283651;--muted:#9aa9c4;--ink:#eef3ff;--accent:#64e3ce;--accent2:#8a9eff}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 15% -5%,#263c5b 0,transparent 36%),var(--bg);font:15px system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink)}
.shell{max-width:1100px;margin:0 auto;padding:34px 22px}.top{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}.brand{font-weight:800;font-size:24px;letter-spacing:-.8px}.brand span{color:var(--accent)}.pill{border:1px solid #2f5960;color:var(--accent);border-radius:40px;padding:8px 13px;font-size:12px;background:#133033}
h1{font-size:39px;margin:32px 0 6px;letter-spacing:-1.5px}.subtitle{color:var(--muted);margin:0 0 26px;line-height:1.7}.grid{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:18px}.box{background:var(--card);border:1px solid var(--line);border-radius:18px;box-shadow:0 10px 32px #0002}.chat{height:540px;display:flex;flex-direction:column}.messages{flex:1;overflow:auto;padding:24px}.msg{max-width:90%;margin:0 0 18px;padding:14px 18px;line-height:1.65;white-space:pre-wrap;overflow-wrap:anywhere;border-radius:14px}.msg.user{background:#243754;margin-left:auto}.msg.bot{background:#1a263e;border:1px solid #30415e}.role{display:block;font-size:11px;color:var(--accent);font-weight:800;letter-spacing:1px;margin-bottom:7px}.user .role{color:#afc0ff}.input{display:flex;border-top:1px solid var(--line);padding:14px;gap:12px}input{flex:1;border:1px solid var(--line);border-radius:11px;background:#0b1527;color:white;padding:14px;font:inherit;min-width:0;outline:0}input:focus{border-color:var(--accent)}button{cursor:pointer;border:0;border-radius:11px;padding:12px 17px;background:var(--accent);font-weight:800;color:#08161a}button:disabled{opacity:.45;cursor:wait}.side{padding:23px}.side h3{font-size:16px;margin:0 0 15px}.side p{font-size:12px;color:var(--muted);line-height:1.6}.prompt{display:block;width:100%;background:#1c2a43;color:#dce9ff;border:1px solid var(--line);text-align:left;margin-bottom:10px;padding:12px;font-weight:500;font-size:13px;line-height:1.5}.prompt:hover{background:#293954}.files{margin-top:18px;padding:22px}.files h3{margin:0 0 14px}.file{display:flex;justify-content:space-between;align-items:center;padding:12px;border:1px solid var(--line);border-radius:11px;margin:9px 0;background:#111a2c;gap:10px}.file a{color:var(--accent);text-decoration:none;overflow-wrap:anywhere}.file img{max-width:100%;max-height:300px;border-radius:8px;margin-top:10px}.file .preview{width:100%}.status{font-size:12px;color:var(--muted);margin:11px 3px}footer{font-size:12px;color:var(--muted);padding:23px 0;text-align:center}@media(max-width:780px){.grid{grid-template-columns:1fr}.chat{height:520px}h1{font-size:29px}}
</style></head><body><div class="shell">
<div class="top"><div class="brand">▰ Sales<span>Intelligence</span></div><div class="pill">● LangGraph · AWS Bedrock · MCP · SQLite</div></div>
<h1>Tu analista de ventas con IA</h1><p class="subtitle">Haz preguntas en lenguaje natural. Consulta SQL, crea gráficos y exporta datos sin escribir consultas.</p>
<div class="grid"><section class="box chat"><div class="messages" id="messages"><div class="msg bot"><span class="role">AGENTE</span>¡Hola! Estoy conectado a la base de ventas. ¿Qué te gustaría analizar?</div></div>
<form class="input" id="form"><input id="question" autocomplete="off" placeholder="Ej. ¿Cuáles son los productos más vendidos en Bogotá?" required/><button id="send">Enviar ↗</button></form></section>
<aside class="box side"><h3>Pruebas rápidas</h3><button class="prompt" data-q="¿Cuáles son los 5 productos más vendidos?">🏆 Top 5 productos vendidos</button><button class="prompt" data-q="¿Quién fue el vendedor con mayores ingresos en Bogotá?">📍 Mejor vendedor en Bogotá</button><button class="prompt" data-q="Genera un gráfico de barras de los ingresos por sede">📊 Gráfico de ingresos por sede</button><button class="prompt" data-q="Exporta a Excel la facturación por vendedor">📁 Exportar ventas a Excel</button><p>Las respuestas usan el modelo disponible en Amazon Bedrock y herramientas MCP de SQLite.</p><button class="prompt" id="reset">↺ Nueva conversación</button></aside></div>
<section class="box files"><h3>📂 Archivos y gráficos generados</h3><div id="fileList" class="status">Los gráficos y archivos creados aparecerán aquí.</div></section><footer>Proyecto académico · Agente de ventas con LangGraph + MCP · Servidor web en Python estándar</footer></div>
<script>
const $=id=>document.getElementById(id);let busy=false;
function addMsg(who,content){const el=document.createElement('div');el.className='msg '+(who==='TÚ'?'user':'bot');const title=document.createElement('span');title.className='role';title.textContent=who;el.append(title,document.createTextNode(content));$('messages').append(el);$('messages').scrollTop=$('messages').scrollHeight;return el;}
async function files(){try{const res=await fetch('/api/files');const all=await res.json();const box=$('fileList');box.replaceChildren();if(!all.length){box.textContent='Sin archivos generados todavía.';return;}for(const f of all){const row=document.createElement('div');row.className='file';const pane=document.createElement('div');pane.className='preview';const a=document.createElement('a');a.href='/outputs/'+encodeURIComponent(f.name);a.textContent=f.name;a.target='_blank';a.rel='noopener';a.download=f.name;pane.append(a);if(f.name.toLowerCase().endsWith('.png')){const img=document.createElement('img');img.src=a.href;img.alt='Gráfico generado: '+f.name;pane.append(document.createElement('br'),img);}row.append(pane);box.append(row);}}catch(e){console.error(e);}}
async function send(q){if(busy||!q.trim())return;busy=true;$('send').disabled=true;addMsg('TÚ',q);$('question').value='';const pending=addMsg('AGENTE','Analizando la solicitud…');try{const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:q})});const d=await r.json();pending.replaceChildren();const title=document.createElement('span');title.className='role';title.textContent=r.ok?'AGENTE':'ERROR';pending.append(title,document.createTextNode(d.answer||d.error||'No hubo respuesta.'));}catch(e){pending.textContent='No se pudo conectar con el servidor: '+e.message;}finally{busy=false;$('send').disabled=false;files();$('question').focus();}}
$('form').addEventListener('submit',e=>{e.preventDefault();send($('question').value);});document.querySelectorAll('[data-q]').forEach(b=>b.addEventListener('click',()=>send(b.dataset.q)));$('reset').addEventListener('click',async()=>{await fetch('/api/reset',{method:'POST'});$('messages').replaceChildren();addMsg('AGENTE','Nueva conversación iniciada. ¿Qué te gustaría analizar?');});files();setInterval(files,12000);
</script></body></html>'''


def text_response(value):
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "\n".join(str(x.get("text", "")) for x in value if isinstance(x, dict) and x.get("type") == "text").strip()
    return str(value)


async def ask_agent(message):
    agent = await build_agent()
    answer = await agent.ainvoke(
        {"messages": HISTORY[-16:] + [HumanMessage(content=message)]},
        config={"recursion_limit": 20},
    )
    response = text_response(answer["messages"][-1].content)
    HISTORY.extend([HumanMessage(content=message), AIMessage(content=response)])
    return response


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def respond(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            content = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(content)
            return
        if path == "/api/files":
            files = [p for p in OUTPUT_DIR.iterdir() if p.is_file() and p.suffix.lower() in {".png", ".csv", ".xlsx"}]
            files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            return self.respond(200, [{"name": p.name, "size": p.stat().st_size} for p in files[:40]])
        if path.startswith("/outputs/"):
            filename = unquote(path[len("/outputs/"):])
            if not filename or filename != Path(filename).name or not re.fullmatch(r"[\w.\-]+", filename):
                return self.respond(400, {"error": "Nombre de archivo no válido"})
            file = OUTPUT_DIR / filename
            if not file.is_file() or file.suffix.lower() not in {".png", ".csv", ".xlsx"}:
                return self.respond(404, {"error": "Archivo no encontrado"})
            body = file.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(filename)[0] or "application/octet-stream")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)
            return
        self.respond(404, {"error": "Ruta no encontrada"})

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/reset":
            with LOCK:
                HISTORY.clear()
            return self.respond(200, {"ok": True})
        if path != "/api/chat":
            return self.respond(404, {"error": "Ruta no encontrada"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > MAX_BODY:
                return self.respond(413, {"error": "Solicitud vacía o demasiado larga"})
            payload = json.loads(self.rfile.read(length))
            message = payload.get("message", "")
            if not isinstance(message, str) or not message.strip():
                return self.respond(400, {"error": "Escribe una pregunta"})
            with LOCK:
                answer = asyncio.run(ask_agent(message.strip()))
            self.respond(200, {"answer": answer or "La solicitud finalizó sin texto de respuesta. Revisa los archivos generados."})
        except Exception as exc:
            print("Error de agente:", repr(exc), flush=True)
            self.respond(500, {"error": f"Error del agente: {type(exc).__name__}: {exc}"})


if __name__ == "__main__":
    load_dotenv()
    if not DB_PATH.exists():
        initialize_database()
    print(f"Interfaz disponible en http://{HOST}:{PORT}", flush=True)
    print("Abre esa direccion en Firefox. Ctrl+C para detener.", flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
