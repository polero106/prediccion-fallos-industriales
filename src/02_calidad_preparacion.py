"""Fase 2: evaluacion de calidad y preparacion de datos."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "data.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "outputs" / "figures" / "fase2"
REPORTS_DIR = ROOT / "outputs" / "reports" / "fase2"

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


def calculate_outliers_iqr(df: pd.DataFrame) -> pd.DataFrame:
    feature_cols = [col for col in df.select_dtypes(include="number").columns if col != TARGET]
    rows = []

    for col in feature_cols:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        lower_count = int((df[col] < lower).sum())
        upper_count = int((df[col] > upper).sum())
        total_count = lower_count + upper_count
        rows.append(
            {
                "variable": col,
                "q1": q1,
                "q3": q3,
                "iqr": iqr,
                "limite_inferior": lower,
                "limite_superior": upper,
                "outliers_inferiores": lower_count,
                "outliers_superiores": upper_count,
                "outliers_total": total_count,
                "outliers_pct": total_count / len(df) * 100,
            }
        )

    return pd.DataFrame(rows).sort_values("outliers_total", ascending=False)


def create_quality_figures(df: pd.DataFrame, outliers: pd.DataFrame) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    missing = df.isna().sum().sort_values(ascending=False)
    plt.figure(figsize=(10, 5))
    sns.barplot(x=missing.index, y=missing.values, color="#4C78A8")
    plt.title("Valores nulos por variable")
    plt.xlabel("Variable")
    plt.ylabel("Numero de nulos")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase2_valores_nulos.png", dpi=160)
    plt.close()

    plt.figure(figsize=(10, 5))
    sns.barplot(data=outliers, x="variable", y="outliers_total", color="#E45756")
    plt.title("Valores atipicos por variable segun IQR")
    plt.xlabel("Variable")
    plt.ylabel("Numero de valores atipicos")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase2_outliers_iqr.png", dpi=160)
    plt.close()

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    sns.histplot(df["footfall"], bins=30, ax=axes[0], color="#4C78A8")
    axes[0].set_title("footfall original")
    axes[0].set_xlabel("footfall")
    sns.histplot(np.log1p(df["footfall"]), bins=30, ax=axes[1], color="#72B7B2")
    axes[1].set_title("log(1 + footfall)")
    axes[1].set_xlabel("log(1 + footfall)")
    plt.suptitle("Transformacion logaritmica de footfall")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase2_transformacion_footfall.png", dpi=160)
    plt.close()


def prepare_datasets(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    duplicates = df[df.duplicated(keep=False)].copy()
    prepared = df.drop_duplicates().copy()
    prepared["footfall_log"] = np.log1p(prepared["footfall"])

    feature_cols = [col for col in prepared.columns if col != TARGET]
    scaled = prepared.copy()
    scaling_rows = []
    for col in feature_cols:
        mean = prepared[col].mean()
        std = prepared[col].std(ddof=0)
        if std == 0:
            scaled[col] = 0.0
        else:
            scaled[col] = (prepared[col] - mean) / std
        scaling_rows.append({"variable": col, "media": mean, "desviacion_tipica": std})

    scaling_params = pd.DataFrame(scaling_rows)
    return prepared, scaled, duplicates, scaling_params


def build_quality_report(
    df: pd.DataFrame,
    prepared: pd.DataFrame,
    duplicates: pd.DataFrame,
    outliers: pd.DataFrame,
) -> str:
    missing = pd.DataFrame(
        {
            "nulos": df.isna().sum(),
            "nulos_pct": df.isna().mean() * 100,
        }
    )
    dtypes = pd.DataFrame({"tipo": df.dtypes.astype(str), "valores_unicos": df.nunique()})
    ranges = pd.DataFrame(
        {
            "min": df.min(numeric_only=True),
            "max": df.max(numeric_only=True),
            "media": df.mean(numeric_only=True),
            "mediana": df.median(numeric_only=True),
        }
    )

    duplicate_text = "No se han encontrado duplicados exactos."
    if not duplicates.empty:
        duplicate_text = (
            f"Se han encontrado {int(df.duplicated().sum())} registros duplicados exactos. "
            "A continuacion se muestran las filas implicadas:"
            f"\n\n{format_table(duplicates.reset_index().rename(columns={'index': 'fila_original'}), include_index=False)}"
        )

    return f"""# Fase 2. Calidad de los datos

## 1. Resumen general

| Elemento | Valor |
|---|---:|
| Filas originales | {len(df)} |
| Columnas originales | {df.shape[1]} |
| Duplicados exactos detectados | {int(df.duplicated().sum())} |
| Filas tras eliminar duplicados exactos | {len(prepared)} |
| Total de valores nulos | {int(df.isna().sum().sum())} |

## 2. Valores nulos

{format_table(missing)}

Grafico generado: `outputs/figures/fase2/fase2_valores_nulos.png`.

## 3. Tipos de datos y cardinalidad

{format_table(dtypes)}

## 4. Registros duplicados

{duplicate_text}

## 5. Rangos de variables

{format_table(ranges)}

## 6. Valores atipicos segun IQR

Se ha aplicado el metodo del rango intercuartilico: valores por debajo de `Q1 - 1.5 * IQR` o por encima de `Q3 + 1.5 * IQR`.

{format_table(outliers, include_index=False)}

Grafico generado: `outputs/figures/fase2/fase2_outliers_iqr.png`.

## 7. Archivos generados

