# Fase 2. Calidad de los datos

## 1. Resumen general

| Elemento | Valor |
|---|---:|
| Filas originales | 944 |
| Columnas originales | 10 |
| Duplicados exactos detectados | 1 |
| Filas tras eliminar duplicados exactos | 943 |
| Total de valores nulos | 0 |

## 2. Valores nulos

|  | nulos | nulos_pct |
| --- | --- | --- |
| footfall | 0 | 0.000 |
| tempMode | 0 | 0.000 |
| AQ | 0 | 0.000 |
| USS | 0 | 0.000 |
| CS | 0 | 0.000 |
| VOC | 0 | 0.000 |
| RP | 0 | 0.000 |
| IP | 0 | 0.000 |
| Temperature | 0 | 0.000 |
| fail | 0 | 0.000 |

Grafico generado: `outputs/figures/fase2/fase2_valores_nulos.png`.

## 3. Tipos de datos y cardinalidad

|  | tipo | valores_unicos |
| --- | --- | --- |
| footfall | int64 | 99 |
| tempMode | int64 | 8 |
| AQ | int64 | 7 |
| USS | int64 | 7 |
| CS | int64 | 7 |
| VOC | int64 | 7 |
| RP | int64 | 71 |
| IP | int64 | 7 |
| Temperature | int64 | 24 |
| fail | int64 | 2 |

## 4. Registros duplicados

Se han encontrado 1 registros duplicados exactos. A continuacion se muestran las filas implicadas:

| fila_original | footfall | tempMode | AQ | USS | CS | VOC | RP | IP | Temperature | fail |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 730 | 31 | 5 | 3 | 3 | 6 | 1 | 48 | 6 | 21 | 0 |
| 766 | 31 | 5 | 3 | 3 | 6 | 1 | 48 | 6 | 21 | 0 |

## 5. Rangos de variables

|  | min | max | media | mediana |
| --- | --- | --- | --- | --- |
| footfall | 0 | 7300 | 306.381 | 22.000 |
| tempMode | 0 | 7 | 3.728 | 3.000 |
| AQ | 1 | 7 | 4.325 | 4.000 |
| USS | 1 | 7 | 2.940 | 3.000 |
| CS | 1 | 7 | 5.394 | 6.000 |
| VOC | 0 | 6 | 2.842 | 2.000 |
| RP | 19 | 91 | 47.043 | 44.000 |
| IP | 1 | 7 | 4.566 | 4.000 |
| Temperature | 1 | 24 | 16.332 | 17.000 |
| fail | 0 | 1 | 0.416 | 0.000 |

## 6. Valores atípicos según IQR

Se ha aplicado el metodo del rango intercuartilico: valores por debajo de `Q1 - 1.5 * IQR` o por encima de `Q3 + 1.5 * IQR`.

| variable | q1 | q3 | iqr | limite_inferior | limite_superior | outliers_inferiores | outliers_superiores | outliers_total | outliers_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| footfall | 1.000 | 110.000 | 109.000 | -162.500 | 273.500 | 0 | 154 | 154 | 16.314 |
| CS | 5.000 | 6.000 | 1.000 | 3.500 | 7.500 | 87 | 0 | 87 | 9.216 |
| Temperature | 14.000 | 21.000 | 7.000 | 3.500 | 31.500 | 48 | 0 | 48 | 5.085 |
| AQ | 3.000 | 6.000 | 3.000 | -1.500 | 10.500 | 0 | 0 | 0 | 0.000 |
| tempMode | 1.000 | 7.000 | 6.000 | -8.000 | 16.000 | 0 | 0 | 0 | 0.000 |
| USS | 2.000 | 4.000 | 2.000 | -1.000 | 7.000 | 0 | 0 | 0 | 0.000 |
| VOC | 1.000 | 5.000 | 4.000 | -5.000 | 11.000 | 0 | 0 | 0 | 0.000 |
| RP | 34.000 | 58.000 | 24.000 | -2.000 | 94.000 | 0 | 0 | 0 | 0.000 |
| IP | 3.000 | 6.000 | 3.000 | -1.500 | 10.500 | 0 | 0 | 0 | 0.000 |

Grafico generado: `outputs/figures/fase2/fase2_outliers_iqr.png`.

## 7. Archivos generados

- `data/processed/data_preparado.csv`
- `data/processed/data_scaled.csv`
- `outputs/reports/fase2/fase2_outliers_iqr.csv`
- `outputs/reports/fase2/fase2_scaling_params.csv`
- `outputs/figures/fase2/fase2_valores_nulos.png`
- `outputs/figures/fase2/fase2_outliers_iqr.png`
- `outputs/figures/fase2/fase2_transformacion_footfall.png`


