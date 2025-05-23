# EC Alert

Sistema modular de detección de anomalías en métricas clave del negocio. Integra alertas automáticas con Mattermost, visualización contextual (e.g. Grafana) y limpieza automática de datos antiguos.

---

## 📌 ¿Qué es EC Alert?

`ec_alert` permite:

* Configurar detectores que evalúan KPIs en tiempo real.
* Generar alertas cuando se superan umbrales definidos.
* Notificar automáticamente en canales de Mattermost.
* Mantener la base de datos limpia con retención automática (3 meses).

---

## 🧱 Arquitectura Técnica

### `BaseDetector`: clase base para todos los detectores

Todos los detectores del sistema heredan de esta clase abstracta (`detectors/base.py`).

#### 📐 Atributos principales

* `name`: Nombre legible del detector (opcional).
* `description`: Descripción del resultado.
* `threshold`: Umbral de activación (`float`).
* `kpi_value`: Valor recuperado del KPI.
* `triggered`: Indicador booleano de alerta.
* `notify_channel`: Canal de Mattermost.
* `visualization_link`: Enlace a dashboard.
* `config`: Diccionario completo de configuración.

#### 🧠 Métodos clave

* `evaluate()`: Ejecuta la lógica del detector.
* `get_query_path()`: Ruta al `.sql` correspondiente.
* `load_query()`: Carga el contenido SQL.
* `to_result()`: Devuelve el resultado estructurado.
* `get_default_query_path()` / `get_default_visualization_link()`: deben implementarse en cada subclase.

#### 🔁 Flujo de ejecución

1. `DetectorManager` consulta detectores activos (`status = 'active'`).
2. Crea instancias a partir de `detector_class` y su configuración (`config`).
3. Ejecuta `evaluate()` para cada detector.
4. Si el resultado incluye `triggered: true`, se inserta en `alerts.alert`.

---

## 🧠 Entidades del sistema

### 🔍 Detector

Clase Python con lógica específica para evaluar un KPI. Ejecuta una query SQL y determina si el valor excede un umbral.

### 🚨 Alerta

Registro generado por un detector cuando ocurre una anomalía. Contiene detalles, valores y enlace a visualización.

---

## 🗃️ Modelo de Datos

Base de datos: `alerts`

### Tabla `detector`

```sql
CREATE TABLE detector (
  id INT PRIMARY KEY AUTO_INCREMENT,
  detector_class VARCHAR(255) NOT NULL,
  schedule VARCHAR(64) NOT NULL,
  status VARCHAR(16) NOT NULL,
  config JSON DEFAULT NULL,
  ts DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### Tabla `alert`

```sql
CREATE TABLE alert (
  id INT PRIMARY KEY AUTO_INCREMENT,
  detector_id INT NOT NULL,
  description TEXT,
  kpi_value FLOAT DEFAULT NULL,
  threshold FLOAT DEFAULT NULL,
  visualization_link VARCHAR(1024) DEFAULT NULL,
  notify_channel VARCHAR(100) DEFAULT NULL,
  launched DATETIME DEFAULT NULL,
  ts DATETIME DEFAULT CURRENT_TIMESTAMP,
  KEY (detector_id)
);
```

### 🧹 Retención automática

La tabla `alert` se limpia diariamente con un **event scheduler** que borra registros con más de 3 meses de antigüedad.

---

## 📊 Configuración de Detectores

Cada detector se define como una clase que hereda de `BaseDetector`, con una query SQL, un umbral y parámetros opcionales.

### Config de ejemplo (`config` en JSON):

```json
{
  "threshold": 80,
  "visualization_link": "https://grafana.miempresa.com/dashboard",
  "channel": "sre-alerts",
  "name": "Monitor de Impresiones",
  "description": "Impresiones horarias"
}
```

### 📏 Apéndice: Cómo funciona `ThresholdConfig`

El sistema permite configurar umbrales personalizados por dimensión (ej. por dispositivo, campaña, etc.) mediante la clase `ThresholdConfig`.

#### Modos de configuración:

1. **Umbral global** (aplica a todo):

```json
{
  "threshold": 80
}
```

2. **Umbral por clave** (sin valor por defecto):

```json
{
  "threshold": {
    "mobile": 95,
    "tablet": 60
  }
}
```

3. **Umbral por clave con valor por defecto**:

```json
{
  "threshold": {
    "default": 80,
    "mobile": 95,
    "tablet": 60
  }
}
```

La clave se pasa como argumento a `ThresholdConfig.get("clave")` y retorna el valor configurado o el `default` si está definido.

---

## 🌀 Ejecución con Airflow

Este repositorio **no incluye el DAG de ejecución**, ya que pertenece a un proyecto separado de orquestación con Airflow.

El DAG `alert__dynamic__detector`:

1. Consulta los detectores con cron válido.
2. Ejecuta cada uno en paralelo.
3. Procesa las alertas generadas.

---

## ⚙️ Instalación

```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -e .
```

* Requiere Python 3.8 a 3.11
* Incluye dependencias internas: `db`, `ec_mattermost` (vía Git)

---

## 🚀 Scripts

```bash
  # Ejecutar detectores activos
  python scripts/run_detector.py

  # Procesar alertas pendientes
  python scripts/process_alerts.py

  # Enviar alerta de prueba a Mattermost
  python scripts/run_mattermost_notifier.py
```

---

## 🔍 Estructura del Proyecto

```
ec_alert/
├── alert/                    # Gestión de alertas (envío, marcado, recuperación)
│   └── alert_manager.py
├── config/                  # Configuración general del sistema
│   └── config.yml
├── db_models/               # Definición ORM de las tablas
│   └── models.py
├── detectors/               # Lógica de evaluación por KPI
│   ├── base.py
│   ├── manager.py
│   ├── threshold_config.py
│   ├── detector_total_impressions.py
│   └── detector_total_revenue.py
├── mattermost_notifier/     # Wrapper para enviar mensajes a Mattermost
│   └── notifier.py
├── queries/                 # Archivos .sql con las consultas por detector
│   ├── detector_total_impressions.sql
│   └── detector_total_revenue.sql
├── scripts/                 # Scripts para ejecución manual
│   ├── process_alerts.py
│   ├── run_detector.py
│   └── run_mattermost_notifier.py
├── tests/                   # Directorio vacío reservado para tests futuros
├── MANIFEST.in              # Instrucciones de empaquetado
├── README.md                # Este archivo
├── setup.py                 # Instalador de setuptools
└── .gitignore
```

---

## 🚫 Tests automatizados

No se incluyen tests automáticos por decisión consciente:

> ⚠️ Se recomienda validar los cambios en un entorno de staging antes de desplegar en producción.

---

## 💪 Estado del proyecto

Este sistema está en producción, bajo mantenimiento limitado.
Mejoras como nuevos detectores, visualizaciones o métricas pueden añadirse fácilmente configurando un nuevo detector y su SQL asociado.

---
