"""Aplica correccion de graficos al proyecto actual, sin instalaciones nuevas."""
from pathlib import Path
from datetime import datetime
import py_compile

root = Path(__file__).resolve().parent
agent = root / 'src' / 'agent.py'
actions = root / 'src' / 'actions.py'
if not (agent.exists() and actions.exists()):
    raise SystemExit('ERROR: coloca este archivo junto a run_cli.py, en la raiz del proyecto.')

stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
for path in (agent, actions):
    (path.parent / f'{path.name}.bak_{stamp}').write_text(path.read_text(encoding='utf-8'), encoding='utf-8')

code = actions.read_text(encoding='utf-8')
if 'def grafico_desde_sql(' not in code:
    code += '''\n\n@tool\ndef grafico_desde_sql(sql: str, columna_x: str, columna_y: str, titulo: str, tipo: str = "bar") -> str:\n    """Ejecuta SELECT sobre SQLite y GUARDA un grafico PNG real de los resultados.\n\n    Usa esta herramienta para solicitudes de graficos. Escribe SQL SELECT que agrupe\n    las ventas y produzca dos columnas con los alias columna_x y columna_y.\n    Por ejemplo: SELECT sede, SUM(cantidad*precio) AS ingresos FROM ventas GROUP BY sede.\n    Responde con el nombre exacto devuelto por la herramienta; no inventes archivos.\n    """\n    import sqlite3\n    from .config import DB_PATH\n\n    statement = sql.strip().rstrip(";").strip()\n    if not re.match(r"^(SELECT|WITH)\\b", statement, flags=re.IGNORECASE):\n        raise ValueError("Solo se permiten consultas SELECT / WITH")\n    if ";" in statement:\n        raise ValueError("Solo se permite una consulta")\n    with sqlite3.connect(DB_PATH.as_uri() + "?mode=ro", uri=True) as conn:\n        conn.execute("PRAGMA query_only=ON")\n        df = pd.read_sql_query(statement, conn)\n    if len(df) > 500:\n        raise ValueError("La consulta supera 500 filas; agrega una agregacion o LIMIT")\n    if df.empty:\n        return "No se creo grafico: la consulta no devolvio filas."\n    result = draw_chart(df.to_json(orient="records", force_ascii=False), columna_x, columna_y, titulo, tipo)\n    return result + " El PNG existe en outputs/; puedes verlo en la interfaz web."\n'''
    actions.write_text(code, encoding='utf-8')

code = agent.read_text(encoding='utf-8')
old = 'from .actions import crear_grafico, exportar_resultados'
new = 'from .actions import crear_grafico, exportar_resultados, grafico_desde_sql'
if old in code:
    code = code.replace(old, new)
else:
    raise SystemExit('ERROR: importacion inesperada en src/agent.py, no modifique agent.py')
old_tools = 'tools = sql_tools + [crear_grafico, exportar_resultados]'
if old_tools in code:
    code = code.replace(old_tools, 'tools = sql_tools + [grafico_desde_sql, crear_grafico, exportar_resultados]')
elif 'grafico_desde_sql' not in code.split('tools =')[-1]:
    raise SystemExit('ERROR: lista de herramientas inesperada en src/agent.py')
code = code.replace('SYSTEM_PROMPT = """', '''SYSTEM_PROMPT = """REGLAS IMPORTANTES DE ARCHIVOS:\nCuando soliciten un grafico, DEBES ejecutar grafico_desde_sql con SQL SELECT real y aliases correctos.\nNo afirmes que generaste una imagen si la herramienta no devuelve 'Grafico generado'.\nNunca inventes nombres, enlaces Markdown ni rutas de archivos.\nCuando grafico_desde_sql confirme que creo un PNG, informa el nombre real de outputs/.\nPara Excel o CSV, ejecuta exportar_resultados y anuncia solo el archivo confirmado.\n''', 1)
agent.write_text(code, encoding='utf-8')
py_compile.compile(str(agent), doraise=True)
py_compile.compile(str(actions), doraise=True)
print('CORRECCION APLICADA. Reinicia web_app.py y solicita el grafico. No se instalaron paquetes.')
