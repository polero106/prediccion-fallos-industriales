"""Fase 4: deteccion de anomalias en sensores industriales."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "data_features.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "outputs" / "figures" / "fase4"
REPORTS_DIR = ROOT / "outputs" / "reports" / "fase4"

TARGET = "fail"
RANDOM_STATE = 42
CONTAMINATION = 0.10


FEATURES_FOR_ANOMALY = [
    "footfall_log",
    "AQ",
    "USS",
    "CS",
    "VOC",
    "RP",
    "IP",
    "Temperature",
    "air_risk_index",
    "ultrasonic_risk",
    "environmental_mechanical_risk",
    "risk_score",
    "operating_load_index",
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


def standardize(X: pd.DataFrame) -> tuple[np.ndarray, pd.DataFrame]:
    means = X.mean()
    stds = X.std(ddof=0).replace(0, 1)
    X_scaled = ((X - means) / stds).to_numpy()
    scaling_params = pd.DataFrame(
        {
            "variable": X.columns,
            "media": means.to_numpy(),
            "desviacion_tipica": stds.to_numpy(),
        }
    )
    return X_scaled, scaling_params


def calculate_lof_scores(X_scaled: np.ndarray, n_neighbors: int = 25) -> np.ndarray:
    diff = X_scaled[:, None, :] - X_scaled[None, :, :]
    distances = np.sqrt(np.sum(diff * diff, axis=2))
    neighbor_idx = np.argsort(distances, axis=1)[:, 1 : n_neighbors + 1]
    sorted_distances = np.sort(distances, axis=1)
    k_distance = sorted_distances[:, n_neighbors]

    reachability = np.maximum(distances[np.arange(len(X_scaled))[:, None], neighbor_idx], k_distance[neighbor_idx])
    local_reachability_density = 1 / (reachability.mean(axis=1) + 1e-12)

    lof_scores = (
        local_reachability_density[neighbor_idx].mean(axis=1)
        / (local_reachability_density + 1e-12)
    )
    return lof_scores


def calculate_robust_scores(X: pd.DataFrame) -> np.ndarray:
    median = X.median()
    mad = (X - median).abs().median().replace(0, 1)
    robust_z = 0.6745 * (X - median) / mad
    return np.sqrt((robust_z * robust_z).sum(axis=1)).to_numpy()


def pca_two_components(X_scaled: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    centered = X_scaled - X_scaled.mean(axis=0)
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    components = vt[:2].T
    coords = centered @ components
    variances = np.var(coords, axis=0)
    explained = variances / np.var(centered, axis=0).sum()
    return coords, explained


def mark_top_anomalies(scores: np.ndarray) -> np.ndarray:
    n_anomalies = max(1, int(np.ceil(len(scores) * CONTAMINATION)))
    threshold = np.sort(scores)[-n_anomalies]
    return (scores >= threshold).astype(int)


def detect_anomalies(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, np.ndarray]:
    X = df[FEATURES_FOR_ANOMALY].copy()
    X_scaled, scaling_params = standardize(X)

    lof_score = calculate_lof_scores(X_scaled, n_neighbors=25)
    robust_score = calculate_robust_scores(X)

    result = df.copy()
    result["lof_anomaly"] = mark_top_anomalies(lof_score)
    result["lof_anomaly_score"] = lof_score
    result["robust_anomaly"] = mark_top_anomalies(robust_score)
    result["robust_anomaly_score"] = robust_score
    result["anomaly_consensus"] = (
        (result["lof_anomaly"] == 1) & (result["robust_anomaly"] == 1)
    ).astype(int)

    return result, scaling_params, X_scaled


def build_summary_tables(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    methods = {
        "Local Outlier Factor": "lof_anomaly",
        "Distancia robusta": "robust_anomaly",
        "Consenso LOF + distancia robusta": "anomaly_consensus",
    }
    rows = []
    for method_name, col in methods.items():
        anomaly_count = int(df[col].sum())
        normal = df[df[col] == 0]
        anomaly = df[df[col] == 1]
        rows.append(
            {
                "metodo": method_name,
                "anomalias": anomaly_count,
                "anomalias_pct": anomaly_count / len(df) * 100,
                "fallos_en_normales_pct": normal[TARGET].mean() * 100,
                "fallos_en_anomalias_pct": anomaly[TARGET].mean() * 100 if anomaly_count else 0,
                "fallos_en_anomalias": int(anomaly[TARGET].sum()),
            }
        )
    summary = pd.DataFrame(rows)

    isolation_crosstab = pd.crosstab(
        df["lof_anomaly"],
        df[TARGET],
        margins=True,
    ).rename(index={0: "normal", 1: "anomalia"}, columns={0: "fail_0", 1: "fail_1"})

    sensor_cols = [
        "VOC",
        "AQ",
        "USS",
        "Temperature",
        "IP",
        "RP",
        "footfall_log",
        "air_risk_index",
        "ultrasonic_risk",
        "environmental_mechanical_risk",
        "risk_score",
    ]
    sensor_profile = df.groupby("lof_anomaly")[sensor_cols].mean().T
    sensor_profile = sensor_profile.rename(columns={0: "media_normal", 1: "media_anomalia"})
    sensor_profile["diferencia_anomalia_menos_normal"] = (
        sensor_profile["media_anomalia"] - sensor_profile["media_normal"]
    )
    sensor_profile = sensor_profile.sort_values(
        "diferencia_anomalia_menos_normal",
        key=lambda values: values.abs(),
        ascending=False,
    )

    return summary, isolation_crosstab, sensor_profile


def create_figures(df: pd.DataFrame, X_scaled: np.ndarray) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    rate_data = (
        df.groupby("lof_anomaly")[TARGET]
        .agg(tasa_fallo="mean", registros="count")
        .reset_index()
    )
    rate_data["tasa_fallo"] *= 100
    rate_data["grupo"] = rate_data["lof_anomaly"].map({0: "Normal", 1: "Anomalia"})
    plt.figure(figsize=(7, 5))
    sns.barplot(data=rate_data, x="grupo", y="tasa_fallo", hue="grupo", palette=["#4C78A8", "#E45756"], legend=False)
    plt.title("Tasa de fallos en registros normales y anomalos")
    plt.xlabel("Grupo")
    plt.ylabel("Porcentaje de fail = 1")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase4_anomalias_vs_fail.png", dpi=160)
    plt.close()

    plt.figure(figsize=(8, 5))
    sns.boxplot(data=df, x=TARGET, y="lof_anomaly_score", hue=TARGET, palette=["#4C78A8", "#E45756"], legend=False)
    plt.title("Score de anomalia LOF segun fail")
    plt.xlabel("fail")
    plt.ylabel("Score de anomalia")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase4_score_anomalia_por_fail.png", dpi=160)
    plt.close()

    selected = ["VOC", "AQ", "USS", "Temperature", "air_risk_index", "risk_score"]
    melted = df.melt(
        id_vars="lof_anomaly",
        value_vars=selected,
        var_name="variable",
        value_name="valor",
    )
    grid = sns.catplot(
        data=melted,
        x="lof_anomaly",
        y="valor",
        col="variable",
        kind="box",
        col_wrap=3,
        sharey=False,
        height=3.1,
        aspect=1.2,
        color="#72B7B2",
    )
    grid.fig.suptitle("Sensores principales en registros normales y anomalos", y=1.03)
    grid.set_axis_labels("LOF anomaly", "valor")
    plt.tight_layout()
    grid.savefig(FIGURES_DIR / "fase4_sensores_anomalias.png", dpi=160)
    plt.close()

    coords, explained = pca_two_components(X_scaled)
    pca_df = pd.DataFrame(
        {
            "PC1": coords[:, 0],
            "PC2": coords[:, 1],
            "lof_anomaly": df["lof_anomaly"],
            "fail": df[TARGET],
        }
    )
    plt.figure(figsize=(9, 6))
    sns.scatterplot(
        data=pca_df,
        x="PC1",
        y="PC2",
        hue="lof_anomaly",
        style="fail",
        palette={0: "#4C78A8", 1: "#E45756"},
        alpha=0.8,
    )
    plt.title("Visualizacion PCA de anomalias y fallos")
    plt.xlabel(f"PC1 ({explained[0] * 100:.1f}% var.)")
    plt.ylabel(f"PC2 ({explained[1] * 100:.1f}% var.)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase4_pca_anomalias.png", dpi=160)
    plt.close()


def build_detection_report(summary: pd.DataFrame, scaling_params: pd.DataFrame) -> str:
    return f"""# Fase 4. Deteccion de anomalias

