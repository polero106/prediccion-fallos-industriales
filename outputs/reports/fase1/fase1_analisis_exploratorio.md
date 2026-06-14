# Fase 1. Análisis exploratorio descriptivo

## 1. Información general del dataset

El dataset contiene 944 registros y 10 variables.

La variable objetivo es `fail`, donde `1` indica fallo y `0` funcionamiento correcto.

## 2. Variables disponibles

| Variable | Descripcion |
|---|---|
| `footfall` | Número de personas u objetos que pasan cerca de la máquina |
| `tempMode` | Modo de funcionamiento térmico |
| `AQ` | Índice de calidad del aire |
| `USS` | Sensor ultrasonico |
| `CS` | Sensor de corriente eléctrica |
| `VOC` | Nivel de compuestos orgánicos volátiles |
| `RP` | Posicion rotacional o RPM |
| `IP` | Presion de entrada |
| `Temperature` | Temperatura de operación |
| `fail` | Indicador de fallo: 1 fallo, 0 funcionamiento correcto |

## 3. Distribución de las variables

Resumen estadístico de las variables numericas:

|  | count | mean | std | min | 25% | 50% | 75% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| footfall | 944.000 | 306.381 | 1082.607 | 0.000 | 1.000 | 22.000 | 110.000 | 7300.000 |
| tempMode | 944.000 | 3.728 | 2.677 | 0.000 | 1.000 | 3.000 | 7.000 | 7.000 |
| AQ | 944.000 | 4.325 | 1.438 | 1.000 | 3.000 | 4.000 | 6.000 | 7.000 |
| USS | 944.000 | 2.940 | 1.384 | 1.000 | 2.000 | 3.000 | 4.000 | 7.000 |
| CS | 944.000 | 5.394 | 1.269 | 1.000 | 5.000 | 6.000 | 6.000 | 7.000 |
| VOC | 944.000 | 2.842 | 2.273 | 0.000 | 1.000 | 2.000 | 5.000 | 6.000 |
| RP | 944.000 | 47.043 | 16.423 | 19.000 | 34.000 | 44.000 | 58.000 | 91.000 |
| IP | 944.000 | 4.566 | 1.599 | 1.000 | 3.000 | 4.000 | 6.000 | 7.000 |
| Temperature | 944.000 | 16.332 | 5.975 | 1.000 | 14.000 | 17.000 | 21.000 | 24.000 |
| fail | 944.000 | 0.416 | 0.493 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 |

Grafico generado: `outputs/figures/fase1/fase1_distribuciónes_sensores.png`.

## 4. Relaciónes entre sensores

Correlaciónes más relevantes entre sensores:

| variable_1 | variable_2 | correlación |
| --- | --- | --- |
| AQ | VOC | 0.619 |
| tempMode | RP | 0.409 |
| USS | VOC | -0.399 |
| IP | Temperature | 0.373 |
| USS | CS | -0.353 |
| USS | Temperature | -0.225 |
| VOC | Temperature | 0.209 |
| USS | IP | -0.206 |
| CS | IP | 0.186 |
| RP | IP | -0.159 |
| AQ | USS | -0.157 |
| CS | Temperature | 0.144 |

## 5. Correlaciónes con la variable objetivo

Correlación de cada variable con `fail`:

|  | corr_con_fail |
| --- | --- |
| fail | 1.000 |
| VOC | 0.797 |
| AQ | 0.583 |
| Temperature | 0.190 |
| IP | 0.086 |
| RP | 0.054 |
| CS | 0.019 |
| tempMode | -0.014 |
| footfall | -0.073 |
| USS | -0.467 |

Grafico generado: `outputs/figures/fase1/fase1_matriz_correlación.png`.

## 6. Comportamiento de la variable objetivo `fail`

Distribución de clases:

| Clase `fail` | Registros | Porcentaje |
|---|---:|---:|
| 0 - funcionamiento correcto | 551 | 58.37% |
| 1 - fallo | 393 | 41.63% |

Comparación de medias por clase:

|  | 0 | 1 |
| --- | --- | --- |
| footfall | 373.150 | 212.770 |
| tempMode | 3.760 | 3.680 |
| AQ | 3.620 | 5.320 |
| USS | 3.480 | 2.180 |
| CS | 5.370 | 5.420 |
| VOC | 1.310 | 4.990 |
| RP | 46.300 | 48.090 |
| IP | 4.450 | 4.730 |
| Temperature | 15.370 | 17.680 |

Comparación de medianas por clase:

|  | 0 | 1 |
| --- | --- | --- |
| footfall | 32.000 | 14.000 |
| tempMode | 3.000 | 3.000 |
| AQ | 4.000 | 6.000 |
| USS | 3.000 | 2.000 |
| CS | 6.000 | 6.000 |
| VOC | 1.000 | 5.000 |
| RP | 43.000 | 45.000 |
| IP | 4.000 | 5.000 |
| Temperature | 16.000 | 19.000 |

Gráficos generados:

- `outputs/figures/fase1/fase1_sensores_por_fail.png`
- `outputs/figures/fase1/fase1_footfall_por_fail_log.png`
- `outputs/figures/fase1/fase1_sensores_por_fail_subplots.png`

## 7. Distribución de clases

El dataset tiene un 58.37% de registros sin fallo y un 41.63% con fallo.

Grafico generado: `outputs/figures/fase1/fase1_distribución_fail.png`.

## 8. Archivos generados

- `outputs/figures/fase1/fase1_distribuciónes_sensores.png`
- `outputs/figures/fase1/fase1_distribución_fail.png`
- `outputs/figures/fase1/fase1_matriz_correlación.png`
- `outputs/figures/fase1/fase1_sensores_por_fail.png`
- `outputs/figures/fase1/fase1_footfall_por_fail_log.png`
- `outputs/figures/fase1/fase1_sensores_por_fail_subplots.png`


