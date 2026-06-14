# Fase 5B. Optimizacion de hiperparametros

## 1. Objetivo

Esta fase prueba distintas configuraciones de hiperparametros para intentar mejorar el rendimiento de los modelos de predicción de fallos. Se mantiene la misma particion train/test de la Fase 5 para que la comparación sea consistente.

## 2. Configuracion experimental

| Elemento | Valor |
|---|---:|
| Registros de entrenamiento | 707 |
| Registros de test | 236 |
| Validacion cruzada | 5 folds |
| Metrica de busqueda | F1-score |

Se utiliza `F1-score` como metrica principal porque equilibra precision y recall de la clase de fallo. En un contexto industrial interesa detectar fallos reales, pero también evitar un exceso de falsas alarmas.

## 3. Mejores hiperparametros por modelo

| modelo | best_cv_f1 | best_params |
| --- | --- | --- |
| Random Forest | 0.888 | {'model__max_depth': 8, 'model__max_features': 'sqrt', 'model__min_samples_leaf': 4, 'model__n_estimators': 200} |
| Regresion Logística | 0.887 | {'model__C': 0.1, 'model__solver': 'lbfgs'} |
| Red Neuronal MLP | 0.885 | {'model__alpha': 0.0001, 'model__hidden_layer_sizes': (64, 32), 'model__learning_rate_init': 0.001} |

Grafico generado: `outputs/figures/fase5/fase5b_mejor_f1_cv.png`.

## 4. Evaluacion en test de modelos optimizados

| modelo | accuracy | precision_fail_1 | recall_fail_1 | f1_fail_1 | roc_auc | tn | fp | fn | tp | best_params |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Red Neuronal MLP | 0.919 | 0.899 | 0.908 | 0.904 | 0.970 | 128 | 10 | 9 | 89 | {'model__alpha': 0.0001, 'model__hidden_layer_sizes': (64, 32), 'model__learning_rate_init': 0.001} |
| Regresion Logística | 0.907 | 0.858 | 0.929 | 0.892 | 0.971 | 123 | 15 | 7 | 91 | {'model__C': 0.1, 'model__solver': 'lbfgs'} |
| Random Forest | 0.907 | 0.865 | 0.918 | 0.891 | 0.977 | 124 | 14 | 8 | 90 | {'model__max_depth': 8, 'model__max_features': 'sqrt', 'model__min_samples_leaf': 4, 'model__n_estimators': 200} |

Grafico generado: `outputs/figures/fase5/fase5b_optimizacion_métricas_test.png`.

## 5. Comparación con la Fase 5 base

El mejor modelo base de la Fase 5 fue `Random Forest`, con F1 = 0.901, recall = 0.929 y ROC-AUC = 0.977.

El mejor modelo optimizado es `Red Neuronal MLP`, con F1 = 0.904, recall = 0.908 y ROC-AUC = 0.970.


## 6. Modelo optimizado seleccionado

Dentro de los modelos optimizados, el mejor resultado en test lo obtiene `Red Neuronal MLP`.

Se selecciona por el mejor equilibrio entre `F1-score`, `recall` de fallos y `ROC-AUC` en el conjunto de test.

Parametros seleccionados:

```text
{'model__alpha': 0.0001, 'model__hidden_layer_sizes': (64, 32), 'model__learning_rate_init': 0.001}
```

## 7. Conclusion

La optimizacion de hiperparametros permite comprobar si configuraciones más ajustadas mejoran el rendimiento respecto a los modelos base.

La optimizacion mejora el F1 en 0.003 puntos, pero cambia el equilibrio de métricas: el modelo optimizado tiene una variacion de recall de -0.020 y una variacion de ROC-AUC de -0.007 respecto al mejor modelo base.

Como la mejora de F1 es pequena y el problema industrial penaliza especialmente los falsos negativos, el `Random Forest` base sigue siendo una opcion final muy defendible. La `Red Neuronal MLP` optimizada queda documentada como alternativa con una precision algo mayor y F1 ligeramente superior, pero con menor recall que el Random Forest base.

En cualquier caso, la seleccion final debe priorizar el coste industrial de los errores: los falsos negativos son especialmente importantes porque representan fallos reales no detectados.

## 8. Archivos generados

- `outputs/reports/fase5/fase5b_resultados_cv.csv`
- `outputs/reports/fase5/fase5b_métricas_modelos_optimizados.csv`
- `outputs/figures/fase5/fase5b_mejor_f1_cv.png`
- `outputs/figures/fase5/fase5b_optimizacion_métricas_test.png`
- `outputs/models/fase5/modelo_optimizado.joblib`


