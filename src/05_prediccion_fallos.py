"""Fase 5: prediccion supervisada de fallos."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "data_features.csv"
FIGURES_DIR = ROOT / "outputs" / "figures" / "fase5"
REPORTS_DIR = ROOT / "outputs" / "reports" / "fase5"
MODELS_DIR = ROOT / "outputs" / "models" / "fase5"

TARGET = "fail"
RANDOM_STATE = 42
TEST_SIZE = 0.25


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


def load_data() -> tuple[pd.DataFrame, pd.Series, list[str]]:
    df = pd.read_csv(DATA_PATH)
    feature_cols = [
        col
        for col in df.select_dtypes(include="number").columns
        if col != TARGET
    ]
    X = df[feature_cols]
    y = df[TARGET]
    return X, y, feature_cols


def build_models() -> dict[str, Pipeline]:
    return {
        "Regresion Logistica": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    LogisticRegression(
                        max_iter=2000,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
        "Random Forest": Pipeline(
            [
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=400,
                        max_depth=None,
                        min_samples_leaf=2,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                )
            ]
        ),
        "Red Neuronal MLP": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    MLPClassifier(
                        hidden_layer_sizes=(32, 16),
                        activation="relu",
                        alpha=0.001,
                        max_iter=2000,
                        early_stopping=True,
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
    }


def evaluate_models(
    models: dict[str, Pipeline],
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
) -> tuple[pd.DataFrame, dict[str, dict]]:
    rows = []
    details = {}

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]

        matrix = confusion_matrix(y_test, y_pred)
        rows.append(
            {
                "modelo": name,
                "accuracy": accuracy_score(y_test, y_pred),
                "precision_fail_1": precision_score(y_test, y_pred, zero_division=0),
                "recall_fail_1": recall_score(y_test, y_pred, zero_division=0),
                "f1_fail_1": f1_score(y_test, y_pred, zero_division=0),
                "roc_auc": roc_auc_score(y_test, y_prob),
                "tn": matrix[0, 0],
                "fp": matrix[0, 1],
                "fn": matrix[1, 0],
                "tp": matrix[1, 1],
            }
        )
        details[name] = {
            "model": model,
            "y_pred": y_pred,
            "y_prob": y_prob,
            "confusion_matrix": matrix,
        }

    metrics = pd.DataFrame(rows).sort_values(
        ["f1_fail_1", "recall_fail_1", "roc_auc"],
        ascending=False,
    )
    return metrics, details


def select_final_model(metrics: pd.DataFrame) -> str:
    return str(metrics.iloc[0]["modelo"])


def create_figures(
    metrics: pd.DataFrame,
    details: dict[str, dict],
    y_test: pd.Series,
    feature_cols: list[str],
) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    metric_plot = metrics.melt(
        id_vars="modelo",
        value_vars=["accuracy", "precision_fail_1", "recall_fail_1", "f1_fail_1", "roc_auc"],
        var_name="metrica",
        value_name="valor",
    )
    plt.figure(figsize=(12, 6))
    sns.barplot(data=metric_plot, x="modelo", y="valor", hue="metrica")
    plt.ylim(0, 1.05)
    plt.title("Comparacion de modelos de prediccion de fallos")
    plt.xlabel("Modelo")
    plt.ylabel("Valor")
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase5_comparacion_metricas.png", dpi=160)
    plt.close()

    for name, item in details.items():
        plt.figure(figsize=(5, 4))
        sns.heatmap(
            item["confusion_matrix"],
            annot=True,
            fmt="d",
            cmap="Blues",
            xticklabels=["Pred 0", "Pred 1"],
            yticklabels=["Real 0", "Real 1"],
        )
        plt.title(f"Matriz de confusion - {name}")
        plt.tight_layout()
        safe_name = name.lower().replace(" ", "_")
        plt.savefig(FIGURES_DIR / f"fase5_matriz_confusion_{safe_name}.png", dpi=160)
        plt.close()

    plt.figure(figsize=(7, 6))
    for name, item in details.items():
        fpr, tpr, _ = roc_curve(y_test, item["y_prob"])
        auc = roc_auc_score(y_test, item["y_prob"])
        plt.plot(fpr, tpr, label=f"{name} (AUC={auc:.3f})")
    plt.plot([0, 1], [0, 1], linestyle="--", color="gray")
    plt.title("Curvas ROC")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase5_curvas_roc.png", dpi=160)
    plt.close()

    rf_model = details["Random Forest"]["model"].named_steps["model"]
    importances = (
        pd.DataFrame({"variable": feature_cols, "importancia": rf_model.feature_importances_})
        .sort_values("importancia", ascending=False)
        .head(15)
    )
    plt.figure(figsize=(10, 6))
    sns.barplot(data=importances, x="importancia", y="variable", color="#4C78A8")
    plt.title("Importancia de variables - Random Forest")
    plt.xlabel("Importancia")
    plt.ylabel("Variable")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase5_importancia_variables_rf.png", dpi=160)
    plt.close()


def extract_random_forest_importance(model: Pipeline, feature_cols: list[str]) -> pd.DataFrame:
    rf = model.named_steps["model"]
    return (
        pd.DataFrame({"variable": feature_cols, "importancia": rf.feature_importances_})
        .sort_values("importancia", ascending=False)
    )


def build_report(
    metrics: pd.DataFrame,
    final_model: str,
    feature_cols: list[str],
    train_size: int,
    test_size: int,
) -> str:
    final_row = metrics[metrics["modelo"] == final_model].iloc[0]
    return f"""# Fase 5. Prediccion de fallos

