"""Fase 3: ingenieria y evaluacion de caracteristicas."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "data_preparado.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "outputs" / "figures" / "fase3"
REPORTS_DIR = ROOT / "outputs" / "reports" / "fase3"

TARGET = "fail"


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


def zscore(series: pd.Series) -> pd.Series:
    std = series.std(ddof=0)
    if std == 0:
        return pd.Series(0.0, index=series.index)
    return (series - series.mean()) / std


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    featured = df.copy()

    temp_q25 = featured["Temperature"].quantile(0.25)
    temp_q50 = featured["Temperature"].quantile(0.50)
    temp_q75 = featured["Temperature"].quantile(0.75)

    featured["temp_rango"] = pd.cut(
        featured["Temperature"],
        bins=[-np.inf, temp_q25, temp_q50, temp_q75, np.inf],
        labels=["baja", "media", "alta", "critica"],
        include_lowest=True,
    )
    featured["temp_rango_code"] = featured["temp_rango"].cat.codes
    featured["temp_alta"] = (featured["Temperature"] >= temp_q75).astype(int)

    featured["air_risk_index"] = featured["AQ"] + featured["VOC"]
    featured["ultrasonic_risk"] = featured["USS"].max() - featured["USS"]
    featured["ip_temperature_ratio"] = featured["IP"] / (featured["Temperature"] + 1)
    featured["thermal_pressure_index"] = featured["IP"] * featured["Temperature"]

    featured["operating_load_index"] = (
        zscore(featured["RP"]) + zscore(featured["IP"]) + zscore(featured["Temperature"])
    )

    featured["environmental_mechanical_risk"] = (
        zscore(featured["VOC"])
        + zscore(featured["AQ"])
        + zscore(featured["ultrasonic_risk"])
        + zscore(featured["Temperature"])
    )

    voc_high = (featured["VOC"] >= featured["VOC"].quantile(0.75)).astype(int)
    aq_high = (featured["AQ"] >= featured["AQ"].quantile(0.75)).astype(int)
    uss_low = (featured["USS"] <= featured["USS"].quantile(0.25)).astype(int)
    temp_high = featured["temp_alta"]
    featured["risk_score"] = voc_high + aq_high + uss_low + temp_high

    return featured


def evaluate_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    original_cols = {
        "footfall",
        "tempMode",
        "AQ",
        "USS",
        "CS",
        "VOC",
        "RP",
        "IP",
        "Temperature",
        "fail",
        "footfall_log",
    }
    new_numeric_cols = [
        col
        for col in df.select_dtypes(include="number").columns
        if col not in original_cols and col != TARGET
    ]

    correlations = (
        df[new_numeric_cols + [TARGET]]
        .corr(numeric_only=True)[TARGET]
        .drop(TARGET)
        .sort_values(key=lambda values: values.abs(), ascending=False)
        .to_frame("corr_con_fail")
    )

    grouped_means = df.groupby(TARGET)[new_numeric_cols].mean().T
    grouped_means["diferencia_media_1_menos_0"] = grouped_means[1] - grouped_means[0]
    grouped_means = grouped_means.sort_values(
        "diferencia_media_1_menos_0", key=lambda values: values.abs(), ascending=False
    )

    temp_distribution = pd.crosstab(
        df["temp_rango"], df[TARGET], normalize="index"
    ).rename(columns={0: "pct_fail_0", 1: "pct_fail_1"}) * 100

    return correlations, grouped_means, temp_distribution


def create_figures(df: pd.DataFrame, correlations: pd.DataFrame) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    corr_plot = correlations.reset_index().rename(columns={"index": "feature"})
    plt.figure(figsize=(10, 5))
    sns.barplot(data=corr_plot, x="corr_con_fail", y="feature", color="#4C78A8")
    plt.axvline(0, color="black", linewidth=0.8)
    plt.title("Correlacion de nuevas variables con fail")
    plt.xlabel("Correlacion")
    plt.ylabel("Nueva variable")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase3_correlacion_features_fail.png", dpi=160)
    plt.close()

    selected = [
        "risk_score",
        "environmental_mechanical_risk",
        "air_risk_index",
        "ultrasonic_risk",
        "thermal_pressure_index",
        "ip_temperature_ratio",
    ]
    melted = df.melt(id_vars=TARGET, value_vars=selected, var_name="feature", value_name="valor")
    grid = sns.catplot(
        data=melted,
        x=TARGET,
        y="valor",
        col="feature",
        kind="box",
        col_wrap=3,
        sharey=False,
        height=3.2,
        aspect=1.2,
        color="#72B7B2",
    )
    grid.fig.suptitle("Nuevas variables segun clase de fallo", y=1.03)
    grid.set_axis_labels("fail", "valor")
    plt.tight_layout()
    grid.savefig(FIGURES_DIR / "fase3_features_por_fail.png", dpi=160)
    plt.close()

    temp_counts = pd.crosstab(df["temp_rango"], df[TARGET], normalize="index") * 100
    temp_counts = temp_counts.reset_index().melt(
        id_vars="temp_rango", var_name="fail", value_name="porcentaje"
    )
    plt.figure(figsize=(8, 5))
    sns.barplot(data=temp_counts, x="temp_rango", y="porcentaje", hue="fail", palette=["#4C78A8", "#E45756"])
    plt.title("Distribucion de fallos por rango de temperatura")
    plt.xlabel("Rango de temperatura")
    plt.ylabel("Porcentaje dentro del rango")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase3_temp_rango_fail.png", dpi=160)
    plt.close()


def build_features_report(df: pd.DataFrame) -> str:
    definitions = pd.DataFrame(
        [
            {
                "feature": "temp_rango",
                "formula": "Temperature agrupada por cuartiles",
                "justificacion": "Permite interpretar la temperatura por zonas operativas.",
            },
            {
                "feature": "temp_rango_code",
                "formula": "codificacion ordinal de temp_rango",
                "justificacion": "Version numerica de los rangos de temperatura.",
            },
            {
                "feature": "temp_alta",
                "formula": "1 si Temperature >= Q3, si no 0",
                "justificacion": "Indicador de posible sobrecalentamiento.",
            },
            {
                "feature": "air_risk_index",
                "formula": "AQ + VOC",
                "justificacion": "Resume deterioro ambiental y presencia de compuestos volatiles.",
            },
            {
                "feature": "ultrasonic_risk",
                "formula": "max(USS) - USS",
                "justificacion": "Convierte valores bajos de USS en mayor puntuacion de riesgo.",
            },
            {
                "feature": "ip_temperature_ratio",
                "formula": "IP / (Temperature + 1)",
                "justificacion": "Relaciona presion de entrada con temperatura de operacion.",
            },
            {
                "feature": "thermal_pressure_index",
                "formula": "IP * Temperature",
                "justificacion": "Aproxima una condicion combinada de presion y carga termica.",
            },
            {
                "feature": "operating_load_index",
                "formula": "z(RP) + z(IP) + z(Temperature)",
                "justificacion": "Indicador sintetico de carga operativa.",
            },
            {
                "feature": "environmental_mechanical_risk",
                "formula": "z(VOC) + z(AQ) + z(ultrasonic_risk) + z(Temperature)",
                "justificacion": "Combina las senales mas relacionadas con fallo en la Fase 1.",
            },
            {
                "feature": "risk_score",
                "formula": "VOC alto + AQ alto + USS bajo + Temperature alta",
                "justificacion": "Puntuacion interpretable de riesgo basada en umbrales.",
            },
        ]
    )

    temp_thresholds = pd.DataFrame(
        {
            "umbral": ["Q1 Temperature", "Q2 Temperature", "Q3 Temperature"],
            "valor": [
                df["Temperature"].quantile(0.25),
                df["Temperature"].quantile(0.50),
                df["Temperature"].quantile(0.75),
            ],
        }
    )

    return f"""# Fase 3. Variables generadas

