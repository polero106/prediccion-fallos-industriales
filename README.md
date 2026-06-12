# Proyecto de analisis de datos

Estructura inicial para trabajar por fases:

- `data/raw/`: datos originales sin modificar.
- `data/processed/`: datos limpios o transformados.
- `notebooks/`: exploracion y pruebas visuales.
- `src/`: scripts principales por fase.
- `outputs/figures/fase1/`, `outputs/figures/fase2/`, `outputs/figures/fase3/`, `outputs/figures/fase4/`, `outputs/figures/fase5/`, `outputs/figures/fase6/`: graficos generados por fase.
- `outputs/models/`: modelos guardados, si aplica.
- `outputs/reports/fase1/`, `outputs/reports/fase2/`, `outputs/reports/fase3/`, `outputs/reports/fase4/`, `outputs/reports/fase5/`, `outputs/reports/fase6/`: metricas, tablas e informes por fase.
- `app/dashboard.py`: dashboard interactivo del sistema.

## Flujo previsto

1. Exploracion inicial de datos.
2. Limpieza y preparacion.
3. Ingenieria de caracteristicas.
4. Deteccion de anomalias.
5. Prediccion de fallos.
6. Interpretacion de resultados.
7. Visualizacion y dashboard.

## Dashboard

Ejecutar:

```powershell
streamlit run app/dashboard.py
```