## 1. Objetivo

Esta fase construye un sistema supervisado capaz de predecir la probabilidad de fallo de una maquina. A diferencia de la deteccion de anomalias, aqui si se utiliza la variable objetivo `fail` durante el entrenamiento.

## 2. Dataset utilizado

Se utiliza `data/processed/data_features.csv`, que contiene las variables originales y las caracteristicas creadas en la Fase 3.

| Elemento | Valor |
|---|---:|
| Registros de entrenamiento | {train_size} |
| Registros de test | {test_size} |
| Variables explicativas | {len(feature_cols)} |

La particion train/test se realiza de forma estratificada para mantener una proporcion similar de fallos en ambos conjuntos.

## 3. Modelos comparados

Se comparan tres modelos:

- `Regresion Logistica`: modelo base interpretable, adecuado para comprobar relaciones lineales.
- `Random Forest`: modelo no lineal robusto para datos tabulares, capaz de capturar interacciones entre sensores.
- `Red Neuronal MLP`: modelo flexible que permite capturar patrones no lineales.

## 4. Metricas utilizadas

Se utilizan `accuracy`, `precision`, `recall`, `F1-score` y `ROC-AUC`.

En este problema se presta especial atencion al `recall` de la clase `fail = 1`, porque no detectar un fallo puede implicar paradas no planificadas, costes de reparacion y perdida de produccion.

## 5. Resultados

{format_table(metrics, include_index=False)}

Graficos generados:

- `outputs/figures/fase5/fase5_comparacion_metricas.png`
- `outputs/figures/fase5/fase5_curvas_roc.png`
- `outputs/figures/fase5/fase5_matriz_confusion_regresion_logistica.png`
- `outputs/figures/fase5/fase5_matriz_confusion_random_forest.png`
- `outputs/figures/fase5/fase5_matriz_confusion_red_neuronal_mlp.png`

## 6. Modelo final seleccionado

El modelo seleccionado es `{final_model}`.

Se selecciona porque obtiene el mejor equilibrio entre `F1-score`, `recall` de la clase de fallo y `ROC-AUC`. En concreto, obtiene:

- `recall_fail_1`: {final_row['recall_fail_1']:.3f}
- `f1_fail_1`: {final_row['f1_fail_1']:.3f}
- `roc_auc`: {final_row['roc_auc']:.3f}

## 7. Interpretacion industrial

El modelo final permite estimar la probabilidad de fallo de la maquina a partir de lecturas de sensores y variables derivadas. Esta probabilidad puede utilizarse como indicador de riesgo para priorizar inspecciones, planificar mantenimiento preventivo y reducir paradas no planificadas.

La prediccion no debe interpretarse como una certeza absoluta, sino como una ayuda a la decision. En un entorno industrial, los casos con alta probabilidad de fallo deberian revisarse antes de que se produzca una averia real.

## 8. Archivos generados

- `outputs/reports/fase5/fase5_metricas_modelos.csv`
- `outputs/reports/fase5/fase5_importancia_variables_rf.csv`
- `outputs/models/fase5/modelo_final.joblib`
"""


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    X, y, feature_cols = load_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        stratify=y,
        random_state=RANDOM_STATE,
    )

    models = build_models()
    metrics, details = evaluate_models(models, X_train, X_test, y_train, y_test)
    final_model = select_final_model(metrics)
    rf_importance = extract_random_forest_importance(details["Random Forest"]["model"], feature_cols)

    create_figures(metrics, details, y_test, feature_cols)

    metrics.to_csv(REPORTS_DIR / "fase5_metricas_modelos.csv", index=False)
    rf_importance.to_csv(REPORTS_DIR / "fase5_importancia_variables_rf.csv", index=False)
    joblib.dump(details[final_model]["model"], MODELS_DIR / "modelo_final.joblib")

    report = build_report(metrics, final_model, feature_cols, len(X_train), len(X_test))
    (REPORTS_DIR / "fase5_prediccion_fallos.md").write_text(report, encoding="utf-8")

    print(f"Modelo final: {final_model}")
    print(f"Metricas generadas en: {REPORTS_DIR}")
    print(f"Graficos generados en: {FIGURES_DIR}")
    print(f"Modelo guardado en: {MODELS_DIR / 'modelo_final.joblib'}")


if __name__ == "__main__":
    main()
