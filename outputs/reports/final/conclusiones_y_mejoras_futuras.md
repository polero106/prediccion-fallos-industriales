# Conclusiones y mejoras futuras

## 1. Conclusiones generales

El proyecto ha desarrollado una solución completa de monitorización y predicción de fallos industriales mediante Python y Machine Learning. La solución incluye análisis exploratorio, preparación de datos, ingeniería de características, detección de anomalías, comparación de modelos predictivos, interpretabilidad, dashboard funcional e indicadores operativos de salud de máquina.

Los resultados muestran que los fallos no aparecen de forma aleatoria, sino asociados a patrones medibles en sensores como `VOC`, `AQ`, `USS` y `Temperature`.

La pregunta de investigación planteada fue:

> ¿Es posible anticipar fallos en equipos industriales mediante el análisis combinado de sensores y técnicas de Machine Learning, permitiendo detectar comportamientos anómalos antes de que se produzca una avería?

La respuesta es afirmativa. Los modelos desarrollados permiten estimar la probabilidad de fallo con buen rendimiento, y la detección de anomalías aporta una capa adicional para identificar comportamientos no habituales de la máquina.

## 2. Calidad de los datos

El dataset presenta una calidad general buena:

- No contiene valores nulos.
- Solo se detectó un duplicado exacto.
- Los tipos de datos son coherentes.
- La preparación necesaria fue limitada.

La principal precaución se encuentra en los valores atípicos, especialmente en `footfall`. Estos valores no se eliminaron automáticamente porque podrían representar situaciones reales de operación industrial.

## 3. Variables más relevantes

Las variables más importantes para la predicción fueron:

- `VOC`
- `air_risk_index`
- `environmental_mechanical_risk`
- `risk_score`
- `AQ`
- `USS`
- `ultrasonic_risk`

Desde una perspectiva industrial, esto indica que el riesgo de fallo está relacionado con:

- aumento de compuestos orgánicos volátiles;
- empeoramiento de la calidad del aire;
- cambios en el comportamiento del sensor ultrasónico;
- acumulación de indicadores de riesgo;
- condiciones térmicas y operativas anormales.

## 4. Detección de anomalías

La detección de anomalías mediante Local Outlier Factor permitió identificar registros con comportamiento atípico.

Los registros anómalos presentaron una tasa de fallo superior a la de los registros normales:

- Registros normales: 40.92% de fallos.
- Registros anómalos LOF: 48.42% de fallos.
- Anomalías detectadas por consenso: 54.05% de fallos.

La relación es moderada, por lo que la detección de anomalías debe interpretarse como una capa complementaria de alerta temprana, no como sustituto del modelo supervisado.

## 5. Modelo predictivo final

Se compararon tres modelos:

- Regresión Logística.
- Random Forest.
- Red Neuronal MLP.

El modelo final elegido fue `Random Forest`.

Métricas principales:

| Métrica | Valor |
|---|---:|
| Accuracy | 0.915 |
| Precision fail=1 | 0.875 |
| Recall fail=1 | 0.929 |
| F1-score fail=1 | 0.901 |
| ROC-AUC | 0.977 |

La elección se justifica porque el modelo detecta una proporción muy alta de fallos reales. En mantenimiento predictivo es especialmente importante reducir los falsos negativos, ya que un fallo no detectado puede implicar parada no planificada, coste de reparación y pérdida de producción.

## 6. Optimización de hiperparámetros

Se realizó una optimización adicional de hiperparámetros.

La Red Neuronal MLP optimizada obtuvo un F1 ligeramente superior al Random Forest base, pero redujo el recall y el ROC-AUC.

Por este motivo, el Random Forest base sigue siendo la opción final más defendible para este problema, ya que detecta más fallos reales y mantiene mejor capacidad de separación entre fallo y funcionamiento normal.

## 7. Dashboard funcional

Se desarrolló un dashboard interactivo en Streamlit que permite consultar:

- número de fallos;
- distribución de anomalías;
- predicciones de riesgo;
- variables más relevantes;
- gráficas de sensores;
- métricas de modelos;
- índice de salud de máquina;
- alertas automáticas de mantenimiento.

El dashboard facilita que los resultados técnicos puedan ser entendidos por perfiles no técnicos y utilizados en tareas de mantenimiento.

## 8. Índice de Salud de la Máquina

Como mejora opcional se diseñó un indicador propio:

```text
machine_health_index
```

Este indicador clasifica el estado operativo en:

- Saludable.
- Bajo riesgo.
- Riesgo moderado.
- Riesgo alto.
- Estado crítico.

También se creó un sistema de alertas:

- Sin alerta.
- Revisar.
- Prioritario.
- Crítico.

Esta mejora convierte la predicción del modelo en una herramienta más operativa para priorizar revisiones.

## 9. Limitaciones

El proyecto presenta algunas limitaciones:

1. El dataset tiene un tamaño limitado.
2. Los resultados deberían validarse con datos futuros reales.
3. Algunas variables están correlacionadas entre sí, lo que puede afectar a la interpretación de importancias.
4. El modelo predice probabilidad de fallo, pero no demuestra causalidad directa.
5. El umbral de decisión podría ajustarse según el coste real de falsas alarmas y fallos no detectados.
6. La solución debería recalibrarse si cambian las condiciones de operación, sensores o tipo de máquina.

## 10. Mejoras futuras

### SHAP

Incorporar SHAP permitiría explicar predicciones individuales, mostrando qué sensores empujan una predicción hacia fallo o hacia funcionamiento normal.

### FastAPI

Crear una API REST permitiría enviar lecturas de sensores y recibir una respuesta automática:

```json
{
  "probabilidad_fallo": 0.87,
  "estado_salud": "Riesgo alto",
  "alerta": "Prioritario"
}
```

### Docker

Docker permitiría empaquetar el dashboard, la API y las dependencias para facilitar el despliegue en otros equipos o servidores.

### MLflow

MLflow permitiría registrar experimentos, modelos, métricas e hiperparámetros de forma más profesional.

### Monitorización continua

En un entorno productivo sería recomendable monitorizar:

- rendimiento del modelo;
- deriva de datos;
- tasa de falsos positivos;
- tasa de falsos negativos;
- cambios en la distribución de sensores.

### Alertas en tiempo real

El sistema podría integrarse con correo, mensajería interna o herramientas industriales para enviar alertas automáticas cuando una máquina alcance riesgo alto o estado crítico.

### Big Data

Herramientas como PySpark, Apache Spark o Databricks solo serían necesarias si el volumen de datos creciera considerablemente o si se trabajara con datos de sensores en tiempo real a gran escala.

## 11. Conclusión final

La solución desarrollada cumple los objetivos del proyecto y demuestra que es posible construir un sistema de mantenimiento predictivo interpretable y útil para negocio.

El modelo Random Forest ofrece un rendimiento sólido, las variables más relevantes tienen sentido industrial y el dashboard permite consultar los resultados de forma visual. Las mejoras opcionales de índice de salud y alertas automáticas acercan el proyecto a un escenario real de uso en mantenimiento industrial.


