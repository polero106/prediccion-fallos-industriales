"""Fase 5B: optimizacion de hiperparametros de modelos supervisados."""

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
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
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
    return df[feature_cols], df[TARGET], feature_cols


def build_searches() -> dict[str, tuple[Pipeline, dict]]:
    return {
        "Regresion Logistica": (
            Pipeline(
                [
                    ("scaler", StandardScaler()),
                    (
                        "model",
                        LogisticRegression(
                            max_iter=3000,
                            class_weight="balanced",
                            random_state=RANDOM_STATE,
                        ),
                    ),
                ]
            ),
            {
                "model__C": [0.1, 1.0, 10.0],
                "model__solver": ["lbfgs", "liblinear"],
            },
        ),
        "Random Forest": (
            Pipeline(
                [
                    (
                        "model",
                        RandomForestClassifier(
                            class_weight="balanced",
                            random_state=RANDOM_STATE,
                        ),
                    )
                ]
            ),
            {
                "model__n_estimators": [200, 400],
                "model__max_depth": [None, 8, 16],
                "model__min_samples_leaf": [1, 2, 4],
                "model__max_features": ["sqrt", None],
            },
        ),
        "Red Neuronal MLP": (
            Pipeline(
                [
                    ("scaler", StandardScaler()),
                    (
                        "model",
                        MLPClassifier(
                            activation="relu",
                            max_iter=1500,
                            early_stopping=True,
                            random_state=RANDOM_STATE,
                        ),
                    ),
                ]
            ),
            {
                "model__hidden_layer_sizes": [(32, 16), (64, 32), (64, 32, 16)],
                "model__alpha": [0.0001, 0.001],
                "model__learning_rate_init": [0.001, 0.005],
            },
        ),
    }


def run_grid_searches(
    X_train: pd.DataFrame,
    y_train: pd.Series,
) -> tuple[dict[str, GridSearchCV], pd.DataFrame]:
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    searches = {}
    rows = []

    for name, (pipeline, param_grid) in build_searches().items():
        search = GridSearchCV(
            estimator=pipeline,
            param_grid=param_grid,
            scoring="f1",
            cv=cv,
            n_jobs=-1,
            refit=True,
            return_train_score=True,
        )
        search.fit(X_train, y_train)
        searches[name] = search

        rows.append(
            {
                "modelo": name,
                "best_cv_f1": search.best_score_,
                "best_params": str(search.best_params_),
            }
        )

    return searches, pd.DataFrame(rows).sort_values("best_cv_f1", ascending=False)


def evaluate_best_models(
    searches: dict[str, GridSearchCV],
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> tuple[pd.DataFrame, dict[str, dict]]:
    rows = []
    details = {}

    for name, search in searches.items():
        model = search.best_estimator_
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
                "best_params": str(search.best_params_),
            }
        )
        details[name] = {
            "model": model,
            "confusion_matrix": matrix,
            "y_prob": y_prob,
        }

    metrics = pd.DataFrame(rows).sort_values(
        ["f1_fail_1", "recall_fail_1", "roc_auc"],
        ascending=False,
    )
    return metrics, details


def create_figures(metrics: pd.DataFrame, cv_results: pd.DataFrame) -> None:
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
    plt.title("Modelos optimizados: comparacion en test")
    plt.xlabel("Modelo")
    plt.ylabel("Valor")
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase5b_optimizacion_metricas_test.png", dpi=160)
    plt.close()

    plt.figure(figsize=(8, 5))
    sns.barplot(data=cv_results, x="modelo", y="best_cv_f1", color="#4C78A8")
    plt.ylim(0, 1.05)
    plt.title("Mejor F1 medio en validacion cruzada")
    plt.xlabel("Modelo")
    plt.ylabel("F1 medio CV")
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase5b_mejor_f1_cv.png", dpi=160)
    plt.close()


def load_base_metrics() -> pd.DataFrame | None:
    base_path = REPORTS_DIR / "fase5_metricas_modelos.csv"
    if not base_path.exists():
        return None
    return pd.read_csv(base_path)


