# Fase 3. Variables generadas

## 1. Objetivo

Esta fase propone nuevas variables y transformaciones para mejorar la capacidad de los modelos de detectar fallos. Las variables se basan en los patrones observados en las fases anteriores: importancia de `VOC`, `AQ`, `USS`, `Temperature`, `IP` y condiciónes operativas combinadas.

## 2. Umbrales utilizados

Para evitar introducir umbrales arbitrarios, algunos indicadores se calculan usando cuartiles del propio dataset.

| umbral | valor |
| --- | --- |
| Q1 Temperature | 14.000 |
| Q2 Temperature | 17.000 |
| Q3 Temperature | 21.000 |

## 3. Nuevas variables

| feature | formula | justificacion |
| --- | --- | --- |
| temp_rango | Temperature agrupada por cuartiles | Permite interpretar la temperatura por zonas operativas. |
| temp_rango_code | codificacion ordinal de temp_rango | Version numerica de los rangos de temperatura. |
| temp_alta | 1 si Temperature >= Q3, si no 0 | Indicador de posible sobrecalentamiento. |
| air_risk_index | AQ + VOC | Resume deterioro ambiental y presencia de compuestos volátiles. |
| ultrasonic_risk | max(USS) - USS | Convierte valores bajos de USS en mayor puntuacion de riesgo. |
| ip_temperature_ratio | IP / (Temperature + 1) | Relacióna presion de entrada con temperatura de operación. |
| thermal_pressure_index | IP * Temperature | Aproxima una condición combinada de presion y carga termica. |
| operating_load_index | z(RP) + z(IP) + z(Temperature) | Indicador sintetico de carga operativa. |
| environmental_mechanical_risk | z(VOC) + z(AQ) + z(ultrasonic_risk) + z(Temperature) | Combina las señales más relacionadas con fallo en la Fase 1. |
| risk_score | VOC alto + AQ alto + USS bajo + Temperature alta | Puntuacion interpretable de riesgo basada en umbrales. |

## 4. Dataset generado

Se ha generado `data/processed/data_features.csv`, que conserva las variables originales y anade las nuevas características.

| Elemento | Valor |
|---|---:|
| Filas | 943 |
| Columnas | 21 |

## 5. Gráficos generados

- `outputs/figures/fase3/fase3_correlación_features_fail.png`
- `outputs/figures/fase3/fase3_features_por_fail.png`
- `outputs/figures/fase3/fase3_temp_rango_fail.png`


