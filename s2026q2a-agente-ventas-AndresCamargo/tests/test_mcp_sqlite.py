import json
from src.seed import initialize_database
from src.mcp_server import execute_sql, search_objects


def test_mcp_server_readonly():
    initialize_database()
    data = json.loads(search_objects())
    assert any(obj['name'] == 'ventas' for obj in data)
    rows = json.loads(execute_sql('SELECT COUNT(*) AS n FROM ventas'))
    assert rows['rows'][0]['n'] == 180
    denied = json.loads(execute_sql('DELETE FROM ventas'))
    assert 'error' in denied