- `data/processed/data_preparado.csv`
- `data/processed/data_scaled.csv`
- `outputs/reports/fase2/fase2_outliers_iqr.csv`
- `outputs/reports/fase2/fase2_scaling_params.csv`
- `outputs/figures/fase2/fase2_valores_nulos.png`
- `outputs/figures/fase2/fase2_outliers_iqr.png`
- `outputs/figures/fase2/fase2_transformacion_footfall.png`
"""


def build_decisions_report(
    df: pd.DataFrame,
    prepared: pd.DataFrame,
    outliers: pd.DataFrame,
    scaling_params: pd.DataFrame,
) -> str:
    footfall_outliers = int(outliers.loc[outliers["variable"] == "footfall", "outliers_total"].iloc[0])
    total_duplicates = int(df.duplicated().sum())

    return f"""# Fase 2. Decisiones de preparacion de datos

## 1. Valores nulos

No se han detectado valores nulos en el dataset. Por tanto, no se aplica imputacion.

Justificacion tecnica: imputar valores cuando no existen nulos introduciria una transformacion innecesaria y podria alterar la distribucion original de los sensores.

## 2. Registros duplicados

Se ha detectado {total_duplicates} duplicado exacto. En el dataset preparado se elimina el duplicado, pasando de {len(df)} a {len(prepared)} filas.

Justificacion tecnica: un duplicado exacto en todas las columnas no aporta nueva informacion al modelo y puede sesgar ligeramente las distribuciones. Al ser un duplicado completo, se elimina en `data_preparado.csv`.

## 3. Valores atipicos

El metodo IQR detecta valores atipicos principalmente en `footfall`, con {footfall_outliers} registros marcados como atipicos. Tambien aparecen atipicos en `CS` y `Temperature`.

No se eliminan automaticamente los valores atipicos.

Justificacion tecnica: en datos industriales, un valor extremo puede representar una condicion real de operacion, un evento anomalo o una senal previa a un fallo. Eliminarlo sin analizarlo podria borrar informacion importante para deteccion de anomalias o prediccion de fallos.

## 4. Transformacion de variables

Se crea la variable `footfall_log = log(1 + footfall)`.

Justificacion tecnica: `footfall` tiene una distribucion muy asimetrica y valores extremos. La transformacion logaritmica reduce el efecto de esos extremos y facilita su uso en modelos sensibles a escala o distribuciones muy sesgadas. Se mantiene tambien `footfall` original para trazabilidad.

Grafico generado: `outputs/figures/fase2/fase2_transformacion_footfall.png`.

## 5. Tratamiento de `tempMode`

`tempMode` se mantiene como variable numerica discreta en esta fase.

Justificacion tecnica: representa un modo de funcionamiento termico y podria tratarse como categorica en fases de modelado. No se aplica one-hot encoding todavia para no fijar una decision de modelado antes de comparar algoritmos. Si se usan modelos lineales, sera recomendable evaluar codificacion categorica.

## 6. Escalado o normalizacion

Se genera una version escalada en `data/processed/data_scaled.csv`, aplicando estandarizacion tipo z-score a las variables explicativas y manteniendo `fail` sin escalar.

Justificacion tecnica: el escalado sera necesario para modelos sensibles a la escala, como regresion logistica, SVM, KNN o redes neuronales. En cambio, modelos basados en arboles, como Random Forest, no lo requieren de forma estricta. Por ello se conservan dos versiones:

- `data_preparado.csv`: version limpia y transformada, adecuada como base general.
- `data_scaled.csv`: version estandarizada para algoritmos sensibles a escala.

Parametros de escalado guardados en `outputs/reports/fase2/fase2_scaling_params.csv`.

## 7. Resultado final de la preparacion

La preparacion realizada es conservadora: elimina duplicados exactos, conserva posibles eventos extremos, incorpora una transformacion logaritmica para `footfall` y crea una version escalada para futuros modelos.

Esta estrategia mantiene la informacion industrial relevante y evita eliminar registros que podrian representar condiciones reales de fallo o funcionamiento anomalo.
"""


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA_PATH)
    outliers = calculate_outliers_iqr(df)
    prepared, scaled, duplicates, scaling_params = prepare_datasets(df)

    create_quality_figures(df, outliers)

    prepared.to_csv(PROCESSED_DIR / "data_preparado.csv", index=False)
    scaled.to_csv(PROCESSED_DIR / "data_scaled.csv", index=False)
    outliers.to_csv(REPORTS_DIR / "fase2_outliers_iqr.csv", index=False)
    scaling_params.to_csv(REPORTS_DIR / "fase2_scaling_params.csv", index=False)

    quality_report = build_quality_report(df, prepared, duplicates, outliers)
    decisions_report = build_decisions_report(df, prepared, outliers, scaling_params)

    (REPORTS_DIR / "fase2_calidad_datos.md").write_text(quality_report, encoding="utf-8")
    (REPORTS_DIR / "fase2_decisiones_preparacion.md").write_text(decisions_report, encoding="utf-8")

    print(f"Dataset original: {df.shape[0]} filas, {df.shape[1]} columnas")
    print(f"Dataset preparado: {prepared.shape[0]} filas, {prepared.shape[1]} columnas")
    print(f"Dataset escalado: {scaled.shape[0]} filas, {scaled.shape[1]} columnas")
    print(f"Informes generados en: {REPORTS_DIR}")
    print(f"Datos procesados generados en: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
