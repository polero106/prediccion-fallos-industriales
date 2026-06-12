# Fase 4. Evaluacion de anomalias y relacion con fallos

## 1. Relacion entre anomalias y `fail`

La tecnica principal utilizada para la interpretacion es `Local Outlier Factor`.

Tabla de contingencia entre anomalia y `fail`:

| lof_anomaly | fail_0 | fail_1 | All |
| --- | --- | --- | --- |
| normal | 501 | 347 | 848 |
| anomalia | 49 | 46 | 95 |
| All | 550 | 393 | 943 |

Con `Local Outlier Factor`, la tasa de fallo en registros normales es 40.92%, mientras que la tasa de fallo en registros anomalos es 48.42%.

La diferencia es de 7.50 puntos porcentuales.

Cuando se consideran solo las anomalias detectadas simultaneamente por LOF y distancia robusta, la tasa de fallo asciende a 54.05%. Este grupo es mas pequeno, pero concentra una proporcion mayor de fallos.

Grafico generado: `outputs/figures/fase4/fase4_anomalias_vs_fail.png`.

## 2. Score de anomalia segun fallo

El score de anomalia permite analizar si los registros con fallo tienden a comportarse de forma mas atipica.

Grafico generado: `outputs/figures/fase4/fase4_score_anomalia_por_fail.png`.

## 3. Perfil medio de los registros anomalos

La siguiente tabla compara las medias de sensores y variables derivadas entre registros normales y anomalos segun `Local Outlier Factor`.

|  | media_normal | media_anomalia | diferencia_anomalia_menos_normal |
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

Grafico generado: `outputs/figures/fase4/fase4_sensores_anomalias.png`.

## 4. Visualizacion PCA

La proyeccion PCA permite visualizar en dos dimensiones si las anomalias detectadas se separan del comportamiento mayoritario y si coinciden con registros etiquetados como fallo.

Grafico generado: `outputs/figures/fase4/fase4_pca_anomalias.png`.

## 5. Conclusion industrial

Las anomalias detectadas por `Local Outlier Factor` presentan una tasa de fallo superior a la de los registros normales. La relacion observada es moderada, no absoluta: no todas las anomalias son fallos y no todos los fallos aparecen como anomalias.

Desde una perspectiva industrial, esto sigue siendo util porque la deteccion de anomalias puede funcionar como una capa complementaria al modelo predictivo: permite senalar estados no habituales de la maquina aunque no se utilice directamente la etiqueta `fail` durante el entrenamiento.
