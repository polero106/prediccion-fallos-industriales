# Proyecto de análisis de datos

Estructura inicial para trabajar por fases:

- `data/raw/`: datos originales sin modificar.
- `data/processed/`: datos limpios o transformados.
- `notebooks/`: exploracion y pruebas visuales.
- `src/`: scripts principales por fase.
- `outputs/figures/fase1/`, `outputs/figures/fase2/`, `outputs/figures/fase3/`, `outputs/figures/fase4/`, `outputs/figures/fase5/`, `outputs/figures/fase6/`: gráficos generados por fase.
- `outputs/models/`: modelos guardados, si aplica.
- `outputs/reports/fase1/`, `outputs/reports/fase2/`, `outputs/reports/fase3/`, `outputs/reports/fase4/`, `outputs/reports/fase5/`, `outputs/reports/fase6/`: métricas, tablas e informes por fase.
- `outputs/reports/mejoras_opcionales/`: índice de salud de máquina y alertas automáticas.
- `app/dashboard.py`: dashboard interactivo del sistema.

## Flujo previsto

1. Exploración inicial de datos.
2. Limpieza y preparación.
3. Ingeniería de características.
4. Detección de anomalías.
5. Predicción de fallos.
6. Interpretación de resultados.
7. Visualización y dashboard.
8. Mejoras opcionales: índice de salud de máquina y alertas automáticas.

## Dashboard

Ejecutar:

```powershell
streamlit run app/dashboard.py
```


