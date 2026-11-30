# Agente de análisis de ventas con Agentic AI y MCP

Proyecto para el ejercicio práctico del semillero: preguntas en lenguaje natural → SQL → tabla, gráfico PNG o CSV/Excel.

**Stack:** Python 3.11+, SQLite, LangChain (motor LangGraph), adaptador `langchain-mcp-adapters`, servidor MCP SQLite local usando el SDK Python `mcp`, OpenAI, Streamlit, Pandas y Matplotlib.

## Funcionalidades

- El LLM infiere la intención; **no usa reglas `if` que busquen palabras predefinidas** en el texto del usuario.
- Consulta SQL real por MCP, en lectura solamente.
- Calcula facturación como `SUM(cantidad * precio)` y unidades como `SUM(cantidad)`.
- Presenta tablas Markdown, gráficos PNG y archivos CSV/XLSX descargables.
- Mantiene contexto de conversación para preguntas sucesivas.
- Incluye CSV de ejemplo y tests automatizados de datos y acciones.

## Inicio rápido (Windows / Linux / macOS)

1. Instala **Python 3.11 o superior**. No se requiere uv ni uvx.
2. Abre una terminal dentro de la carpeta del proyecto y crea un entorno:

   ```bash
   python -m venv .venv
   ```

3. Activa el entorno: en Linux/macOS usa `source .venv/bin/activate`; en Windows PowerShell usa `.venv\Scripts\Activate.ps1`.
4. Instala dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Copia `.env.example` como `.env` y reemplaza `tu_clave_aqui` por tu `OPENAI_API_KEY` real. **No subas `.env` a Git.**
6. Inicializa la base de ejemplo:

   ```bash
   python -m src.seed
   ```

7. Inicia la web:

   ```bash
   streamlit run app.py
   ```

   Alternativa por terminal: `python run_cli.py`.

> El agente inicia el servidor MCP SQLite local mediante `python -m src.mcp_server` usando el SDK MCP ya instalado. El modelo sí requiere Internet y una clave de API activa.

## Preguntas para la demostración

- `Top 5 productos más vendidos por unidades en Medellín; dame tabla y gráfico.`
- `¿Qué vendedor generó mayores ingresos en Bogotá?`
- `Compara la facturación por sede en un gráfico de barras.`
- `Exporta las ventas por vendedor a un archivo CSV.`
- `Ahora hazlo solo para Cali y guárdalo en Excel.`
- `¿Cómo evolucionaron los ingresos mensuales? Haz un gráfico de líneas.`

## Ejemplo SQL generado dinámicamente

```sql
SELECT producto, SUM(cantidad) AS unidades
FROM ventas
WHERE sede = 'Medellín'
GROUP BY producto
ORDER BY unidades DESC
LIMIT 5;
```

La consulta anterior **es solo un ejemplo**; no se almacena como respuesta fija. El LLM formula SQL en cada turno.

## Estructura

```text
app.py                    # Entrada web
run_cli.py                # Entrada de terminal
src/agent.py              # Orquestación LLM y herramientas MCP
src/mcp_server.py         # Servidor SQL MCP local seguro, sin uvx
src/actions.py            # Gráficos y persistencia CSV/Excel
src/seed.py               # CSV -> SQLite
src/config.py             # Rutas compartidas
data/ventas_ejemplo.csv   # 180 ventas ficticias
outputs/                  # Resultados generados (no versionados)
tests/                    # Pruebas
ARQUITECTURA.md           # Diseño y decisiones
EVIDENCIAS.md             # Guía de demostración
```

## Pruebas

```bash
python -m pytest -q
```

Las pruebas verifican siembra de BD, consulta SQLite, parseo JSON de MCP y generación de CSV, XLSX y PNG. **No prueban una conversación real con OpenAI**, pues esa integración depende de credenciales privadas y conectividad.

## Seguridad

- Se prohíben escrituras en el SQL MCP: base abierta en modo read-only y PRAGMA query_only.
- `outputs/` está ignorado en Git; se generan nombres únicos y saneados para evitar rutas arbitrarias.
- No incluyas claves de API ni bases reales con datos personales en el repositorio.
- Aplicación demostrativa, no diseñada para producción multiusuario.

## Publicación en GitHub de la organización

Crear un repositorio de la organización con el nombre `s2026q2a-agente-ventas-<usuario>` (reemplaza `<usuario>` por tu identificador). Desde esta carpeta:

```bash
git init
git add .
git commit -m "feat: agente de ventas con LangGraph y SQL MCP"
git branch -M main
git remote add origin https://github.com/ORGANIZACION/s2026q2a-agente-ventas-USUARIO.git
git push -u origin main
```

Reemplaza `ORGANIZACION` y `USUARIO` por los valores reales. Debes tener permisos de escritura en la organización.