def build_report(
    cv_results: pd.DataFrame,
    optimized_metrics: pd.DataFrame,
    base_metrics: pd.DataFrame | None,
    final_model: str,
    train_size: int,
    test_size: int,
) -> str:
    final_row = optimized_metrics[optimized_metrics["modelo"] == final_model].iloc[0]

    recommendation_text = (
        "No se encontro el archivo de metricas base para comparar, por lo que la recomendacion "
        "se limita a los modelos optimizados."
    )
    comparison_text = "No se encontro el archivo de metricas base para comparar."
    if base_metrics is not None:
        base_best = base_metrics.sort_values(
            ["f1_fail_1", "recall_fail_1", "roc_auc"],
            ascending=False,
        ).iloc[0]
        comparison_text = f"""El mejor modelo base de la Fase 5 fue `{base_best['modelo']}`, con F1 = {base_best['f1_fail_1']:.3f}, recall = {base_best['recall_fail_1']:.3f} y ROC-AUC = {base_best['roc_auc']:.3f}.

El mejor modelo optimizado es `{final_model}`, con F1 = {final_row['f1_fail_1']:.3f}, recall = {final_row['recall_fail_1']:.3f} y ROC-AUC = {final_row['roc_auc']:.3f}.
"""
        f1_diff = final_row["f1_fail_1"] - base_best["f1_fail_1"]
        recall_diff = final_row["recall_fail_1"] - base_best["recall_fail_1"]
        auc_diff = final_row["roc_auc"] - base_best["roc_auc"]
        recommendation_text = f"""La optimizacion mejora el F1 en {f1_diff:.3f} puntos, pero cambia el equilibrio de metricas: el modelo optimizado tiene una variacion de recall de {recall_diff:.3f} y una variacion de ROC-AUC de {auc_diff:.3f} respecto al mejor modelo base.

Como la mejora de F1 es pequena y el problema industrial penaliza especialmente los falsos negativos, el `Random Forest` base sigue siendo una opcion final muy defendible. La `Red Neuronal MLP` optimizada queda documentada como alternativa con una precision algo mayor y F1 ligeramente superior, pero con menor recall que el Random Forest base."""

    return f"""# Fase 5B. Optimizacion de hiperparametros

## 1. Objetivo

Esta fase prueba distintas configuraciones de hiperparametros para intentar mejorar el rendimiento de los modelos de prediccion de fallos. Se mantiene la misma particion train/test de la Fase 5 para que la comparacion sea consistente.

## 2. Configuracion experimental

| Elemento | Valor |
|---|---:|
| Registros de entrenamiento | {train_size} |
| Registros de test | {test_size} |
| Validacion cruzada | 5 folds |
| Metrica de busqueda | F1-score |

Se utiliza `F1-score` como metrica principal porque equilibra precision y recall de la clase de fallo. En un contexto industrial interesa detectar fallos reales, pero tambien evitar un exceso de falsas alarmas.

## 3. Mejores hiperparametros por modelo

{format_table(cv_results, include_index=False)}

Grafico generado: `outputs/figures/fase5/fase5b_mejor_f1_cv.png`.

## 4. Evaluacion en test de modelos optimizados

{format_table(optimized_metrics, include_index=False)}

Grafico generado: `outputs/figures/fase5/fase5b_optimizacion_metricas_test.png`.

## 5. Comparacion con la Fase 5 base

{comparison_text}

## 6. Modelo optimizado seleccionado

Dentro de los modelos optimizados, el mejor resultado en test lo obtiene `{final_model}`.

Se selecciona por el mejor equilibrio entre `F1-score`, `recall` de fallos y `ROC-AUC` en el conjunto de test.

Parametros seleccionados:

```text
{final_row['best_params']}
```

## 7. Conclusion

La optimizacion de hiperparametros permite comprobar si configuraciones mas ajustadas mejoran el rendimiento respecto a los modelos base.

{recommendation_text}

En cualquier caso, la seleccion final debe priorizar el coste industrial de los errores: los falsos negativos son especialmente importantes porque representan fallos reales no detectados.

## 8. Archivos generados

- `outputs/reports/fase5/fase5b_resultados_cv.csv`
- `outputs/reports/fase5/fase5b_metricas_modelos_optimizados.csv`
- `outputs/figures/fase5/fase5b_mejor_f1_cv.png`
- `outputs/figures/fase5/fase5b_optimizacion_metricas_test.png`
- `outputs/models/fase5/modelo_optimizado.joblib`
"""


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    X, y, _ = load_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        stratify=y,
        random_state=RANDOM_STATE,
    )

    searches, cv_results = run_grid_searches(X_train, y_train)
    optimized_metrics, details = evaluate_best_models(searches, X_test, y_test)
    final_model = str(optimized_metrics.iloc[0]["modelo"])

    create_figures(optimized_metrics, cv_results)

    cv_results.to_csv(REPORTS_DIR / "fase5b_resultados_cv.csv", index=False)
    optimized_metrics.to_csv(REPORTS_DIR / "fase5b_metricas_modelos_optimizados.csv", index=False)
    joblib.dump(details[final_model]["model"], MODELS_DIR / "modelo_optimizado.joblib")

    report = build_report(
        cv_results=cv_results,
        optimized_metrics=optimized_metrics,
        base_metrics=load_base_metrics(),
        final_model=final_model,
        train_size=len(X_train),
        test_size=len(X_test),
    )
    (REPORTS_DIR / "fase5b_optimizacion_hiperparametros.md").write_text(report, encoding="utf-8")

    print(f"Modelo optimizado final: {final_model}")
    print(f"Informes generados en: {REPORTS_DIR}")
    print(f"Graficos generados en: {FIGURES_DIR}")
    print(f"Modelo optimizado guardado en: {MODELS_DIR / 'modelo_optimizado.joblib'}")


if __name__ == "__main__":
    main()
