# Fase 5. Predicción de fallos

## 1. Objetivo

Esta fase construye un sistema supervisado capaz de predecir la probabilidad de fallo de una máquina. A diferencia de la detección de anomalías, aquí sí se utiliza la variable objetivo `fail` durante el entrenamiento.

## 2. Dataset utilizado

Se utiliza `data/processed/data_features.csv`, que contiene las variables originales y las características creadas en la Fase 3.

| Elemento | Valor |
|---|---:|
| Registros de entrenamiento | 707 |
| Registros de test | 236 |
| Variables explicativas | 19 |

La particion train/test se realiza de forma estratificada para mantener una proporcion similar de fallos en ambos conjuntos.

## 3. Modelos comparados

Se comparan tres modelos:

- `Regresion Logística`: modelo base interpretable, adecuado para comprobar relaciónes lineales.
- `Random Forest`: modelo no lineal robusto para datos tabulares, capaz de capturar interacciónes entre sensores.
- `Red Neuronal MLP`: modelo flexible que permite capturar patrones no lineales.

## 4. Métricas utilizadas

Se utilizan `accuracy`, `precision`, `recall`, `F1-score` y `ROC-AUC`.

En este problema se presta especial atención al `recall` de la clase `fail = 1`, porque no detectar un fallo puede implicar paradas no planificadas, costes de reparacion y perdida de produccion.

## 5. Resultados

| modelo | accuracy | precision_fail_1 | recall_fail_1 | f1_fail_1 | roc_auc | tn | fp | fn | tp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Random Forest | 0.915 | 0.875 | 0.929 | 0.901 | 0.977 | 125 | 13 | 7 | 91 |
| Regresion Logística | 0.911 | 0.867 | 0.929 | 0.897 | 0.970 | 124 | 14 | 7 | 91 |
| Red Neuronal MLP | 0.903 | 0.895 | 0.867 | 0.881 | 0.958 | 128 | 10 | 13 | 85 |

Gráficos generados:

- `outputs/figures/fase5/fase5_comparación_métricas.png`
- `outputs/figures/fase5/fase5_curvas_roc.png`
- `outputs/figures/fase5/fase5_matriz_confusion_regresion_logística.png`
- `outputs/figures/fase5/fase5_matriz_confusion_random_forest.png`
- `outputs/figures/fase5/fase5_matriz_confusion_red_neuronal_mlp.png`

## 6. Modelo final seleccionado

El modelo seleccionado es `Random Forest`.

Se selecciona porque obtiene el mejor equilibrio entre `F1-score`, `recall` de la clase de fallo y `ROC-AUC`. En concreto, obtiene:

- `recall_fail_1`: 0.929
- `f1_fail_1`: 0.901
- `roc_auc`: 0.977

## 7. Interpretación industrial

El modelo final permite estimar la probabilidad de fallo de la máquina a partir de lecturas de sensores y variables derivadas. Esta probabilidad puede utilizarse como indicador de riesgo para priorizar inspecciones, planificar mantenimiento preventivo y reducir paradas no planificadas.

La predicción no debe interpretarse como una certeza absoluta, sino como una ayuda a la decisión. En un entorno industrial, los casos con alta probabilidad de fallo deberían revisarse antes de que se produzca una avería real.

## 8. Archivos generados

- `outputs/reports/fase5/fase5_métricas_modelos.csv`
- `outputs/reports/fase5/fase5_importancia_variables_rf.csv`
- `outputs/models/fase5/modelo_final.joblib`