## 1. Objetivo

Esta fase propone nuevas variables y transformaciones para mejorar la capacidad de los modelos de detectar fallos. Las variables se basan en los patrones observados en las fases anteriores: importancia de `VOC`, `AQ`, `USS`, `Temperature`, `IP` y condiciones operativas combinadas.

## 2. Umbrales utilizados

Para evitar introducir umbrales arbitrarios, algunos indicadores se calculan usando cuartiles del propio dataset.

{format_table(temp_thresholds, include_index=False)}

## 3. Nuevas variables

{format_table(definitions, include_index=False)}

## 4. Dataset generado

Se ha generado `data/processed/data_features.csv`, que conserva las variables originales y anade las nuevas caracteristicas.

| Elemento | Valor |
|---|---:|
| Filas | {df.shape[0]} |
| Columnas | {df.shape[1]} |

## 5. Graficos generados

- `outputs/figures/fase3/fase3_correlacion_features_fail.png`
- `outputs/figures/fase3/fase3_features_por_fail.png`
- `outputs/figures/fase3/fase3_temp_rango_fail.png`
"""


def build_evaluation_report(
    correlations: pd.DataFrame,
    grouped_means: pd.DataFrame,
    temp_distribution: pd.DataFrame,
) -> str:
    top_feature = correlations.iloc[0]
    top_feature_name = correlations.index[0]

    return f"""# Fase 3. Evaluacion de variables generadas