## 1. Objetivo

Esta fase incorpora tecnicas no supervisadas de deteccion de anomalias para identificar comportamientos atipicos en los sensores industriales. La variable `fail` no se utiliza para entrenar los detectores; se reserva para evaluar posteriormente si las anomalias detectadas coinciden con fallos.

## 2. Dataset utilizado

Se utiliza `data/processed/data_features.csv`, generado en la Fase 3. Este dataset contiene variables originales, transformaciones y nuevas caracteristicas basadas en conocimiento del dominio.

## 3. Variables utilizadas para detectar anomalias

{format_table(pd.DataFrame({"variable": FEATURES_FOR_ANOMALY}), include_index=False)}

## 4. Tecnicas aplicadas

Se aplican dos tecnicas:

- `Local Outlier Factor`: tecnica principal. Detecta observaciones con baja densidad local respecto a sus vecinos.
- `Distancia robusta`: tecnica secundaria de contraste basada en mediana y desviacion absoluta mediana.

En ambos casos se usa una contaminacion esperada del {CONTAMINATION * 100:.0f}%, es decir, se permite que aproximadamente ese porcentaje de registros sea marcado como anomalo.

## 5. Escalado previo

Las variables se estandarizan antes de entrenar los detectores porque tienen escalas diferentes.

Parametros guardados en `outputs/reports/fase4/fase4_scaling_params.csv`.

