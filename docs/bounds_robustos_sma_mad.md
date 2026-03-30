# Bounds robustos: SMA + MAD

## Contexto

Los detectores de distribución de ec_alert (ModalOptions, PaywallViews, Checkout, etc.) evalúan si una métrica horaria está fuera de un rango esperado calculado sobre datos históricos.

El enfoque actual usa **media (avg) + desviación estándar (stddev)** sobre una ventana de 6 meses:

```
centro = avg(histórico, misma hora)
dispersión = stddev(histórico, misma hora)
upper_bound = centro + threshold × dispersión
lower_bound = centro - threshold × dispersión
```

### Problema

Cuando hay un **cambio de régimen** (la métrica pasa de un nivel estable a otro), el avg tarda meses en adaptarse porque arrastra datos del régimen viejo. Esto genera alertas continuas que no son anomalías reales — son el nuevo nivel normal.

Ejemplo real (marzo 2026): el ratio modal_options/closed_pv pasó de ~55 a ~72 por una caída de tráfico de Google Discover. Con 6 meses de histórico, avg=55, upper_bound=67. El ratio a 72 disparaba alerta **cada hora** (140+/semana).

## Solución: SMA (centro) + MAD (dispersión)

Separar el **centro** de la **dispersión** usando estadísticas con propiedades diferentes:

```
centro     = SMA(14 días, misma hora)         → se adapta rápido al nuevo nivel
dispersión = MAD(N meses, misma hora) × 1.4826 → estable, resistente a outliers
upper_bound = centro + threshold × dispersión
lower_bound = centro - threshold × dispersión
```

### Componentes

#### SMA (Simple Moving Average) — 14 días

- Promedio de los últimos 14 valores de la **misma hora del día**
- Ejemplo: para evaluar las 10:00 del martes, promedia las 10:00 de los últimos 14 días
- Se adapta al nuevo régimen en ~2 semanas
- Después de un cambio de nivel, deja de alertar cuando el SMA alcanza el nuevo nivel

#### MAD (Median Absolute Deviation) — ventana larga (3-6 meses)

- Medida de dispersión robusta, equivalente robusto del stddev
- Cálculo: `MAD = mediana( |x - mediana(x)| )`
- Se multiplica por **1.4826** para convertir a equivalente de stddev (bajo distribución normal)
- No se infla con outliers ni con cambios de régimen
- Mantiene los bounds con un ancho estable

### Por qué funciona

| Situación | avg+stddev (actual) | SMA+MAD (propuesto) |
|---|---|---|
| **Pico puntual** (85, vuelve a 72) | Alerta ✓ | Alerta ✓ (85 > upper) |
| **Cambio de régimen** (55→72, se queda) | Alerta perpetua ✗ (140/semana) | Alerta ~2 semanas, luego para ✓ |
| **Caída real** (72→40) | Alerta ✓ | Alerta ✓ (40 < lower) |

### Ejemplo numérico

```
Régimen viejo (6 meses): ratio ~55, stddev ~8
Régimen nuevo (2 semanas): ratio ~72

Con avg+stddev (actual):
  centro = 55, dispersión = 8
  upper = 55 + 1.5 × 8 = 67
  ratio 72 > 67 → ALERTA (falso positivo)

Con SMA+MAD (propuesto):
  centro = SMA(14d) = 70, dispersión = MAD × 1.4826 ≈ 7
  upper = 70 + 1.5 × 7 = 80.5
  ratio 72 < 80.5 → NO alerta ✓
  ratio 85 > 80.5 → ALERTA ✓ (anomalía real)
```

## Implementación

### En Grafana (prototipo validado)

Query en: `ec_alert/queries/grafana_modal_options_robust_bounds.sql`

La query usa:
- CTE `historic_data`: calcula el ratio por hora
- CTE `current_data`: filtra al rango visible de Grafana
- `LATERAL JOIN` con:
  - Subconsulta SMA: `AVG(últimos 14 días, misma hora)`
  - Subconsulta MAD: mediana de desviaciones absolutas respecto a la mediana histórica
- Variables Grafana: `$__timeFrom()`, `$__timeFilter()`, `$delta_window`

### En el detector Python (pendiente)

Implementar en `base_evaluation_detectors.py`:
1. Modificar la query SQL para devolver los datos individuales del histórico (no solo avg/stddev)
2. En Python, calcular SMA(14d) y MAD sobre los datos raw
3. Calcular bounds con SMA ± threshold × MAD × 1.4826
4. Evaluar triggered/critical con los nuevos bounds

Alternativa: calcular todo en SQL (como el prototipo de Grafana) y devolver los bounds ya calculados.

### Parámetros configurables

| Parámetro | Valor propuesto | Dónde se configura |
|---|---|---|
| Ventana SMA | 14 días | Query SQL (hardcoded o config) |
| Ventana MAD | `$delta_window` meses (3-6) | Config detector / variable Grafana |
| Factor MAD→stddev | 1.4826 (constante estadística) | Hardcoded |
| Threshold | 1.5 (actual) | `alerts.detector.config` |

### Aplicabilidad

Se aplica a **todos los detectores Distribution y LowerDistribution**:
- ModalOptionsClosedPageviewsRatioDetector
- PaywallViewsHardTotalDetector / SubscriberDetector
- PaywallViewsDynamicTotalDetector / SubscriberDetector
- CheckoutSubscribedSuccessWebDetector / NativeAppDetector
- FixedButtonDetector
- PaymentMethodDetector

Los detectores MovingAverage (TotalImpressions, TotalRevenue, etc.) ya usan una ventana corta (4 semanas) y no tienen este problema.
