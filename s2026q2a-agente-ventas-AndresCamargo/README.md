# SalesIntelligence — Agente inteligente de análisis de ventas

Se integra **Agentic AI, LangGraph, Amazon Bedrock, MCP y SQLite**, permitiendo transformar preguntas de negocio en consultas SQL y generar resultados mediante tablas, gráficos y archivos descargables.

## 1. Descripción del proyecto

SalesIntelligence busca facilitar el acceso a la información comercial sin necesidad de que los usuarios conozcan SQL o herramientas especializadas de análisis de datos.

A través de una interfaz web, el usuario puede realizar preguntas sobre productos, vendedores, sedes y facturación.

El agente interpreta cada solicitud, determina qué herramientas necesita utilizar, ejecuta consultas sobre la base de datos y presenta los resultados.

La aplicación también permite mantener conversaciones contextuales y solicitar acciones adicionales, como generar gráficos o exportar información.

## 2. Tecnologías utilizadas

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.11+ |
| Framework de agentes | LangChain sobre LangGraph |
| Modelo de lenguaje | Amazon Nova Lite |
| Servicio de IA | Amazon Bedrock |
| Autenticación AWS | IAM Identity Center (SSO) |
| Integración de herramientas | Model Context Protocol (MCP) |
| Servidor MCP | SDK oficial de Python |
| Base de datos | SQLite |
| Procesamiento de datos | Pandas |
| Visualización | Matplotlib |
| Exportación | CSV y Excel |
| Interfaz web | HTML, CSS, JavaScript y servidor HTTP en Python |

## 3. Arquitectura

El sistema utiliza una arquitectura modular:

```text
                     USUARIO
                        |
                        v
              INTERFAZ WEB (HTML)
                        |
                        v
                SERVIDOR PYTHON
                        |
                        v
                AGENTE LANGGRAPH
                        |
                        v
            AMAZON BEDROCK - NOVA LITE
                        |
                        v
                HERRAMIENTAS MCP
                        |
                        v
                  SQLITE
                        |
                        v
             RESULTADOS Y ACCIONES
                        |
              +---------+---------+
              |         |         |
            TABLAS    GRAFICOS   CSV/EXCEL
```

### Funcionamiento

1. El usuario realiza una solicitud en lenguaje natural.
2. LangGraph coordina la ejecución del agente.
3. Amazon Nova Lite interpreta la intención de la solicitud.
4. El agente selecciona las herramientas necesarias.
5. El servidor MCP permite consultar la base SQLite.
6. El agente procesa los resultados y genera una respuesta.
7. Si corresponde, ejecuta herramientas para generar gráficos o exportar archivos.
8. La interfaz muestra los resultados y permite descargar los archivos generados.

El agente **no depende de palabras clave predefinidas** para seleccionar las acciones. Utiliza un modelo de lenguaje para interpretar las instrucciones del usuario.

## 4. Funcionalidades

- Interpretación de preguntas comerciales en lenguaje natural.
- Generación dinámica de consultas SQL.
- Consulta de información mediante MCP.
- Análisis de ventas por producto, vendedor y sede.
- Cálculo de facturación mediante `SUM(cantidad * precio)`.
- Identificación de productos y vendedores con mayores ventas.
- Conversaciones con contexto.
- Generación de gráficos mediante Matplotlib.
- Exportación de resultados a CSV y Excel.
- Descarga de archivos desde la interfaz web.

## 5. Base de datos

El proyecto utiliza SQLite con una tabla denominada `ventas`.

| Campo | Descripción |
|---|---|
| id | Identificador de la venta |
| vendedor | Nombre del vendedor |
| sede | Sede donde se realizó la venta |
| producto | Producto vendido |
| cantidad | Unidades vendidas |
| precio | Precio unitario |
| fecha | Fecha de la venta |

Se incluyen **180 registros ficticios** para demostrar el funcionamiento.

La información se carga desde:

```text
data/ventas_ejemplo.csv
```

Para inicializar la base de datos:

```bash
python -m src.seed
```

## 6. Instalación y configuración

### Requisitos

- Python 3.11 o superior.
- Acceso autorizado a Amazon Bedrock.
- Credenciales AWS configuradas mediante IAM Identity Center.
- Dependencias especificadas en `requirements.txt`.

### Crear el entorno virtual

```bash
python -m venv .venv
```

Activarlo en Linux:

```bash
source .venv/bin/activate
```

En Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

Las dependencias del agente incluyen:

- langchain
- langgraph
- langchain-aws
- langchain-mcp-adapters
- mcp
- boto3
- pandas
- matplotlib
- openpyxl
- python-dotenv

No se necesita instalar `uv` ni `uvx`.

### Configurar AWS