{format_table(scaling_params, include_index=False)}

## 6. Resumen de anomalias detectadas

{format_table(summary, include_index=False)}

## 7. Archivos generados

- `data/processed/data_anomalias.csv`
- `outputs/reports/fase4/fase4_scaling_params.csv`
- `outputs/reports/fase4/fase4_resumen_anomalias.csv`
- `outputs/figures/fase4/fase4_anomalias_vs_fail.png`
- `outputs/figures/fase4/fase4_score_anomalia_por_fail.png`
- `outputs/figures/fase4/fase4_sensores_anomalias.png`
- `outputs/figures/fase4/fase4_pca_anomalias.png`
"""


def build_evaluation_report(
    summary: pd.DataFrame,
    crosstab: pd.DataFrame,
    sensor_profile: pd.DataFrame,
) -> str:
    lof_row = summary[summary["metodo"] == "Local Outlier Factor"].iloc[0]
    consensus_row = summary[summary["metodo"] == "Consenso LOF + distancia robusta"].iloc[0]
    normal_fail_rate = lof_row["fallos_en_normales_pct"]
    anomaly_fail_rate = lof_row["fallos_en_anomalias_pct"]
    rate_diff = anomaly_fail_rate - normal_fail_rate

    return f"""# Fase 4. Evaluacion de anomalias y relacion con fallos

## 1. Relacion entre anomalias y `fail`

La tecnica principal utilizada para la interpretacion es `Local Outlier Factor`.

Tabla de contingencia entre anomalia y `fail`:

{format_table(crosstab)}

Con `Local Outlier Factor`, la tasa de fallo en registros normales es {normal_fail_rate:.2f}%, mientras que la tasa de fallo en registros anomalos es {anomaly_fail_rate:.2f}%.

La diferencia es de {rate_diff:.2f} puntos porcentuales.

Cuando se consideran solo las anomalias detectadas simultaneamente por LOF y distancia robusta, la tasa de fallo asciende a {consensus_row['fallos_en_anomalias_pct']:.2f}%. Este grupo es mas pequeno, pero concentra una proporcion mayor de fallos.

Grafico generado: `outputs/figures/fase4/fase4_anomalias_vs_fail.png`.

## 2. Score de anomalia segun fallo

El score de anomalia permite analizar si los registros con fallo tienden a comportarse de forma mas atipica.

Grafico generado: `outputs/figures/fase4/fase4_score_anomalia_por_fail.png`.

## 3. Perfil medio de los registros anomalos

La siguiente tabla compara las medias de sensores y variables derivadas entre registros normales y anomalos segun `Local Outlier Factor`.

{format_table(sensor_profile)}

Grafico generado: `outputs/figures/fase4/fase4_sensores_anomalias.png`.

## 4. Visualizacion PCA

La proyeccion PCA permite visualizar en dos dimensiones si las anomalias detectadas se separan del comportamiento mayoritario y si coinciden con registros etiquetados como fallo.

Grafico generado: `outputs/figures/fase4/fase4_pca_anomalias.png`.

## 5. Conclusion industrial

Las anomalias detectadas por `Local Outlier Factor` presentan una tasa de fallo superior a la de los registros normales. La relacion observada es moderada, no absoluta: no todas las anomalias son fallos y no todos los fallos aparecen como anomalias.

Desde una perspectiva industrial, esto sigue siendo util porque la deteccion de anomalias puede funcionar como una capa complementaria al modelo predictivo: permite senalar estados no habituales de la maquina aunque no se utilice directamente la etiqueta `fail` durante el entrenamiento.

No debe interpretarse como sustituto del modelo supervisado de prediccion de fallos, sino como un mecanismo adicional de alerta temprana y monitorizacion.
"""


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA_PATH)
    result, scaling_params, X_scaled = detect_anomalies(df)
    summary, crosstab, sensor_profile = build_summary_tables(result)

    create_figures(result, X_scaled)

    result.to_csv(PROCESSED_DIR / "data_anomalias.csv", index=False)
    scaling_params.to_csv(REPORTS_DIR / "fase4_scaling_params.csv", index=False)
    summary.to_csv(REPORTS_DIR / "fase4_resumen_anomalias.csv", index=False)
    crosstab.to_csv(REPORTS_DIR / "fase4_tabla_anomalias_fail.csv")
    sensor_profile.to_csv(REPORTS_DIR / "fase4_perfil_sensores_anomalias.csv")

    detection_report = build_detection_report(summary, scaling_params)
    evaluation_report = build_evaluation_report(summary, crosstab, sensor_profile)
    (REPORTS_DIR / "fase4_deteccion_anomalias.md").write_text(detection_report, encoding="utf-8")
    (REPORTS_DIR / "fase4_evaluacion_anomalias.md").write_text(evaluation_report, encoding="utf-8")

    print(f"Dataset con anomalias: {result.shape[0]} filas, {result.shape[1]} columnas")
    print(f"Informes generados en: {REPORTS_DIR}")
    print(f"Graficos generados en: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
