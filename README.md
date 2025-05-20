# EC Alert

Sistema de detección de anomalías y notificación de alertas en métricas de negocio, con integración en Mattermost y posibilidad de visualización contextual.

## 🧠 Entidades

### 🔍 Detector
Contiene la lógica para identificar anomalías sobre una métrica concreta o conjunto de métricas.

### 🚨 Alarma (Alert)
Representa una alerta generada por un detector, incluye metadatos necesarios para visualizarla en Mattermost y analizarla posteriormente.

---

## 🗃️ Modelo de Datos

Base de datos: `alert`

### Tabla: `detector`
| Campo           | Tipo     | Descripción                                      |
|----------------|----------|--------------------------------------------------|
| id             | PK       | Identificador único                             |
| detector_class | string   | Nombre de la clase Python del detector          |
| schedule       | string   | Expresión cron con la periodicidad de evaluación|
| status         | string   | Estado del detector: `active` / `inactive`      |
| ts             | datetime | Timestamp de creación o modificación             |

### Tabla: `alert`
| Campo             | Tipo     | Descripción                                                  |
|------------------|----------|--------------------------------------------------------------|
| id               | PK       | Identificador único                                          |
| detector_id      | FK       | Relación con la tabla `detector`                            |
| description      | text     | Descripción de la alerta                                     |
| kpi_value        | float    | Valor de la métrica que disparó la alerta                   |
| threshold        | float    | Umbral definido para la alerta                              |
| visualization_link | string | Enlace a la visualización asociada                          |
| launched         | datetime | Fecha/hora de lanzamiento. `NULL` indica alerta pendiente    |
| ts               | datetime | Timestamp de creación o modificación                         |

---

## 📂 Estructura del Proyecto

```text
ec_alert/
├── detectors/
│   ├── __init__.py
│   ├── base.py
│   ├── detector_total_impressions.py
│   └── detector_total_revenue.py
├── alerts/
│   ├── __init__.py
│   └── alert_manager.py
├── config/
│   └── settings.py
├── db/
│   └── models.py
├── mattermost/
│   └── notifier.py
├── tests/
│   ├── test_detectors/
│   └── test_alerts/
├── .gitignore
├── setup.py
└── README.md
