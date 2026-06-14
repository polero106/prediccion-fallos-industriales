# Fase 4. Detección de anomalías

## 1. Objetivo

Esta fase incorpora técnicas no supervisadas de detección de anomalías para identificar comportamientos atípicos en los sensores industriales. La variable `fail` no se utiliza para entrenar los detectores; se reserva para evaluar posteriormente si las anomalías detectadas coinciden con fallos.

## 2. Dataset utilizado

Se utiliza `data/processed/data_features.csv`, generado en la Fase 3. Este dataset contiene variables originales, transformaciones y nuevas características basadas en conocimiento del dominio.

## 3. Variables utilizadas para detectar anomalías

| variable |
| --- |
| footfall_log |
| AQ |
| USS |
| CS |
| VOC |
| RP |
| IP |
| Temperature |
| air_risk_index |
| ultrasonic_risk |
| environmental_mechanical_risk |
| risk_score |
| operating_load_index |

## 4. Técnicas aplicadas

Se aplican dos técnicas:

- `Local Outlier Factor`: técnica principal. Detecta observaciones con baja densidad local respecto a sus vecinos.
- `Distancia robusta`: técnica secundaria de contraste basada en mediana y desviacion absoluta mediana.

En ambos casos se usa una contaminacion esperada del 10%, es decir, se permite que aproximadamente ese porcentaje de registros sea marcado como anomalo.

## 5. Escalado previo

Las variables se estandarizan antes de entrenar los detectores porque tienen escalas diferentes.

Parametros guardados en `outputs/reports/fase4/fase4_scaling_params.csv`.

| variable | media | desviacion_tipica |
| --- | --- | --- |
| footfall_log | 3.076 | 2.383 |
| AQ | 4.327 | 1.438 |
| USS | 2.940 | 1.384 |
| CS | 5.393 | 1.269 |
| VOC | 2.844 | 2.273 |
| RP | 47.042 | 16.423 |
| IP | 4.564 | 1.599 |
| Temperature | 16.327 | 5.973 |
| air_risk_index | 7.171 | 3.357 |
| ultrasonic_risk | 4.060 | 1.384 |
| environmental_mechanical_risk | -0.000 | 2.700 |
| risk_score | 1.350 | 1.220 |
| operating_load_index | 0.000 | 1.808 |

## 6. Resumen de anomalías detectadas

| metodo | anomalías | anomalías_pct | fallos_en_normales_pct | fallos_en_anomalías_pct | fallos_en_anomalías |
| --- | --- | --- | --- | --- | --- |
| Local Outlier Factor | 95 | 10.074 | 40.920 | 48.421 | 46 |
| Distancia robusta | 95 | 10.074 | 41.627 | 42.105 | 40 |
| Consenso LOF + distancia robusta | 37 | 3.924 | 41.170 | 54.054 | 20 |

## 7. Archivos generados

- `data/processed/data_anomalías.csv`
- `outputs/reports/fase4/fase4_scaling_params.csv`
- `outputs/reports/fase4/fase4_resumen_anomalías.csv`
- `outputs/figures/fase4/fase4_anomalías_vs_fail.png`
- `outputs/figures/fase4/fase4_score_anomalía_por_fail.png`
- `outputs/figures/fase4/fase4_sensores_anomalías.png`
- `outputs/figures/fase4/fase4_pca_anomalías.png`


