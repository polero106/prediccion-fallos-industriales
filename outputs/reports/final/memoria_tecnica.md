# Memoria técnica del proyecto

## 1. Título

Sistema Inteligente de Monitorización y Predicción de Fallos en Equipos Industriales mediante Machine Learning.

## 2. Objetivo del proyecto

El objetivo del proyecto es desarrollar una solución basada en Python y Machine Learning capaz de analizar lecturas de sensores industriales, detectar comportamientos anómalos, predecir la probabilidad de fallo de una máquina y visualizar los resultados mediante un dashboard interactivo.

La solución busca apoyar decisiones de mantenimiento predictivo, reduciendo paradas no planificadas y facilitando la priorización de revisiones.

## 3. Pregunta de investigación

La pregunta de investigación que guía el proyecto es:

> ¿Es posible anticipar fallos en equipos industriales mediante el análisis combinado de sensores y técnicas de Machine Learning, permitiendo detectar comportamientos anómalos antes de que se produzca una avería?

## 4. Dataset utilizado

El dataset contiene 944 registros iniciales y 10 variables:

- `footfall`: número de personas u objetos cerca de la máquina.
- `tempMode`: modo de funcionamiento térmico.
- `AQ`: índice de calidad del aire.
- `USS`: sensor ultrasónico.
- `CS`: sensor de corriente eléctrica.
- `VOC`: compuestos orgánicos volátiles.
- `RP`: posición rotacional o RPM.
- `IP`: presión de entrada.
- `Temperature`: temperatura de operación.
- `fail`: variable objetivo, donde `1` indica fallo y `0` funcionamiento correcto.

Tras eliminar un duplicado exacto, el dataset preparado queda con 943 registros.

## 5. Estructura del proyecto

```text
Proyecto/
├─ app/
│  └─ dashboard.py
├─ data/
│  ├─ raw/
│  └─ processed/
├─ notebooks/
├─ outputs/
│  ├─ figures/
│  ├─ models/
│  └─ reports/
├─ src/
├─ README.md
├─ requirements.txt
└─ .gitignore
```

## 6. Fase 1. Comprensión del problema y análisis exploratorio

Se realizó un análisis exploratorio para comprender las variables, su distribución, sus relaciones y el comportamiento de la variable objetivo `fail`.

Principales resultados:

- El dataset presenta una tasa de fallo aproximada del 41.6%.
- `VOC`, `AQ`, `USS` y `Temperature` muestran una relación clara con la aparición de fallos.
- `VOC` y `AQ` aumentan en registros con fallo.
- `USS` tiende a disminuir en registros con fallo.
- `footfall` presenta una distribución muy asimétrica y valores extremos.

Archivos principales:

- `src/01_exploracion.py`
- `outputs/reports/fase1/fase1_analisis_exploratorio.md`
- `outputs/reports/fase1/fase1_interpretacion_conclusiones.md`

## 7. Fase 2. Calidad y preparación de datos

Se evaluó la calidad del dataset y se documentaron las decisiones de preparación.

Resultados:

- No se detectaron valores nulos.
- Se detecto 1 duplicado exacto, que fue eliminado.
- Se identificaron valores atípicos, especialmente en `footfall`.
- No se eliminaron automáticamente los valores atípicos, ya que en un contexto industrial pueden representar eventos reales o condiciones anómalas.
- Se creó `footfall_log = log(1 + footfall)`.
- Se generó una versión escalada para modelos sensibles a la escala.

Archivos principales:

- `src/02_calidad_preparacion.py`
- `data/processed/data_preparado.csv`
- `data/processed/data_scaled.csv`
- `outputs/reports/fase2/fase2_calidad_datos.md`
- `outputs/reports/fase2/fase2_decisiones_preparacion.md`

## 8. Fase 3. Ingeniería de características

Se crearon nuevas variables para mejorar la capacidad predictiva de los modelos.

Variables generadas:

- `temp_rango`
- `temp_rango_code`
- `temp_alta`
- `air_risk_index`
- `ultrasonic_risk`
- `ip_temperature_ratio`
- `thermal_pressure_index`
- `operating_load_index`
- `environmental_mechanical_risk`
- `risk_score`

Las variables más prometedoras fueron:

- `air_risk_index`
- `environmental_mechanical_risk`
- `risk_score`
- `ultrasonic_risk`

Archivos principales:

- `src/03_ingenieria_caracteristicas.py`
- `data/processed/data_features.csv`
- `outputs/reports/fase3/fase3_features_generadas.md`
- `outputs/reports/fase3/fase3_evaluacion_features.md`

## 9. Fase 4. Detección de anomalías

Se incorporó detección de anomalías mediante `Local Outlier Factor` y una técnica secundaria basada en distancia robusta.

La variable `fail` no se utilizó para entrenar los detectores; solo se usó posteriormente para comprobar si las anomalías estaban relacionadas con fallos.

Resultados principales:

- LOF detectó aproximadamente un 10% de registros anómalos.
- La tasa de fallo en registros normales fue del 40.92%.
- La tasa de fallo en registros anómalos fue del 48.42%.
- Las anomalías detectadas por ambos métodos alcanzaron una tasa de fallo del 54.05%.

La relación entre anomalía y fallo es moderada, por lo que la detección de anomalías se plantea como una capa complementaria de alerta temprana.

Archivos principales:

- `src/04_deteccion_anomalias.py`
- `data/processed/data_anomalias.csv`
- `outputs/reports/fase4/fase4_deteccion_anomalias.md`
- `outputs/reports/fase4/fase4_evaluacion_anomalias.md`

## 10. Fase 5. Predicción de fallos

