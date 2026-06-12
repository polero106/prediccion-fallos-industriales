"""Fase 1: generacion de tablas y graficos de analisis exploratorio."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "data.csv"
FIGURES_DIR = ROOT / "outputs" / "figures" / "fase1"
REPORTS_DIR = ROOT / "outputs" / "reports" / "fase1"


VARIABLE_DESCRIPTIONS = {
    "footfall": "Numero de personas u objetos que pasan cerca de la maquina",
    "tempMode": "Modo de funcionamiento termico",
    "AQ": "Indice de calidad del aire",
    "USS": "Sensor ultrasonico",
    "CS": "Sensor de corriente electrica",
    "VOC": "Nivel de compuestos organicos volatiles",
    "RP": "Posicion rotacional o RPM",
    "IP": "Presion de entrada",
    "Temperature": "Temperatura de operacion",
    "fail": "Indicador de fallo: 1 fallo, 0 funcionamiento correcto",
}


def save_distribution_plots(df: pd.DataFrame) -> None:
    sensor_cols = [col for col in df.columns if col != "fail"]
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    axes = df[sensor_cols].hist(figsize=(14, 10), bins=25, color="#4C78A8")
    for ax in axes.ravel():
        ax.set_title(ax.get_title(), fontsize=10)
    plt.suptitle("Distribucion de variables de sensores", fontsize=14)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase1_distribuciones_sensores.png", dpi=160)
    plt.close()

    plt.figure(figsize=(6, 4))
    sns.countplot(data=df, x="fail", hue="fail", palette=["#4C78A8", "#E45756"], legend=False)
    plt.title("Distribucion de la variable objetivo fail")
    plt.xlabel("fail")
    plt.ylabel("Numero de registros")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase1_distribucion_fail.png", dpi=160)
    plt.close()

    plt.figure(figsize=(12, 8))
    corr = df.corr(numeric_only=True)
    sns.heatmap(corr, annot=True, cmap="RdBu_r", center=0, fmt=".2f", linewidths=0.5)
    plt.title("Matriz de correlacion entre variables")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase1_matriz_correlacion.png", dpi=160)
    plt.close()

    important_cols = ["VOC", "AQ", "USS", "Temperature", "IP"]
    melted = df.melt(id_vars="fail", value_vars=important_cols, var_name="variable", value_name="valor")
    plt.figure(figsize=(12, 7))
    sns.boxplot(data=melted, x="variable", y="valor", hue="fail", palette=["#4C78A8", "#E45756"])
    plt.title("Comparacion de sensores segun existencia de fallo")
    plt.xlabel("Variable")
    plt.ylabel("Valor")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase1_sensores_por_fail.png", dpi=160)
    plt.close()

    footfall_plot = df.assign(footfall_log=np.log1p(df["footfall"]))
    plt.figure(figsize=(7, 5))
    sns.boxplot(
        data=footfall_plot,
        x="fail",
        y="footfall_log",
        hue="fail",
        palette=["#4C78A8", "#E45756"],
        legend=False,
    )
    plt.title("Distribucion de footfall segun existencia de fallo")
    plt.xlabel("fail")
    plt.ylabel("log(1 + footfall)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase1_footfall_por_fail_log.png", dpi=160)
    plt.close()

    facet_cols = ["VOC", "AQ", "USS", "Temperature", "IP", "RP", "CS", "tempMode"]
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    for ax, col in zip(axes.ravel(), facet_cols):
        sns.boxplot(data=df, x="fail", y=col, hue="fail", palette=["#4C78A8", "#E45756"], legend=False, ax=ax)
        ax.set_title(col)
        ax.set_xlabel("fail")
        ax.set_ylabel("valor")
    fig.suptitle("Sensores por clase de fallo con escala independiente", fontsize=14)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase1_sensores_por_fail_subplots.png", dpi=160)
    plt.close()


def top_sensor_correlations(df: pd.DataFrame) -> pd.DataFrame:
    sensor_cols = [col for col in df.columns if col != "fail"]
    corr = df[sensor_cols].corr(numeric_only=True)
    rows = []
    for i, col_a in enumerate(sensor_cols):
        for col_b in sensor_cols[i + 1 :]:
            rows.append({"variable_1": col_a, "variable_2": col_b, "correlacion": corr.loc[col_a, col_b]})
    return (
        pd.DataFrame(rows)
        .assign(abs_correlacion=lambda data: data["correlacion"].abs())
        .sort_values("abs_correlacion", ascending=False)
        .drop(columns="abs_correlacion")
    )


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


def build_report(df: pd.DataFrame) -> str:
    sensor_cols = [col for col in df.columns if col != "fail"]
    fail_counts = df["fail"].value_counts().sort_index()
    fail_pct = (df["fail"].value_counts(normalize=True).sort_index() * 100).round(2)
    target_corr = df.corr(numeric_only=True)["fail"].sort_values(ascending=False).to_frame("corr_con_fail")
    grouped_mean = df.groupby("fail")[sensor_cols].mean().T
    grouped_median = df.groupby("fail")[sensor_cols].median().T
    sensor_corr = top_sensor_correlations(df).head(12)

    report = f"""# Fase 1. Analisis exploratorio descriptivo

