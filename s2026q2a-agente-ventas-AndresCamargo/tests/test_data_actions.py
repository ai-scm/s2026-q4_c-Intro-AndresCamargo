import json
import sqlite3
from src.seed import initialize_database
from src.config import DB_PATH
from src.actions import normalize_rows, store_table, draw_chart


def test_seed_and_query():
    n = initialize_database()
    assert n >= 100
    with sqlite3.connect(DB_PATH) as conn:
        count = conn.execute("SELECT COUNT(*) FROM ventas").fetchone()[0]
        assert count == n
        row = conn.execute("SELECT SUM(cantidad) FROM ventas WHERE sede='Medellín'").fetchone()
        assert row[0] > 0


def test_normalize_mcp_format():
    df = normalize_rows(json.dumps({"columns": ["producto", "unidades"],
                                    "rows": [["Café", 12], ["Mouse", 4]]}))
    assert df.shape == (2, 2)


def test_export_and_chart():
    records = json.dumps([{"vendedor": "Ana", "total": 100},
                          {"vendedor": "Luis", "total": 150}])
    csv_msg = store_table(records, "test_ventas", "csv")
    xlsx_msg = store_table(records, "test_ventas", "xlsx")
    chart_msg = draw_chart(records, "vendedor", "total", "Ventas")
    assert ".csv" in csv_msg and ".xlsx" in xlsx_msg and ".png" in chart_msg
