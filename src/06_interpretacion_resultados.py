"""Fase 6: interpretacion de resultados del modelo final."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "data_features.csv"
MODEL_PATH = ROOT / "outputs" / "models" / "fase5" / "modelo_final.joblib"
FIGURES_DIR = ROOT / "outputs" / "figures" / "fase6"
REPORTS_DIR = ROOT / "outputs" / "reports" / "fase6"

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


def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, list[str], pd.DataFrame]:
    df = pd.read_csv(DATA_PATH)
    feature_cols = [
        col
        for col in df.select_dtypes(include="number").columns
        if col != TARGET
    ]
    X = df[feature_cols]
    y = df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        stratify=y,
        random_state=RANDOM_STATE,
    )
    return X_train, X_test, y_train, y_test, feature_cols, df


def get_final_estimator(model):
    if hasattr(model, "named_steps"):
        return model.named_steps["model"]
    return model


def calculate_feature_importance(model, feature_cols: list[str]) -> pd.DataFrame:
    estimator = get_final_estimator(model)
    if not hasattr(estimator, "feature_importances_"):
        return pd.DataFrame(columns=["variable", "importancia"])

    return (
        pd.DataFrame(
            {
                "variable": feature_cols,
                "importancia": estimator.feature_importances_,
            }
        )
        .sort_values("importancia", ascending=False)
        .reset_index(drop=True)
    )


def calculate_permutation_importance(model, X_test: pd.DataFrame, y_test: pd.Series) -> pd.DataFrame:
    result = permutation_importance(
        model,
        X_test,
        y_test,
        n_repeats=25,
        random_state=RANDOM_STATE,
        scoring="roc_auc",
        n_jobs=-1,
    )
    return (
        pd.DataFrame(
            {
                "variable": X_test.columns,
                "importancia_media": result.importances_mean,
                "importancia_std": result.importances_std,
            }
        )
        .sort_values("importancia_media", ascending=False)
        .reset_index(drop=True)
    )


def calculate_risk_profiles(df: pd.DataFrame) -> pd.DataFrame:
    variables = [
        "VOC",
        "AQ",
        "USS",
        "Temperature",
        "air_risk_index",
        "environmental_mechanical_risk",
        "risk_score",
    ]
    rows = []
    for variable in variables:
        q25 = df[variable].quantile(0.25)
        q75 = df[variable].quantile(0.75)
        low = df[df[variable] <= q25]
        high = df[df[variable] >= q75]
        rows.append(
            {
                "variable": variable,
                "q25": q25,
                "q75": q75,
                "fallo_pct_valores_bajos": low[TARGET].mean() * 100,
                "fallo_pct_valores_altos": high[TARGET].mean() * 100,
                "diferencia_altos_menos_bajos": (high[TARGET].mean() - low[TARGET].mean()) * 100,
            }
        )
    return pd.DataFrame(rows).sort_values("diferencia_altos_menos_bajos", ascending=False)


def create_figures(
    feature_importance: pd.DataFrame,
    permutation: pd.DataFrame,
    risk_profiles: pd.DataFrame,
) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(10, 6))
    sns.barplot(data=feature_importance.head(15), x="importancia", y="variable", color="#4C78A8")
    plt.title("Feature Importance del modelo final")
    plt.xlabel("Importancia")
    plt.ylabel("Variable")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase6_feature_importance.png", dpi=160)
    plt.close()

    plt.figure(figsize=(10, 6))
    sns.barplot(data=permutation.head(15), x="importancia_media", y="variable", color="#72B7B2")
    plt.title("Permutation Importance del modelo final")
    plt.xlabel("Caida media de ROC-AUC al permutar")
    plt.ylabel("Variable")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase6_permutation_importance.png", dpi=160)
    plt.close()

    risk_plot = risk_profiles.melt(
        id_vars="variable",
        value_vars=["fallo_pct_valores_bajos", "fallo_pct_valores_altos"],
        var_name="grupo",
        value_name="tasa_fallo",
    )
    plt.figure(figsize=(12, 6))
    sns.barplot(data=risk_plot, x="variable", y="tasa_fallo", hue="grupo")
    plt.title("Tasa de fallo en valores bajos y altos")
    plt.xlabel("Variable")
    plt.ylabel("Porcentaje de fail = 1")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fase6_factores_riesgo.png", dpi=160)
    plt.close()


def build_report(
    model_name: str,
    auc: float,
    feature_importance: pd.DataFrame,
    permutation: pd.DataFrame,
    risk_profiles: pd.DataFrame,
) -> str:
    top_feature_importance = feature_importance.head(10)
    top_permutation = permutation.head(10)

    return f"""# Fase 6. Interpretacion de resultados

## 1. Objetivo

Esta fase interpreta los resultados del modelo final seleccionado en la Fase 5. El objetivo es entender que variables influyen mas en la prediccion, que sensores son mas relevantes, que factores incrementan el riesgo de fallo y que limitaciones presentan los modelos desarrollados.

## 2. Modelo interpretado

Se interpreta el modelo guardado en `outputs/models/fase5/modelo_final.joblib`.

| Elemento | Valor |
|---|---|
| Modelo | {model_name} |
| Metrica de referencia en test | ROC-AUC = {auc:.3f} |

## 3. Feature Importance

La importancia de variables del Random Forest mide cuanto contribuye cada variable a las divisiones de los arboles del modelo.

{format_table(top_feature_importance, include_index=False)}

Grafico generado: `outputs/figures/fase6/fase6_feature_importance.png`.

Interpretacion:

- Las variables relacionadas con `VOC`, `AQ` y los indices derivados de riesgo ambiental aparecen entre las mas influyentes.
- Esto confirma lo observado en fases anteriores: el fallo esta muy asociado a senales de deterioro ambiental y comportamiento anomalo de sensores.
- Las variables sinteticas creadas en la Fase 3 aportan valor porque resumen combinaciones de sensores relevantes.