## 1. Correlacion con `fail`

{format_table(correlations)}

La variable generada con mayor asociacion lineal con `fail` es `{top_feature_name}`, con una correlacion de {top_feature['corr_con_fail']:.3f}.

Grafico generado: `outputs/figures/fase3/fase3_correlacion_features_fail.png`.

## 2. Comparacion de medias por clase

{format_table(grouped_means)}

Grafico generado: `outputs/figures/fase3/fase3_features_por_fail.png`.

## 3. Rangos de temperatura y fallo

La siguiente tabla muestra el porcentaje de registros sin fallo y con fallo dentro de cada rango de temperatura.

{format_table(temp_distribution)}

Grafico generado: `outputs/figures/fase3/fase3_temp_rango_fail.png`.

## 4. Conclusion

Las variables mas prometedoras son las que combinan las senales detectadas en la Fase 1: `environmental_mechanical_risk`, `air_risk_index`, `ultrasonic_risk` y `risk_score`.

Estas variables son utiles porque no solo resumen informacion estadistica, sino que tambien tienen una interpretacion industrial clara: deterioro ambiental, cambios en el sensor ultrasonico, aumento de temperatura y acumulacion de condiciones de riesgo.

No obstante, estas variables deben validarse posteriormente mediante modelos de Machine Learning. La correlacion y las diferencias por clase indican potencial, pero la evaluacion definitiva se realizara comparando el rendimiento de los modelos en fases posteriores.
"""


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA_PATH)
    featured = create_features(df)
    correlations, grouped_means, temp_distribution = evaluate_features(featured)
    create_figures(featured, correlations)

    featured.to_csv(PROCESSED_DIR / "data_features.csv", index=False)
    correlations.to_csv(REPORTS_DIR / "fase3_correlacion_features.csv")
    grouped_means.to_csv(REPORTS_DIR / "fase3_medias_features_por_fail.csv")
    temp_distribution.to_csv(REPORTS_DIR / "fase3_temp_rango_fail.csv")

    features_report = build_features_report(featured)
    evaluation_report = build_evaluation_report(correlations, grouped_means, temp_distribution)

    (REPORTS_DIR / "fase3_features_generadas.md").write_text(features_report, encoding="utf-8")
    (REPORTS_DIR / "fase3_evaluacion_features.md").write_text(evaluation_report, encoding="utf-8")

    print(f"Dataset con features: {featured.shape[0]} filas, {featured.shape[1]} columnas")
    print(f"Informes generados en: {REPORTS_DIR}")
    print(f"Graficos generados en: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
