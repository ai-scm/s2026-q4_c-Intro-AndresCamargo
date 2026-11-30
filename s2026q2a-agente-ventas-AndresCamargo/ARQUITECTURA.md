# Arquitectura técnica — SalesIntelligence

## 1. Descripción general

SalesIntelligence es un agente inteligente diseñado para analizar información comercial mediante lenguaje natural.

Su arquitectura integra un framework de agentes, un modelo de lenguaje alojado en AWS, herramientas conectadas mediante MCP y una base de datos relacional.

El sistema permite ejecutar consultas SQL dinámicas, mantener conversaciones contextuales, generar visualizaciones y exportar resultados.

## 2. Arquitectura del sistema

```text
                       USUARIO
                          |
                          v
                 INTERFAZ WEB
              HTML + CSS + JavaScript
                          |
                          v
                    web_app.py
                 Servidor HTTP Python
                          |
                          v
                    LANGGRAPH
                  Orquestación del agente
                          |
                          v
                   AWS BEDROCK
                 Amazon Nova Lite
                          |
                          v
                 SELECCIÓN DE TOOLS
                          |
                +---------+----------+
                |                    |
                v                    v
          SERVIDOR MCP         HERRAMIENTAS
           SQLite SQL          DE RESULTADOS
                |                    |
                v               +----+----+
             SQLITE             |         |
                            Matplotlib   CSV/XLSX
```

## 3. Componentes principales

### 3.1. Interfaz web

**Archivo:** `web_app.py`

Se desarrolló una interfaz web utilizando HTML, CSS y JavaScript, conectada con un servidor HTTP implementado en Python.

Permite enviar solicitudes, visualizar respuestas, mantener conversaciones y descargar archivos generados.

Esta implementación evita depender de frameworks adicionales para la interfaz.

### 3.2. Framework de agentes

**Archivo:** `src/agent.py`

El agente utiliza LangChain sobre LangGraph para coordinar las interacciones entre el modelo de lenguaje y las herramientas externas.

Sus responsabilidades incluyen:

- Recibir las solicitudes del usuario.
- Proporcionar contexto y herramientas al modelo.
- Coordinar las llamadas a herramientas.
- Procesar los resultados.
- Construir respuestas en lenguaje natural.

La selección de herramientas se realiza mediante el modelo de lenguaje, sin depender de reglas basadas en palabras clave.

### 3.3. Modelo de inteligencia artificial

**Servicio:** Amazon Bedrock

**Modelo:** Amazon Nova Lite (`amazon.nova-lite-v1:0`)

Se utiliza Amazon Bedrock para interpretar las solicitudes, formular consultas SQL y seleccionar las herramientas necesarias.

La integración se implementa mediante `langchain-aws` y `ChatBedrockConverse`.

La autenticación utiliza credenciales administradas mediante AWS IAM Identity Center.

La región configurada es `us-east-1`.

### 3.4. Integración MCP

**Archivo:** `src/mcp_server.py`

Se utiliza Model Context Protocol (MCP) como mecanismo de comunicación entre el agente y las herramientas de consulta SQL.

El servidor MCP fue implementado utilizando el SDK oficial de Python.

El cliente del agente utiliza `langchain-mcp-adapters` para descubrir y ejecutar las herramientas disponibles.

La comunicación se realiza mediante el transporte estándar `stdio`.

El servidor se inicia utilizando Python.

### 3.5. Base de datos

**Tecnología:** SQLite

La base contiene una tabla denominada `ventas` con los siguientes campos:

```sql
id
vendedor
sede
producto
cantidad
precio
fecha
```

Se utilizan 180 registros ficticios cargados desde un archivo CSV.

La base de datos permite analizar productos, vendedores, sedes, cantidades, precios e ingresos.

La facturación se calcula mediante la expresión:

```sql
SUM(cantidad * precio)
```

Las consultas SQL se ejecutan en modo de solo lectura.

### 3.6. Herramientas adicionales

**Archivo:** `src/actions.py`

El sistema incorpora herramientas para generar resultados adicionales a las respuestas textuales.

**Visualización:** Matplotlib permite crear gráficos y guardarlos como imágenes PNG.

**Exportación:** Pandas permite generar archivos CSV y Excel.

Los archivos generados se almacenan en el directorio `outputs/`.

## 4. Flujo de ejecución

1. El usuario escribe una solicitud en la interfaz web.
2. El servidor Python recibe la petición.
3. LangGraph entrega la solicitud al modelo Amazon Nova Lite.
4. El modelo interpreta la intención del usuario.
5. Cuando necesita información, selecciona una herramienta MCP.
6. El servidor MCP ejecuta la consulta SQL sobre SQLite.
7. Los resultados regresan al agente.
8. El modelo interpreta los datos y construye la respuesta.
9. Si la solicitud requiere una acción adicional, el agente puede utilizar las herramientas de gráficos o exportación.
10. La interfaz presenta los resultados al usuario.

## 5. Conversaciones contextuales

El sistema conserva el historial reciente de conversación.

Esto permite realizar preguntas relacionadas sin repetir completamente la solicitud anterior.

Por ejemplo:

**Usuario:** ¿Cuáles son los cinco productos más vendidos?

**Usuario:** Ahora muéstrame solamente los de Bogotá.

El agente interpreta la segunda pregunta utilizando el contexto de la primera.

## 6. Seguridad

Se implementan las siguientes medidas:

- Consultas SQL restringidas a lectura.
- Separación entre lógica del agente y acceso a datos.
- Credenciales AWS administradas fuera del código fuente.
- Exclusión de archivos sensibles mediante `.gitignore`.
- Almacenamiento local de resultados.
- Uso de datos ficticios para la demostración.

La aplicación está diseñada como prototipo académico y no como plataforma empresarial de producción.

## 7. Decisiones técnicas

### Amazon Bedrock

Se seleccionó Amazon Bedrock para integrar un modelo de lenguaje mediante los servicios de AWS.

Amazon Nova Lite permite interpretar solicitudes y realizar llamadas a herramientas.

### LangGraph

Se utilizó LangGraph para desarrollar un agente capaz de coordinar interacciones con herramientas y ejecutar acciones según las solicitudes del usuario.

### MCP

El protocolo MCP permite separar las herramientas de acceso a datos de la lógica del agente.

Se implementó un servidor MCP local utilizando Python para evitar dependencias adicionales durante la ejecución.

### SQLite

Se seleccionó SQLite por su facilidad de configuración y su compatibilidad con consultas SQL.

### Interfaz web propia

Se desarrolló una interfaz HTML conectada a un servidor Python para ofrecer una experiencia gráfica sin depender de Streamlit.

## 8. Posibilidades de evolución

La arquitectura puede ampliarse para incorporar:

- Conexión con bases de datos empresariales.
- Integración con sistemas ERP y CRM.
- Análisis de grandes volúmenes de información.
- Generación automatizada de reportes comerciales.
- Autenticación y control de acceso por usuario.
- Registro y auditoría de consultas.
- Nuevas herramientas MCP.

## 9. Valor empresarial

SalesIntelligence busca facilitar el acceso a información comercial y reducir la dependencia de conocimientos técnicos para realizar análisis.

Sus principales beneficios potenciales son:

- Consultas comerciales mediante lenguaje natural.
- Mayor autonomía para usuarios de negocio.
- Automatización de análisis repetitivos.
- Facilidades para identificar tendencias.
- Apoyo a la toma de decisiones comerciales.

Estos beneficios requieren validación cuantitativa antes de afirmar mejoras reales de productividad.
