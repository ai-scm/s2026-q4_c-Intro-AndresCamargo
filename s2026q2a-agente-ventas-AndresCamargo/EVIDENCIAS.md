# Guía de demostración y evidencias

## Checklist para grabación o sustentación

1. Mostrar `data/ventas_ejemplo.csv` y `src/seed.py`; ejecutar `python -m src.seed`.
2. Mostrar `src/agent.py` explicando `MultiServerMCPClient`, el servidor SQLite y `create_agent`.
3. Mostrar `src/actions.py`: herramientas `crear_grafico` y `exportar_resultados`.
4. Ejecutar `streamlit run app.py`.
5. Consultar **Top 5 productos más vendidos en Medellín** con tabla y gráfico.
6. Preguntar **vendedor con mayor facturación en Bogotá**; corroborar que el agente usa `SUM(cantidad * precio)`.
7. Pedir **exportar facturación por vendedor a CSV**, descargarlo y abrirlo.
8. Seguir con **ahora solo Cali y en Excel**: demuestra memoria conversacional e intención flexible.
9. Mostrar que se generaron archivos en `outputs/` y ejecutar `python -m pytest -q`.
10. Mostrar el repositorio en la organización, con README, arquitectura y código fuente.

## Verificación manual de ejemplo

```sql
SELECT producto, SUM(cantidad) AS unidades
FROM ventas WHERE sede='Medellín'
GROUP BY producto ORDER BY unidades DESC LIMIT 5;

SELECT vendedor, SUM(cantidad*precio) AS ingresos
FROM ventas WHERE sede='Bogotá'
GROUP BY vendedor ORDER BY ingresos DESC LIMIT 1;
```

## Alcance de la evidencia

No se incluyen capturas de conversaciones ni resultados de API fabricados. Ejecuta la interfaz con tu clave activa para obtener evidencia genuina.
