# Mejora opcional. Sistema de Alertas Automáticas

## 1. Objetivo

Esta mejora crea alertas automáticas de mantenimiento a partir del índice de salud, la probabilidad de fallo y la detección de anomalías.

## 2. Niveles de alerta

| Alerta | Criterio general |
|---|---|
| Sin alerta | Estado saludable o bajo riesgo sin anomalía relevante |
| Revisar | Riesgo moderado o anomalía detectada |
| Prioritario | Riesgo alto o probabilidad de fallo elevada |
| Crítico | Estado crítico o probabilidad de fallo muy alta |

## 3. Resultados

| maintenance_alert | registros | probabilidad_media_fallo | tasa_fallo_real | anomalias_pct | health_index_medio |
| --- | --- | --- | --- | --- | --- |
| Sin alerta | 467 | 0.062 | 1.285 | 0.000 | 90.502 |
| Revisar | 97 | 0.331 | 23.711 | 44.330 | 64.635 |
| Prioritario | 50 | 0.708 | 78.000 | 32.000 | 46.285 |
| Crítico | 329 | 0.965 | 98.784 | 10.942 | 28.675 |

Grafico generado:

- `outputs/figures/mejoras_opcionales/alertas_mantenimiento.png`

## 4. Interpretación

Las alertas traducen los resultados del modelo a decisiones de mantenimiento. En lugar de mostrar solamente probabilidades, el sistema indica si el registro requiere revisión, atención prioritaria o actuación crítica.

Este enfoque es útil porque en un entorno industrial la decisión final suele depender de niveles de acción claros y no solo de métricas estadísticas.
