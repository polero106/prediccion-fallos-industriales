# Fase 6. Interpretación de resultados

## 1. Objetivo

Esta fase interpreta los resultados del modelo final seleccionado en la Fase 5. El objetivo es entender que variables influyen más en la predicción, que sensores son más relevantes, que factores incrementan el riesgo de fallo y que limitaciones presentan los modelos desarrollados.

## 2. Modelo interpretado

Se interpreta el modelo guardado en `outputs/models/fase5/modelo_final.joblib`.

| Elemento | Valor |
|---|---|
| Modelo | RandomForestClassifier |
| Metrica de referencia en test | ROC-AUC = 0.977 |

## 3. Feature Importance

La importancia de variables del Random Forest mide cuanto contribuye cada variable a las divisiónes de los árboles del modelo.

| variable | importancia |
| --- | --- |
| VOC | 0.228 |
| air_risk_index | 0.226 |
| environmental_mechanical_risk | 0.182 |
| risk_score | 0.063 |
| AQ | 0.058 |
| USS | 0.037 |
| ultrasonic_risk | 0.037 |
| CS | 0.027 |
| operating_load_index | 0.021 |
| ip_temperature_ratio | 0.017 |

Grafico generado: `outputs/figures/fase6/fase6_feature_importance.png`.

Interpretación:

- Las variables relacionadas con `VOC`, `AQ` y los índices derivados de riesgo ambiental aparecen entre las más influyentes.
- Esto confirma lo observado en fases anteriores: el fallo esta muy asociado a señales de deterioro ambiental y comportamiento anomalo de sensores.
- Las variables sinteticas creadas en la Fase 3 aportan valor porque resumen combinaciones de sensores relevantes.

## 4. Permutation Importance

La permutation importance mide cuanto empeora el rendimiento del modelo cuando se desordena una variable. Si al mezclar una variable baja mucho el rendimiento, esa variable es importante para la predicción.

| variable | importancia_media | importancia_std |
| --- | --- | --- |
| VOC | 0.029 | 0.008 |
| air_risk_index | 0.020 | 0.005 |
| environmental_mechanical_risk | 0.020 | 0.006 |
| risk_score | 0.005 | 0.002 |
| CS | 0.005 | 0.001 |
| AQ | 0.004 | 0.002 |
| ultrasonic_risk | 0.003 | 0.003 |
| USS | 0.002 | 0.002 |
| footfall | 0.001 | 0.001 |
| footfall_log | 0.001 | 0.001 |

Grafico generado: `outputs/figures/fase6/fase6_permutation_importance.png`.

Interpretación:

- Esta técnica complementa la feature importance porque evalua la importancia sobre el rendimiento real del modelo.
- Las variables con mayor importancia por permutacion son las que más información aportan para separar fallos y funcionamiento normal.
- Si una variable aparece arriba tanto en feature importance como en permutation importance, su relevancia es más robusta.

## 5. Sensores más relevantes

Los sensores y variables más relevantes son:

- `VOC`: relaciónado con compuestos orgánicos volátiles; aparece como una de las señales más fuertes.
- `AQ`: índice de calidad del aire; complementa a `VOC`.
- `USS`: sensor ultrasonico; su comportamiento inverso respecto al fallo aporta información mecánica o física.
- `Temperature`: aporta contexto térmico, especialmente en combinacion con otros sensores.
- `air_risk_index`, `environmental_mechanical_risk` y `risk_score`: variables sinteticas que condensan señales industriales relevantes.

## 6. Factores que incrementan el riesgo de fallo

La siguiente tabla compara la tasa de fallo cuando cada variable esta en valores bajos y altos.

| variable | q25 | q75 | fallo_pct_valores_bajos | fallo_pct_valores_altos | diferencia_altos_menos_bajos |
| --- | --- | --- | --- | --- | --- |
| environmental_mechanical_risk | -2.105 | 2.438 | 2.941 | 96.203 | 93.261 |
| air_risk_index | 4.000 | 10.000 | 1.515 | 92.880 | 91.365 |
| VOC | 1.000 | 5.000 | 3.694 | 89.538 | 85.845 |
| AQ | 3.000 | 6.000 | 5.660 | 82.540 | 76.879 |
| risk_score | 0.000 | 2.000 | 6.620 | 83.333 | 76.713 |
| Temperature | 14.000 | 21.000 | 28.467 | 51.852 | 23.385 |
| USS | 2.000 | 4.000 | 66.901 | 13.830 | -53.072 |

Grafico generado: `outputs/figures/fase6/fase6_factores_riesgo.png`.

Lectura industrial:

- Valores altos de `VOC`, `AQ`, `air_risk_index`, `environmental_mechanical_risk` y `risk_score` incrementan el riesgo de fallo.
- En `USS`, el patron debe interpretarse con cuidado: en fases previas se observo que valores más bajos de `USS` se relaciónaban con fallos. Por eso también se creo `ultrasonic_risk`, que transforma valores bajos de `USS` en mayor riesgo.
- La temperatura contribuye, pero su efecto parece más claro cuando se combina con otras variables.

## 7. Uso de SHAP

SHAP es una técnica muy potente para explicar predicciónes individuales. En este proyecto no se ha aplicado porque no forma parte de las dependencias instaladas actualmente y la fase ya queda cubierta con `Feature Importance` y `Permutation Importance`.

Como mejora futura, SHAP permitiria explicar casos concretos, por ejemplo:

- por que una máquina concreta recibe alta probabilidad de fallo;
- que sensores empujan la predicción hacia fallo;
- que variables reducen el riesgo estimado.

## 8. Limitaciones de los modelos

Los modelos desarrollados presentan varias limitaciones:

1. El dataset tiene un tamaño limitado, por lo que los resultados deberían validarse con más datos historicos.
2. La particion train/test es reproducible, pero una evaluacion en produccion requeriria datos futuros reales.
3. Algunas variables pueden estar correlacionadas entre si, por ejemplo `VOC`, `AQ` e índices derivados. Esto puede repartir o concentrar la importancia entre variables relacionadas.
4. El modelo predice probabilidad de fallo, no causa directa del fallo. La interpretación debe apoyarse en conocimiento técnico de la máquina.
5. Las variables sinteticas mejoran la capacidad predictiva, pero deben mantenerse explicables para que sean útiles en mantenimiento.
6. El modelo puede necesitar recalibracion si cambian las condiciónes de operación, sensores, entorno industrial o tipo de máquina.

## 9. Conclusion

La interpretación confirma que los sensores ambientales y las variables sinteticas de riesgo son los elementos más relevantes para predecir fallos. Los factores que más incrementan el riesgo son niveles altos de `VOC`, peor calidad del aire, acumulacion de indicadores de riesgo y cambios asociados al sensor ultrasonico.

Desde una perspectiva industrial, el modelo puede utilizarse como apoyo a la toma de decisiones de mantenimiento, priorizando revisiones cuando se observen combinaciones de sensores asociadas a mayor probabilidad de fallo.

## 10. Archivos generados

- `outputs/reports/fase6/fase6_feature_importance.csv`
- `outputs/reports/fase6/fase6_permutation_importance.csv`
- `outputs/reports/fase6/fase6_factores_riesgo.csv`
- `outputs/figures/fase6/fase6_feature_importance.png`
- `outputs/figures/fase6/fase6_permutation_importance.png`
- `outputs/figures/fase6/fase6_factores_riesgo.png`


