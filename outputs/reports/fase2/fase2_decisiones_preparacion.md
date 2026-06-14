# Fase 2. Decisiones de preparación de datos

## 1. Valores nulos

No se han detectado valores nulos en el dataset. Por tanto, no se aplica imputacion.

Justificacion técnica: imputar valores cuando no existen nulos introduciria una transformacion innecesaria y podría alterar la distribución original de los sensores.

## 2. Registros duplicados

Se ha detectado 1 duplicado exacto. En el dataset preparado se elimina el duplicado, pasando de 944 a 943 filas.

Justificacion técnica: un duplicado exacto en todas las columnas no aporta nueva información al modelo y puede sesgar ligeramente las distribuciónes. Al ser un duplicado completo, se elimina en `data_preparado.csv`.

## 3. Valores atípicos

El metodo IQR detecta valores atípicos principalmente en `footfall`, con 154 registros marcados como atípicos. También aparecen atípicos en `CS` y `Temperature`.

No se eliminan automaticamente los valores atípicos.

Justificacion técnica: en datos industriales, un valor extremo puede representar una condición real de operación, un evento anomalo o una señal previa a un fallo. Eliminarlo sin analizarlo podría borrar información importante para detección de anomalías o predicción de fallos.

## 4. Transformacion de variables

Se crea la variable `footfall_log = log(1 + footfall)`.

Justificacion técnica: `footfall` tiene una distribución muy asimétrica y valores extremos. La transformacion logarítmica reduce el efecto de esos extremos y facilita su uso en modelos sensibles a escala o distribuciónes muy sesgadas. Se mantiene también `footfall` original para trazabilidad.

Grafico generado: `outputs/figures/fase2/fase2_transformacion_footfall.png`.

## 5. Tratamiento de `tempMode`

`tempMode` se mantiene como variable numerica discreta en esta fase.

Justificacion técnica: representa un modo de funcionamiento térmico y podría tratarse como categórica en fases de modelado. No se aplica one-hot encoding todavia para no fijar una decisión de modelado antes de comparar algoritmos. Si se usan modelos lineales, sera recomendable evaluar codificacion categórica.

## 6. Escalado o normalizacion

Se genera una version escalada en `data/processed/data_scaled.csv`, aplicando estandarizacion tipo z-score a las variables explicativas y manteniendo `fail` sin escalar.

Justificacion técnica: el escalado sera necesario para modelos sensibles a la escala, como regresion logística, SVM, KNN o redes neuronales. En cambio, modelos basados en árboles, como Random Forest, no lo requieren de forma estricta. Por ello se conservan dos versiones:

- `data_preparado.csv`: version limpia y transformada, adecuada como base general.
- `data_scaled.csv`: version estandarizada para algoritmos sensibles a escala.

Parametros de escalado guardados en `outputs/reports/fase2/fase2_scaling_params.csv`.

## 7. Resultado final de la preparación

La preparación realizada es conservadora: elimina duplicados exactos, conserva posibles eventos extremos, incorpora una transformacion logarítmica para `footfall` y crea una version escalada para futuros modelos.

Esta estrategia mantiene la información industrial relevante y evita eliminar registros que podrían representar condiciónes reales de fallo o funcionamiento anomalo.


