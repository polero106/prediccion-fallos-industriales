# Fase 3. Evaluacion de variables generadas

## 1. Correlación con `fail`

|  | corr_con_fail |
| --- | --- |
| air_risk_index | 0.789 |
| environmental_mechanical_risk | 0.755 |
| risk_score | 0.693 |
| ultrasonic_risk | 0.467 |
| operating_load_index | 0.183 |
| temp_rango_code | 0.178 |
| thermal_pressure_index | 0.164 |
| temp_alta | 0.131 |
| ip_temperature_ratio | -0.119 |

La variable generada con mayor asociacion lineal con `fail` es `air_risk_index`, con una correlación de 0.789.

Grafico generado: `outputs/figures/fase3/fase3_correlación_features_fail.png`.

## 2. Comparación de medias por clase

|  | 0 | 1 | diferencia_media_1_menos_0 |
| --- | --- | --- | --- |
| thermal_pressure_index | 71.993 | 86.580 | 14.587 |
| air_risk_index | 4.931 | 10.305 | 5.374 |
| environmental_mechanical_risk | -1.723 | 2.411 | 4.133 |
| risk_score | 0.635 | 2.351 | 1.717 |
| ultrasonic_risk | 3.515 | 4.824 | 1.310 |
| operating_load_index | -0.280 | 0.392 | 0.672 |
| temp_rango_code | 1.222 | 1.613 | 0.391 |
| temp_alta | 0.236 | 0.356 | 0.120 |
| ip_temperature_ratio | 0.366 | 0.288 | -0.078 |

Grafico generado: `outputs/figures/fase3/fase3_features_por_fail.png`.

## 3. Rangos de temperatura y fallo

La siguiente tabla muestra el porcentaje de registros sin fallo y con fallo dentro de cada rango de temperatura.

| temp_rango | pct_fail_0 | pct_fail_1 |
| --- | --- | --- |
| baja | 71.533 | 28.467 |
| media | 58.000 | 42.000 |
| alta | 52.492 | 47.508 |
| critica | 47.619 | 52.381 |

Grafico generado: `outputs/figures/fase3/fase3_temp_rango_fail.png`.

## 4. Conclusion

Las variables más prometedoras son las que combinan las señales detectadas en la Fase 1: `environmental_mechanical_risk`, `air_risk_index`, `ultrasonic_risk` y `risk_score`.

Estas variables son útiles porque no solo resumen información estadistica, sino que también tienen una interpretación industrial clara: deterioro ambiental, cambios en el sensor ultrasonico, aumento de temperatura y acumulacion de condiciónes de riesgo.

No obstante, estas variables deben validarse posteriormente mediante modelos de Machine Learning. La correlación y las diferencias por clase indican potencial, pero la evaluacion definitiva se realizara comparando el rendimiento de los modelos en fases posteriores.


