# Fase 2. Decisiones de preparacion de datos

## 1. Valores nulos

No se han detectado valores nulos en el dataset. Por tanto, no se aplica imputacion.

Justificacion tecnica: imputar valores cuando no existen nulos introduciria una transformacion innecesaria y podria alterar la distribucion original de los sensores.

## 2. Registros duplicados

Se ha detectado 1 duplicado exacto. En el dataset preparado se elimina el duplicado, pasando de 944 a 943 filas.

Justificacion tecnica: un duplicado exacto en todas las columnas no aporta nueva informacion al modelo y puede sesgar ligeramente las distribuciones. Al ser un duplicado completo, se elimina en `data_preparado.csv`.

## 3. Valores atipicos

El metodo IQR detecta valores atipicos principalmente en `footfall`, con 154 registros marcados como atipicos. Tambien aparecen atipicos en `CS` y `Temperature`.

No se eliminan automaticamente los valores atipicos.

Justificacion tecnica: en datos industriales, un valor extremo puede representar una condicion real de operacion, un evento anomalo o una senal previa a un fallo. Eliminarlo sin analizarlo podria borrar informacion importante para deteccion de anomalias o prediccion de fallos.

## 4. Transformacion de variables

Se crea la variable `footfall_log = log(1 + footfall)`.

Justificacion tecnica: `footfall` tiene una distribucion muy asimetrica y valores extremos. La transformacion logaritmica reduce el efecto de esos extremos y facilita su uso en modelos sensibles a escala o distribuciones muy sesgadas. Se mantiene tambien `footfall` original para trazabilidad.

Grafico generado: `outputs/figures/fase2/fase2_transformacion_footfall.png`.

## 5. Tratamiento de `tempMode`

`tempMode` se mantiene como variable numerica discreta en esta fase.

Justificacion tecnica: representa un modo de funcionamiento termico y podria tratarse como categorica en fases de modelado. No se aplica one-hot encoding todavia para no fijar una decision de modelado antes de comparar algoritmos. Si se usan modelos lineales, sera recomendable evaluar codificacion categorica.

## 6. Escalado o normalizacion

Se genera una version escalada en `data/processed/data_scaled.csv`, aplicando estandarizacion tipo z-score a las variables explicativas y manteniendo `fail` sin escalar.

Justificacion tecnica: el escalado sera necesario para modelos sensibles a la escala, como regresion logistica, SVM, KNN o redes neuronales. En cambio, modelos basados en arboles, como Random Forest, no lo requieren de forma estricta. Por ello se conservan dos versiones:

- `data_preparado.csv`: version limpia y transformada, adecuada como base general.
- `data_scaled.csv`: version estandarizada para algoritmos sensibles a escala.

Parametros de escalado guardados en `outputs/reports/fase2/fase2_scaling_params.csv`.

## 7. Resultado final de la preparacion

La preparacion realizada es conservadora: elimina duplicados exactos, conserva posibles eventos extremos, incorpora una transformacion logaritmica para `footfall` y crea una version escalada para futuros modelos.

Esta estrategia mantiene la informacion industrial relevante y evita eliminar registros que podrian representar condiciones reales de fallo o funcionamiento anomalo.
