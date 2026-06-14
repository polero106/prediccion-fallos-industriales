"""Mejoras opcionales: índice de salud de máquina y alertas automáticas."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "data_anomalias.csv"
MODEL_PATH = ROOT / "outputs" / "models" / "fase5" / "modelo_final.joblib"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "outputs" / "figures" / "mejoras_opcionales"
REPORTS_DIR = ROOT / "outputs" / "reports" / "mejoras_opcionales"

TARGET = "fail"

RISK_COLUMNS = [
    "footfall",
    "tempMode",
    "AQ",
    "USS",
    "CS",
    "VOC",
    "RP",
    "IP",
    "Temperature",
    "footfall_log",
    "temp_rango_code",
    "temp_alta",
    "air_risk_index",
    "ultrasonic_risk",
    "ip_temperature_ratio",
    "thermal_pressure_index",
    "operating_load_index",
    "environmental_mechanical_risk",
    "risk_score",
]


def format_value(value) -> str:
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def format_table(df: pd.DataFrame, decimals: int = 3, include_index: bool = True) -> str:
    data = df.round(decimals).copy()
    if include_index:
        index_name = data.index.name or ""
        data = data.reset_index().rename(columns={"index": index_name})

    headers = [str(col) for col in data.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in data.iterrows():
        lines.append("| " + " | ".join(format_value(value) for value in row) + " |")
    return "\n".join(lines)


def minmax(series: pd.Series) -> pd.Series:
    minimum = series.min()
    maximum = series.max()
    if maximum == minimum:
        return pd.Series(0.0, index=series.index)
    return (series - minimum) / (maximum - minimum)


def classify_health(value: float) -> str:
    if value >= 85:
        return "Saludable"
    if value >= 70:
        return "Bajo riesgo"
    if value >= 50:
        return "Riesgo moderado"
    if value >= 30:
        return "Riesgo alto"
    return "Estado crítico"


def classify_alert(row: pd.Series) -> str:
    if row["machine_health_status"] == "Estado crítico" or row["probabilidad_fallo"] >= 0.85:
        return "Crítico"
    if row["machine_health_status"] == "Riesgo alto" or row["probabilidad_fallo"] >= 0.70:
        return "Prioritario"
    if row["machine_health_status"] == "Riesgo moderado" or row["lof_anomaly"] == 1:
        return "Revisar"
    return "Sin alerta"


def alert_priority(alert: str) -> int:
    priorities = {
        "Sin alerta": 0,
        "Revisar": 1,
        "Prioritario": 2,
        "Crítico": 3,
    }
    return priorities[alert]


def build_health_dataset() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    model = joblib.load(MODEL_PATH)
    result = df.copy()

    result["probabilidad_fallo"] = model.predict_proba(result[RISK_COLUMNS])[:, 1]

    probability_risk = result["probabilidad_fallo"]
    anomaly_risk = result["lof_anomaly"].astype(float)
    risk_score_norm = result["risk_score"] / result["risk_score"].max()
    environmental_risk = minmax(result["environmental_mechanical_risk"])

    result["machine_risk_index"] = (
        0.50 * probability_risk
        + 0.20 * anomaly_risk
        + 0.20 * risk_score_norm
        + 0.10 * environmental_risk
    )
    result["machine_health_index"] = (100 * (1 - result["machine_risk_index"])).clip(0, 100)
    result["machine_health_status"] = result["machine_health_index"].apply(classify_health)
    result["maintenance_alert"] = result.apply(classify_alert, axis=1)
    result["alert_priority"] = result["maintenance_alert"].apply(alert_priority)

    return result


def create_figures(df: pd.DataFrame) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(9, 5))
    sns.histplot(df["machine_health_index"], bins=30, color="#4C78A8")
    plt.title("Distribución del índice de salud de máquina")
    plt.xlabel("machine_health_index")
    plt.ylabel("Registros")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "distribucion_health_index.png", dpi=160)
    plt.close()

    order = ["Saludable", "Bajo riesgo", "Riesgo moderado", "Riesgo alto", "Estado crítico"]
    counts = df["machine_health_status"].value_counts().reindex(order).fillna(0).reset_index()
    counts.columns = ["estado", "registros"]
    plt.figure(figsize=(10, 5))
    sns.barplot(data=counts, x="estado", y="registros", hue="estado", legend=False)
    plt.title("Estado de salud de la máquina")
    plt.xlabel("Estado")
    plt.ylabel("Registros")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "estado_salud_maquina.png", dpi=160)
    plt.close()

    alert_order = ["Sin alerta", "Revisar", "Prioritario", "Crítico"]
    alert_counts = df["maintenance_alert"].value_counts().reindex(alert_order).fillna(0).reset_index()
    alert_counts.columns = ["alerta", "registros"]
    plt.figure(figsize=(9, 5))
    sns.barplot(data=alert_counts, x="alerta", y="registros", hue="alerta", legend=False)
    plt.title("Alertas automáticas de mantenimiento")
    plt.xlabel("Alerta")
    plt.ylabel("Registros")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "alertas_mantenimiento.png", dpi=160)
    plt.close()


def build_reports(df: pd.DataFrame) -> tuple[str, str]:
    status_order = ["Saludable", "Bajo riesgo", "Riesgo moderado", "Riesgo alto", "Estado crítico"]
    alert_order = ["Sin alerta", "Revisar", "Prioritario", "Crítico"]

    status_summary = (
        df.groupby("machine_health_status", observed=False)
        .agg(
            registros=("machine_health_status", "size"),
            probabilidad_media_fallo=("probabilidad_fallo", "mean"),
            tasa_fallo_real=(TARGET, "mean"),
            anomalias_pct=("lof_anomaly", "mean"),
            health_index_medio=("machine_health_index", "mean"),
        )
        .reindex(status_order)
        .fillna(0)
    )
    status_summary["tasa_fallo_real"] *= 100
    status_summary["anomalias_pct"] *= 100

    alert_summary = (
        df.groupby("maintenance_alert", observed=False)
        .agg(
            registros=("maintenance_alert", "size"),
            probabilidad_media_fallo=("probabilidad_fallo", "mean"),
            tasa_fallo_real=(TARGET, "mean"),
            anomalias_pct=("lof_anomaly", "mean"),
            health_index_medio=("machine_health_index", "mean"),
        )
        .reindex(alert_order)
        .fillna(0)
    )
    alert_summary["tasa_fallo_real"] *= 100
    alert_summary["anomalias_pct"] *= 100

    health_report = f"""# Mejora opcional. Índice de Salud de la Máquina

