"""Herramientas locales de presentación, independientes del servidor SQL MCP."""
import io
import json
import re
from pathlib import Path
from uuid import uuid4

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from langchain_core.tools import tool
from .config import OUTPUT_DIR


def normalize_rows(data_json: str) -> pd.DataFrame:
    """Acepta lista de objetos o respuesta MCP {columns,rows}."""
    data = json.loads(data_json)
    if isinstance(data, dict) and "columns" in data and "rows" in data:
        cols, rows = data["columns"], data["rows"]
        if rows and isinstance(rows[0], dict):
            return pd.DataFrame(rows).reindex(columns=cols)
        return pd.DataFrame(rows, columns=cols)
    if isinstance(data, list) and all(isinstance(item, dict) for item in data):
        return pd.DataFrame(data)
    raise ValueError("Los datos deben ser JSON: lista de objetos o {columns, rows}.")


def safe_stem(value: str) -> str:
    stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", value).strip("_")[:45]
    return stem or "resultado"


def store_table(data_json: str, filename: str, format: str) -> str:
    df = normalize_rows(data_json)
    if df.empty:
        return "No se creó archivo: la consulta no devolvió filas."
    ext = format.lower().strip(".")
    if ext not in {"csv", "xlsx"}:
        raise ValueError("Formato permitido: csv o xlsx")
    output = OUTPUT_DIR / f"{safe_stem(Path(filename).stem)}_{uuid4().hex[:8]}.{ext}"
    if ext == "csv":
        df.to_csv(output, index=False, encoding="utf-8-sig")
    else:
        df.to_excel(output, index=False, engine="openpyxl")
    return f"Archivo generado: {output.name} ({len(df)} filas)."


def draw_chart(data_json: str, x: str, y: str, title: str, chart_type: str = "bar") -> str:
    df = normalize_rows(data_json)
    if df.empty:
        return "No se creó gráfico: no hay registros."
    if x not in df.columns or y not in df.columns:
        raise ValueError(f"Columnas no disponibles. Columnas: {list(df.columns)}")
    if chart_type not in {"bar", "line", "pie"}:
        raise ValueError("Tipo permitido: bar, line, pie")
    values = pd.to_numeric(df[y], errors="coerce")
    valid = values.notna()
    if not valid.any():
        raise ValueError("La variable y debe contener números")
    df = df.loc[valid].copy()
    df[y] = values.loc[valid]
    fig, ax = plt.subplots(figsize=(9, 5))
    if chart_type == "bar":
        ax.bar(df[x].astype(str), df[y])
        ax.set_ylabel(y)
        ax.tick_params(axis="x", labelrotation=35)
    elif chart_type == "line":
        ax.plot(df[x].astype(str), df[y], marker="o")
        ax.set_ylabel(y)
        ax.tick_params(axis="x", labelrotation=35)
    else:
        if (df[y] < 0).any() or df[y].sum() <= 0:
            raise ValueError("Los valores de un gráfico circular deben ser no negativos y sumar más que cero")
        ax.pie(df[y], labels=df[x].astype(str), autopct="%1.1f%%")
    ax.set_title(title)
    fig.tight_layout()
    output = OUTPUT_DIR / f"grafico_{uuid4().hex[:8]}.png"
    fig.savefig(output, dpi=150)
    plt.close(fig)
    return f"Gráfico generado: {output.name}."


@tool
def exportar_resultados(data_json: str, nombre_archivo: str, formato: str = "csv") -> str:
    """Guarda resultados previamente obtenidos con execute_sql como CSV o Excel xlsx.

    data_json: arreglo JSON de objetos o {columns,rows} con valores reales consultados.
    nombre_archivo: nombre descriptivo, sin ruta.
    formato: csv o xlsx.
    """
    return store_table(data_json, nombre_archivo, formato)


@tool
def crear_grafico(data_json: str, columna_x: str, columna_y: str,
                  titulo: str, tipo: str = "bar") -> str:
    """Genera una imagen PNG usando resultados reales de execute_sql.

    data_json: arreglo JSON de objetos o {columns,rows}.
    columna_x: nombre exacto de la columna para etiquetas.
    columna_y: nombre exacto de la columna numérica.
    titulo: título del gráfico. tipo: bar, line o pie.
    """
    return draw_chart(data_json, columna_x, columna_y, titulo, tipo)


@tool
def grafico_desde_sql(sql: str, columna_x: str, columna_y: str, titulo: str, tipo: str = "bar") -> str:
    """Ejecuta SELECT sobre SQLite y GUARDA un grafico PNG real de los resultados.

    Usa esta herramienta para solicitudes de graficos. Escribe SQL SELECT que agrupe
    las ventas y produzca dos columnas con los alias columna_x y columna_y.
    Por ejemplo: SELECT sede, SUM(cantidad*precio) AS ingresos FROM ventas GROUP BY sede.
    Responde con el nombre exacto devuelto por la herramienta; no inventes archivos.
    """
    import sqlite3
    from .config import DB_PATH

    statement = sql.strip().rstrip(";").strip()
    if not re.match(r"^(SELECT|WITH)\b", statement, flags=re.IGNORECASE):
        raise ValueError("Solo se permiten consultas SELECT / WITH")
    if ";" in statement:
        raise ValueError("Solo se permite una consulta")
    with sqlite3.connect(DB_PATH.as_uri() + "?mode=ro", uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        df = pd.read_sql_query(statement, conn)
    if len(df) > 500:
        raise ValueError("La consulta supera 500 filas; agrega una agregacion o LIMIT")
    if df.empty:
        return "No se creo grafico: la consulta no devolvio filas."
    result = draw_chart(df.to_json(orient="records", force_ascii=False), columna_x, columna_y, titulo, tipo)
    return result + " El PNG existe en outputs/; puedes verlo en la interfaz web."
