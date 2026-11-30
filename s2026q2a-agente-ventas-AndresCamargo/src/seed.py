"""Crea/recrea la base SQLite desde el CSV incluido."""
import csv
import sqlite3
from .config import CSV_PATH, DB_PATH


def initialize_database() -> int:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DROP TABLE IF EXISTS ventas")
        conn.execute("""CREATE TABLE ventas (
            id INTEGER PRIMARY KEY,
            vendedor TEXT NOT NULL,
            sede TEXT NOT NULL,
            producto TEXT NOT NULL,
            cantidad INTEGER NOT NULL CHECK(cantidad > 0),
            precio REAL NOT NULL CHECK(precio >= 0),
            fecha TEXT NOT NULL
        )""")
        with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
        conn.executemany(
            "INSERT INTO ventas (id,vendedor,sede,producto,cantidad,precio,fecha) "
            "VALUES (:id,:vendedor,:sede,:producto,:cantidad,:precio,:fecha)", rows
        )
        conn.execute("CREATE INDEX idx_ventas_sede_fecha ON ventas(sede, fecha)")
        return len(rows)


if __name__ == "__main__":
    print(f"Base inicializada: {initialize_database()} ventas")
