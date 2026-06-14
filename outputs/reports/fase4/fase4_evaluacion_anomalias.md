# Fase 4. Evaluacion de anomalías y relación con fallos

## 1. Relación entre anomalías y `fail`

La técnica principal utilizada para la interpretación es `Local Outlier Factor`.

Tabla de contingencia entre anomalía y `fail`:

| lof_anomaly | fail_0 | fail_1 | All |
| --- | --- | --- | --- |
| normal | 501 | 347 | 848 |
| anomalía | 49 | 46 | 95 |
| All | 550 | 393 | 943 |

Con `Local Outlier Factor`, la tasa de fallo en registros normales es 40.92%, mientras que la tasa de fallo en registros anomalos es 48.42%.

La diferencia es de 7.50 puntos porcentuales.

Cuando se consideran solo las anomalías detectadas simultaneamente por LOF y distancia robusta, la tasa de fallo asciende a 54.05%. Este grupo es más pequeño, pero concentra una proporcion mayor de fallos.

Grafico generado: `outputs/figures/fase4/fase4_anomalías_vs_fail.png`.

## 2. Score de anomalía según fallo

El score de anomalía permite analizar si los registros con fallo tienden a comportarse de forma más atipica.

Grafico generado: `outputs/figures/fase4/fase4_score_anomalía_por_fail.png`.

## 3. Perfil medio de los registros anomalos

La siguiente tabla compara las medias de sensores y variables derivadas entre registros normales y anomalos según `Local Outlier Factor`.

|  | media_normal | media_anomalía | diferencia_anomalía_menos_normal |
| --- | --- | --- | --- |
| RP | 46.669 | 50.379 | 3.710 |
| Temperature | 16.697 | 13.021 | -3.676 |
| footfall_log | 2.974 | 3.987 | 1.013 |
| air_risk_index | 7.088 | 7.905 | 0.817 |
| VOC | 2.791 | 3.316 | 0.525 |
| AQ | 4.297 | 4.589 | 0.292 |
| environmental_mechanical_risk | 0.026 | -0.230 | -0.255 |
| risk_score | 1.329 | 1.537 | 0.208 |
| USS | 2.929 | 3.032 | 0.102 |
| ultrasonic_risk | 4.071 | 3.968 | -0.102 |
| IP | 4.564 | 4.568 | 0.005 |

Grafico generado: `outputs/figures/fase4/fase4_sensores_anomalías.png`.

## 4. Visualizacion PCA

La proyeccion PCA permite visualizar en dos dimensiones si las anomalías detectadas se separan del comportamiento mayoritario y si coinciden con registros etiquetados como fallo.

Grafico generado: `outputs/figures/fase4/fase4_pca_anomalías.png`.

## 5. Conclusion industrial

Las anomalías detectadas por `Local Outlier Factor` presentan una tasa de fallo superior a la de los registros normales. La relación observada es moderada, no absoluta: no todas las anomalías son fallos y no todos los fallos aparecen como anomalías.

Desde una perspectiva industrial, esto sigue siendo útil porque la detección de anomalías puede funcionar como una capa complementaria al modelo predictivo: permite señalar estados no habituales de la máquina aunque no se utilice directamente la etiqueta `fail` durante el entrenamiento.