Se construyó un sistema supervisado para predecir la probabilidad de fallo de una máquina.

Modelos comparados:

- Regresión Logística.
- Random Forest.
- Red Neuronal MLP.

La partición utilizada fue estratificada:

- 75% entrenamiento.
- 25% test.
- 707 registros de entrenamiento.
- 236 registros de test.

Resultados principales del modelo final Random Forest:

| Métrica | Valor |
|---|---:|
| Accuracy | 0.915 |
| Precision fail=1 | 0.875 |
| Recall fail=1 | 0.929 |
| F1-score fail=1 | 0.901 |
| ROC-AUC | 0.977 |

El modelo final elegido fue `Random Forest`, ya que ofrece un buen equilibrio general y, especialmente, un recall alto para la clase de fallo. En mantenimiento predictivo se prioriza detectar el mayor número posible de fallos reales, aunque puedan existir algunas falsas alarmas.

También se realizó una optimización de hiperparámetros. La MLP optimizada obtuvo un F1 ligeramente superior, pero redujo el recall y el ROC-AUC frente al Random Forest base. Por ello, Random Forest se mantiene como opción final más defendible desde el punto de vista industrial.

Archivos principales:

- `src/05_prediccion_fallos.py`
- `src/05b_optimizacion_hiperparametros.py`
- `outputs/models/fase5/modelo_final.joblib`
- `outputs/reports/fase5/fase5_prediccion_fallos.md`
- `outputs/reports/fase5/fase5b_optimizacion_hiperparametros.md`

## 11. Fase 6. Interpretación de resultados

Se interpretó el modelo final mediante:

- Feature Importance.
- Permutation Importance.
- Análisis de factores de riesgo.

Variables más influyentes:

- `VOC`
- `air_risk_index`
- `environmental_mechanical_risk`
- `risk_score`
- `AQ`
- `USS`
- `ultrasonic_risk`

Factores que incrementan el riesgo de fallo:

- Valores altos de `VOC`.
- Valores altos de `AQ`.
- Mayor `air_risk_index`.
- Mayor `environmental_mechanical_risk`.
- Mayor `risk_score`.
- Valores bajos de `USS`, interpretados mediante `ultrasonic_risk`.

SHAP se documenta como mejora futura, ya que la interpretabilidad queda cubierta en esta versión mediante Feature Importance y Permutation Importance.

Archivos principales:

- `src/06_interpretacion_resultados.py`
- `outputs/reports/fase6/fase6_interpretacion_resultados.md`
- `outputs/reports/fase6/fase6_feature_importance.csv`
- `outputs/reports/fase6/fase6_permutation_importance.csv`

## 12. Fase 7. Dashboard

Se desarrolló un dashboard funcional en Streamlit.

El dashboard permite consultar:

- Número de fallos.
- Distribución de anomalías.
- Predicciones de riesgo.
- Variables más relevantes.
- Gráficas de sensores.
- Métricas de modelos.
- Estado general de las máquinas.
- Índice de salud y alertas automáticas.

Archivo principal:

- `app/dashboard.py`

Ejecución:

```powershell
streamlit run app/dashboard.py
```

## 13. Mejoras opcionales

Se incorporaron dos mejoras opcionales:

1. Índice de Salud de la Máquina.
2. Sistema de Alertas Automáticas.

Variables creadas:

- `machine_risk_index`
- `machine_health_index`
- `machine_health_status`
- `maintenance_alert`
- `alert_priority`

Estados de salud:

- Saludable.
- Bajo riesgo.
- Riesgo moderado.
- Riesgo alto.
- Estado crítico.

Alertas:

- Sin alerta.
- Revisar.
- Prioritario.
- Crítico.

Archivos principales:

- `src/mejoras_opcionales_indice_salud.py`
- `data/processed/data_health_index.csv`
- `outputs/reports/mejoras_opcionales/indice_salud_maquina.md`
- `outputs/reports/mejoras_opcionales/alertas_mantenimiento.md`

## 14. Requisitos técnicos

| Requisito | Estado |
|---|---|
| Python como lenguaje principal | Cumplido |
| Análisis exploratorio de datos | Cumplido |
| Detección de anomalías | Cumplido |
| Comparación de modelos predictivos | Cumplido |
| Dashboard funcional | Cumplido |
| Repositorio Git documentado | Preparado; pendiente de push final |

## 15. Respuesta a la pregunta de investigación

Los resultados obtenidos permiten responder afirmativamente a la pregunta de investigación. El análisis combinado de sensores y técnicas de Machine Learning permite anticipar fallos con un rendimiento sólido.

El modelo Random Forest detecta aproximadamente el 92.9% de los fallos reales en el conjunto de test y alcanza un ROC-AUC de 0.977, lo que indica una alta capacidad para diferenciar situaciones de fallo y funcionamiento normal.

Además, la detección de anomalías muestra que los comportamientos atípicos de los sensores presentan una mayor tasa de fallo que los registros normales. Aunque esta relación es moderada, resulta útil como capa complementaria de alerta temprana.

## 16. Conclusiones técnicas

El proyecto demuestra que los datos de sensores permiten construir una solución de mantenimiento predictivo. El modelo Random Forest alcanza buen rendimiento y detecta aproximadamente el 92.9% de los fallos reales en el conjunto de test.

Las variables ambientales y sintéticas son especialmente relevantes, lo que indica que los fallos están asociados a deterioro ambiental, cambios en el sensor ultrasónico y combinaciones de riesgo operativo.

El dashboard permite convertir los resultados técnicos en información consultable para perfiles de mantenimiento y negocio.


