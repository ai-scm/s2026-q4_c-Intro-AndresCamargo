"""Servidor MCP SQLite local, mediante SDK MCP ya instalado (sin uv ni uvx).

Transport stdio; herramientas de esquema y SELECT de solo lectura.
"""
import json
import sqlite3
from mcp.server.fastmcp import FastMCP
from .config import DB_PATH

mcp = FastMCP('ventas-sqlite')


def connect_readonly():
    if not DB_PATH.is_file():
        raise FileNotFoundError('Inicializa primero: python -m src.seed')
    con = sqlite3.connect(DB_PATH.as_uri() + '?mode=ro', uri=True, timeout=10)
    con.execute('PRAGMA query_only = ON')
    return con


@mcp.tool()
def search_objects(search_term: str = '') -> str:
    """Descubre el esquema SQL: tablas, vistas y columnas disponibles. Filtra por nombre opcionalmente."""
    with connect_readonly() as con:
        objects = con.execute(
            "SELECT name, type FROM sqlite_master "
            "WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        result = []
        for name, kind in objects:
            if search_term and search_term.lower() not in name.lower():
                continue
            columns = con.execute(f'PRAGMA table_info("{name.replace(chr(34), chr(34)*2)}")').fetchall()
            result.append({'name': name, 'type': kind,
                           'columns': [{'name': c[1], 'type': c[2]} for c in columns]})
    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def execute_sql(sql: str) -> str:
    """Ejecuta exactamente una consulta SQL SELECT de solo lectura en la base de ventas.

    Utiliza SQLite. Devuelve JSON con columns y rows; máximo 500 filas.
    """
    statement = sql.strip().rstrip(';').strip()
    if not statement.lower().startswith(('select ', 'select\n', 'with ', 'with\n')):
        return json.dumps({'error': 'Solo se permiten consultas SELECT / WITH.'})
    try:
        with connect_readonly() as con:
            con.row_factory = sqlite3.Row
            cursor = con.execute(statement)
            if cursor.description is None:
                return json.dumps({'error': 'La consulta debe devolver filas.'})
            columns = [col[0] for col in cursor.description]
            rows = [dict(row) for row in cursor.fetchmany(500)]
            return json.dumps({'columns': columns, 'rows': rows, 'limited_to': 500}, ensure_ascii=False, default=str)
    except (sqlite3.Error, ValueError) as exc:
        return json.dumps({'error': str(exc)}, ensure_ascii=False)


if __name__ == '__main__':
    mcp.run(transport='stdio')