## 1. Objetivo

Esta mejora opcional define un indicador propio para resumir el estado operativo de cada máquina o registro en una escala de 0 a 100.

Un valor alto indica mejor salud operativa. Un valor bajo indica mayor riesgo de fallo.

## 2. Variables utilizadas

El índice combina cuatro componentes:

- `probabilidad_fallo`: probabilidad estimada por el modelo Random Forest.
- `lof_anomaly`: indicador de comportamiento anómalo detectado en la Fase 4.
- `risk_score`: puntuación sintética creada en la Fase 3.
- `environmental_mechanical_risk`: indicador combinado de riesgo ambiental y mecánico.

## 3. Fórmula

```text
machine_risk_index =
    0.50 * probabilidad_fallo
  + 0.20 * lof_anomaly
  + 0.20 * risk_score_normalizado
  + 0.10 * environmental_mechanical_risk_normalizado

machine_health_index = 100 * (1 - machine_risk_index)
```

## 4. Niveles de salud

| Rango del índice | Estado |
|---|---|
| 85 - 100 | Saludable |
| 70 - 84.99 | Bajo riesgo |
| 50 - 69.99 | Riesgo moderado |
| 30 - 49.99 | Riesgo alto |
| 0 - 29.99 | Estado crítico |

## 5. Resultados

{format_table(status_summary)}

Gráficos generados:

- `outputs/figures/mejoras_opcionales/distribucion_health_index.png`
- `outputs/figures/mejoras_opcionales/estado_salud_maquina.png`

## 6. Interpretación

El índice de salud convierte la salida del modelo y las señales de anomalía en una métrica operativa fácil de interpretar. Esto permite priorizar máquinas o registros según su estado, no solo según una probabilidad aislada.

Desde una perspectiva industrial, este indicador puede usarse para ordenar revisiones, planificar mantenimiento preventivo y comunicar el estado del sistema a perfiles no técnicos.
"""

    alert_report = f"""# Mejora opcional. Sistema de Alertas Automáticas

## 1. Objetivo

Esta mejora crea alertas automáticas de mantenimiento a partir del índice de salud, la probabilidad de fallo y la detección de anomalías.

## 2. Niveles de alerta

| Alerta | Criterio general |
|---|---|
| Sin alerta | Estado saludable o bajo riesgo sin anomalía relevante |
| Revisar | Riesgo moderado o anomalía detectada |
| Prioritario | Riesgo alto o probabilidad de fallo elevada |
| Crítico | Estado crítico o probabilidad de fallo muy alta |

## 3. Resultados

{format_table(alert_summary)}

Grafico generado:

- `outputs/figures/mejoras_opcionales/alertas_mantenimiento.png`

## 4. Interpretación

Las alertas traducen los resultados del modelo a decisiones de mantenimiento. En lugar de mostrar solamente probabilidades, el sistema indica si el registro requiere revisión, atención prioritaria o actuación crítica.

Este enfoque es útil porque en un entorno industrial la decisión final suele depender de niveles de acción claros y no solo de métricas estadísticas.
"""

    status_summary.to_csv(REPORTS_DIR / "resumen_estados_salud.csv")
    alert_summary.to_csv(REPORTS_DIR / "resumen_alertas.csv")

    return health_report, alert_report


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    df = build_health_dataset()
    create_figures(df)
    health_report, alert_report = build_reports(df)

    df.to_csv(PROCESSED_DIR / "data_health_index.csv", index=False)
    (REPORTS_DIR / "indice_salud_maquina.md").write_text(health_report, encoding="utf-8")
    (REPORTS_DIR / "alertas_mantenimiento.md").write_text(alert_report, encoding="utf-8")

    print(f"Dataset con indice de salud: {df.shape[0]} filas, {df.shape[1]} columnas")
    print(f"Informes generados en: {REPORTS_DIR}")
    print(f"Gráficos generados en: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