## 4. Permutation Importance

La permutation importance mide cuanto empeora el rendimiento del modelo cuando se desordena una variable. Si al mezclar una variable baja mucho el rendimiento, esa variable es importante para la prediccion.

{format_table(top_permutation, include_index=False)}

Grafico generado: `outputs/figures/fase6/fase6_permutation_importance.png`.

Interpretacion:

- Esta tecnica complementa la feature importance porque evalua la importancia sobre el rendimiento real del modelo.
- Las variables con mayor importancia por permutacion son las que mas informacion aportan para separar fallos y funcionamiento normal.
- Si una variable aparece arriba tanto en feature importance como en permutation importance, su relevancia es mas robusta.

## 5. Sensores mas relevantes

Los sensores y variables mas relevantes son:

- `VOC`: relacionado con compuestos organicos volatiles; aparece como una de las senales mas fuertes.
- `AQ`: indice de calidad del aire; complementa a `VOC`.
- `USS`: sensor ultrasonico; su comportamiento inverso respecto al fallo aporta informacion mecanica o fisica.
- `Temperature`: aporta contexto termico, especialmente en combinacion con otros sensores.
- `air_risk_index`, `environmental_mechanical_risk` y `risk_score`: variables sinteticas que condensan senales industriales relevantes.

## 6. Factores que incrementan el riesgo de fallo

La siguiente tabla compara la tasa de fallo cuando cada variable esta en valores bajos y altos.

{format_table(risk_profiles, include_index=False)}

Grafico generado: `outputs/figures/fase6/fase6_factores_riesgo.png`.

Lectura industrial:

- Valores altos de `VOC`, `AQ`, `air_risk_index`, `environmental_mechanical_risk` y `risk_score` incrementan el riesgo de fallo.
- En `USS`, el patron debe interpretarse con cuidado: en fases previas se observo que valores mas bajos de `USS` se relacionaban con fallos. Por eso tambien se creo `ultrasonic_risk`, que transforma valores bajos de `USS` en mayor riesgo.
- La temperatura contribuye, pero su efecto parece mas claro cuando se combina con otras variables.

## 7. Uso de SHAP

SHAP es una tecnica muy potente para explicar predicciones individuales. En este proyecto no se ha aplicado porque no forma parte de las dependencias instaladas actualmente y la fase ya queda cubierta con `Feature Importance` y `Permutation Importance`.

Como mejora futura, SHAP permitiria explicar casos concretos, por ejemplo:

- por que una maquina concreta recibe alta probabilidad de fallo;
- que sensores empujan la prediccion hacia fallo;
- que variables reducen el riesgo estimado.

## 8. Limitaciones de los modelos

Los modelos desarrollados presentan varias limitaciones:

1. El dataset tiene un tamano limitado, por lo que los resultados deberian validarse con mas datos historicos.
2. La particion train/test es reproducible, pero una evaluacion en produccion requeriria datos futuros reales.
3. Algunas variables pueden estar correlacionadas entre si, por ejemplo `VOC`, `AQ` e indices derivados. Esto puede repartir o concentrar la importancia entre variables relacionadas.
4. El modelo predice probabilidad de fallo, no causa directa del fallo. La interpretacion debe apoyarse en conocimiento tecnico de la maquina.
5. Las variables sinteticas mejoran la capacidad predictiva, pero deben mantenerse explicables para que sean utiles en mantenimiento.
6. El modelo puede necesitar recalibracion si cambian las condiciones de operacion, sensores, entorno industrial o tipo de maquina.

## 9. Conclusion

La interpretacion confirma que los sensores ambientales y las variables sinteticas de riesgo son los elementos mas relevantes para predecir fallos. Los factores que mas incrementan el riesgo son niveles altos de `VOC`, peor calidad del aire, acumulacion de indicadores de riesgo y cambios asociados al sensor ultrasonico.

Desde una perspectiva industrial, el modelo puede utilizarse como apoyo a la toma de decisiones de mantenimiento, priorizando revisiones cuando se observen combinaciones de sensores asociadas a mayor probabilidad de fallo.

## 10. Archivos generados

- `outputs/reports/fase6/fase6_feature_importance.csv`
- `outputs/reports/fase6/fase6_permutation_importance.csv`
- `outputs/reports/fase6/fase6_factores_riesgo.csv`
- `outputs/figures/fase6/fase6_feature_importance.png`
- `outputs/figures/fase6/fase6_permutation_importance.png`
- `outputs/figures/fase6/fase6_factores_riesgo.png`
"""


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    X_train, X_test, y_train, y_test, feature_cols, df = load_data()
    model = joblib.load(MODEL_PATH)
    y_prob = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_prob)

    feature_importance = calculate_feature_importance(model, feature_cols)
    permutation = calculate_permutation_importance(model, X_test, y_test)
    risk_profiles = calculate_risk_profiles(df)

    create_figures(feature_importance, permutation, risk_profiles)

    feature_importance.to_csv(REPORTS_DIR / "fase6_feature_importance.csv", index=False)
    permutation.to_csv(REPORTS_DIR / "fase6_permutation_importance.csv", index=False)
    risk_profiles.to_csv(REPORTS_DIR / "fase6_factores_riesgo.csv", index=False)

    model_name = type(get_final_estimator(model)).__name__
    report = build_report(model_name, auc, feature_importance, permutation, risk_profiles)
    (REPORTS_DIR / "fase6_interpretacion_resultados.md").write_text(report, encoding="utf-8")

    print(f"Modelo interpretado: {model_name}")
    print(f"Informes generados en: {REPORTS_DIR}")
    print(f"Graficos generados en: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