El proyecto utiliza Amazon Bedrock mediante un perfil AWS SSO.

Configurar el acceso:

```bash
aws configure sso
```

Durante el proceso, seleccionar la cuenta y el rol autorizados por la organización.

Para la configuración utilizada en el desarrollo, el perfil se denomina:

```text
empresa
```

Verificar la autenticación:

```bash
aws sts get-caller-identity --profile empresa
```

La región utilizada es:

```text
us-east-1
```

El modelo configurado es:

```text
amazon.nova-lite-v1:0
```

**Importante:** la cuenta AWS debe contar con permisos para invocar el modelo. El uso de Amazon Bedrock puede generar costos.

No deben incluirse credenciales, tokens ni información sensible en el repositorio.

## 7. Ejecución

### Inicializar la base de datos

```bash
python -m src.seed
```

### Iniciar la aplicación web

```bash
python web_app.py
```

Abrir en el navegador:

```text
http://127.0.0.1:8765
```

La aplicación permite interactuar con el agente, visualizar resultados y descargar archivos generados.

### Alternativa por terminal

```bash
python run_cli.py
```

Esta opción permite utilizar el agente sin interfaz gráfica.

## 8. Ejemplos de consultas

**Análisis de productos**

```text
¿Cuáles son los cinco productos más vendidos?
```

**Análisis contextual**

```text
Ahora muéstrame solamente los de Bogotá.
```

**Análisis de vendedores**

```text
¿Cuál fue el vendedor con mayores ingresos en Medellín?
```

**Visualización**

```text
Genera un gráfico de barras con los ingresos totales por sede.
```

**Exportación**

```text
Exporta a CSV las ventas totales por vendedor.
```

**Análisis temporal**

```text
¿Cómo evolucionaron los ingresos mensuales?
```

## 9. Estructura del proyecto

```text
SalesIntelligence/
|
|-- src/
|   |-- agent.py
|   |-- mcp_server.py
|   |-- actions.py
|   |-- config.py
|   |-- seed.py
|
|-- data/
|   |-- ventas_ejemplo.csv
|
|-- outputs/
|
|-- tests/
|
|-- web_app.py
|-- run_cli.py
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- README.md
|-- ARQUITECTURA.md
```

### Componentes principales

**`agent.py`**

Configura Amazon Bedrock, inicializa el agente y registra las herramientas disponibles.

**`mcp_server.py`**

Implementa el servidor MCP que proporciona acceso controlado a SQLite.

**`actions.py`**

Implementa las herramientas de visualización y exportación.

**`web_app.py`**

Implementa la interfaz web para interactuar con el agente.

**`seed.py`**

Carga los datos de ejemplo y prepara la base de datos.

## 10. Pruebas

El proyecto incluye pruebas automatizadas.

Para ejecutarlas:

```bash
python -m pytest -q
```

Estas pruebas permiten verificar componentes como la inicialización de datos, consultas SQLite y generación de archivos.

La integración completa con Amazon Bedrock requiere credenciales autorizadas y conectividad.

## 11. Seguridad y limitaciones

- La base de datos se consulta en modo de solo lectura.
- Las herramientas SQL están restringidas para evitar modificaciones de información.
- Las credenciales de AWS no se almacenan en el código fuente.
- Los archivos generados se guardan localmente.
- La aplicación está orientada a demostración y desarrollo.
- No incluye autenticación de usuarios finales ni controles de acceso multiusuario.
- El uso de Amazon Bedrock requiere permisos y puede generar costos.

## 12. Valor empresarial

SalesIntelligence demuestra cómo la inteligencia artificial puede facilitar el acceso a información comercial.

Entre sus posibles aplicaciones se encuentran:

**Acceso democratizado a los datos:** permite realizar consultas sin conocimientos técnicos de SQL.

**Agilidad en el análisis:** facilita obtener información comercial mediante preguntas directas.

**Automatización:** permite generar reportes, gráficos y archivos sin construir manualmente cada consulta.

**Apoyo a decisiones comerciales:** facilita identificar productos con mayor demanda, comparar sedes y analizar vendedores.

**Escalabilidad:** gracias a su arquitectura modular, podría adaptarse a otras fuentes de información y sistemas empresariales.

Estos beneficios son potenciales y requieren validación mediante pruebas de desempeño en un entorno empresarial real.

## 13. Conclusión

SalesIntelligence demuestra la integración de modelos de lenguaje, frameworks de agentes y herramientas externas para construir soluciones de análisis de datos.

Su principal aporte consiste en transformar consultas técnicas sobre bases de datos en interacciones accesibles mediante lenguaje natural.

El proyecto establece una base para desarrollar asistentes empresariales que permitan aprovechar la información disponible y facilitar la toma de decisiones.