## 1. Informacion general del dataset

El dataset contiene {df.shape[0]} registros y {df.shape[1]} variables.

La variable objetivo es `fail`, donde `1` indica fallo y `0` funcionamiento correcto.

## 2. Variables disponibles

| Variable | Descripcion |
|---|---|
"""
    for variable, description in VARIABLE_DESCRIPTIONS.items():
        report += f"| `{variable}` | {description} |\n"

    report += f"""
## 3. Distribucion de las variables

Resumen estadistico de las variables numericas:

{format_table(df.describe().T)}

Grafico generado: `outputs/figures/fase1/fase1_distribuciones_sensores.png`.

## 4. Relaciones entre sensores

Correlaciones mas relevantes entre sensores:

{format_table(sensor_corr, include_index=False)}

## 5. Correlaciones con la variable objetivo

Correlacion de cada variable con `fail`:

{format_table(target_corr)}

Grafico generado: `outputs/figures/fase1/fase1_matriz_correlacion.png`.

## 6. Comportamiento de la variable objetivo `fail`

Distribucion de clases:

| Clase `fail` | Registros | Porcentaje |
|---|---:|---:|
| 0 - funcionamiento correcto | {fail_counts.get(0, 0)} | {fail_pct.get(0, 0):.2f}% |
| 1 - fallo | {fail_counts.get(1, 0)} | {fail_pct.get(1, 0):.2f}% |

Comparacion de medias por clase:

{format_table(grouped_mean, decimals=2)}

Comparacion de medianas por clase:

{format_table(grouped_median, decimals=2)}

Graficos generados:

- `outputs/figures/fase1/fase1_sensores_por_fail.png`
- `outputs/figures/fase1/fase1_footfall_por_fail_log.png`
- `outputs/figures/fase1/fase1_sensores_por_fail_subplots.png`

## 7. Distribucion de clases

El dataset tiene un {fail_pct.get(0, 0):.2f}% de registros sin fallo y un {fail_pct.get(1, 0):.2f}% con fallo.

Grafico generado: `outputs/figures/fase1/fase1_distribucion_fail.png`.

## 8. Archivos generados

- `outputs/figures/fase1/fase1_distribuciones_sensores.png`
- `outputs/figures/fase1/fase1_distribucion_fail.png`
- `outputs/figures/fase1/fase1_matriz_correlacion.png`
- `outputs/figures/fase1/fase1_sensores_por_fail.png`
- `outputs/figures/fase1/fase1_footfall_por_fail_log.png`
- `outputs/figures/fase1/fase1_sensores_por_fail_subplots.png`
"""
    return report


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_PATH)

    save_distribution_plots(df)
    report = build_report(df)
    report_path = REPORTS_DIR / "fase1_analisis_exploratorio.md"
    report_path.write_text(report, encoding="utf-8")

    print(f"Dataset: {df.shape[0]} filas, {df.shape[1]} columnas")
    print(f"Informe generado: {report_path}")
    print(f"Graficos generados en: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
