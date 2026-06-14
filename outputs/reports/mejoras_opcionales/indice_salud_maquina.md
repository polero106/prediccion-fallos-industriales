# Mejora opcional. Índice de Salud de la Máquina

## 1. Objetivo

Esta mejora opcional define un indicador propio para resumir el estado operativo de cada máquina o registro en una escala de 0 a 100.

Un valor alto indica mejor salud operativa. Un valor bajo indica mayor riesgo de fallo.

## 2. Variables utilizadas

El índice combina cuatro componentes:

- `probabilidad_fallo`: probabilidad estimada por el modelo Random Forest.
- `lof_anomaly`: indicador de comportamiento anómalo detectado en la Fase 4.
- `risk_score`: puntuación sintética creada en la Fase 3.
- `environmental_mechanical_risk`: indicador combinado de riesgo ambiental y mecánico.

## 3. Fórmula

```text
machine_risk_index =
    0.50 * probabilidad_fallo
  + 0.20 * lof_anomaly
  + 0.20 * risk_score_normalizado
  + 0.10 * environmental_mechanical_risk_normalizado

machine_health_index = 100 * (1 - machine_risk_index)
```

## 4. Niveles de salud

| Rango del índice | Estado |
|---|---|
| 85 - 100 | Saludable |
| 70 - 84.99 | Bajo riesgo |
| 50 - 69.99 | Riesgo moderado |
| 30 - 49.99 | Riesgo alto |
| 0 - 29.99 | Estado crítico |

## 5. Resultados

| machine_health_status | registros | probabilidad_media_fallo | tasa_fallo_real | anomalias_pct | health_index_medio |
| --- | --- | --- | --- | --- | --- |
| Saludable | 381 | 0.037 | 0.262 | 0.000 | 92.832 |
| Bajo riesgo | 104 | 0.152 | 4.808 | 17.308 | 79.132 |
| Riesgo moderado | 92 | 0.449 | 39.130 | 27.174 | 61.248 |
| Riesgo alto | 155 | 0.879 | 91.613 | 10.323 | 38.986 |
| Estado crítico | 211 | 0.980 | 99.052 | 17.062 | 23.725 |

Gráficos generados:

- `outputs/figures/mejoras_opcionales/distribucion_health_index.png`
- `outputs/figures/mejoras_opcionales/estado_salud_maquina.png`

## 6. Interpretación

El índice de salud convierte la salida del modelo y las señales de anomalía en una métrica operativa fácil de interpretar. Esto permite priorizar máquinas o registros según su estado, no solo según una probabilidad aislada.

Desde una perspectiva industrial, este indicador puede usarse para ordenar revisiones, planificar mantenimiento preventivo y comunicar el estado del sistema a perfiles no técnicos.
