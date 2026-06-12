from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "outputs" / "reports"
MODEL_PATH = ROOT / "outputs" / "models" / "fase5" / "modelo_final.joblib"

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


st.set_page_config(
    page_title="Monitorizacion predictiva industrial",
    page_icon="",
    layout="wide",
)


@st.cache_data
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


@st.cache_resource
def load_model(path: Path):
    return joblib.load(path)


def add_risk_predictions(df: pd.DataFrame) -> pd.DataFrame:
    model = load_model(MODEL_PATH)
    scored = df.copy()
    scored["probabilidad_fallo"] = model.predict_proba(scored[RISK_COLUMNS])[:, 1]
    scored["riesgo"] = pd.cut(
        scored["probabilidad_fallo"],
        bins=[-0.01, 0.33, 0.66, 1.0],
        labels=["Bajo", "Medio", "Alto"],
    )
    return scored


def metric_card(label: str, value, help_text: str | None = None) -> None:
    st.metric(label=label, value=value, help=help_text)


def section_title(title: str) -> None:
    st.subheader(title)


features = load_csv(DATA_DIR / "data_features.csv")
anomalies = load_csv(DATA_DIR / "data_anomalias.csv")
metrics = load_csv(REPORTS_DIR / "fase5" / "fase5_metricas_modelos.csv")
feature_importance = load_csv(REPORTS_DIR / "fase6" / "fase6_feature_importance.csv")
permutation_importance = load_csv(REPORTS_DIR / "fase6" / "fase6_permutation_importance.csv")
risk_factors = load_csv(REPORTS_DIR / "fase6" / "fase6_factores_riesgo.csv")
scored = add_risk_predictions(anomalies)

st.title("Sistema inteligente de monitorizacion y prediccion de fallos")

st.sidebar.header("Filtros")
risk_filter = st.sidebar.multiselect(
    "Nivel de riesgo",
    options=["Bajo", "Medio", "Alto"],
    default=["Bajo", "Medio", "Alto"],
)
show_anomalies = st.sidebar.selectbox(
    "Tipo de registro",
    options=["Todos", "Normales", "Anomalos LOF"],
)
min_probability = st.sidebar.slider(
    "Probabilidad minima de fallo",
    min_value=0.0,
    max_value=1.0,
    value=0.0,
    step=0.05,
)

filtered = scored[scored["riesgo"].astype(str).isin(risk_filter)].copy()
filtered = filtered[filtered["probabilidad_fallo"] >= min_probability]
if show_anomalies == "Normales":
    filtered = filtered[filtered["lof_anomaly"] == 0]
elif show_anomalies == "Anomalos LOF":
    filtered = filtered[filtered["lof_anomaly"] == 1]

if filtered.empty:
    st.warning("No hay registros que cumplan los filtros seleccionados.")
    st.stop()

section_title("Resumen filtrado")
st.caption("Estos indicadores cambian segun los filtros laterales.")
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    metric_card("Registros", f"{len(filtered):,}".replace(",", "."))
with col2:
    metric_card("Fallos reales", int(filtered["fail"].sum()))
with col3:
    metric_card("Tasa de fallos", f"{filtered['fail'].mean() * 100:.1f}%")
with col4:
    metric_card("Anomalias LOF", int(filtered["lof_anomaly"].sum()))
with col5:
    metric_card("Riesgo alto", int((filtered["riesgo"] == "Alto").sum()))

st.divider()

tab_overview, tab_anomalies, tab_risk, tab_variables, tab_sensors, tab_model = st.tabs(
    [
        "Estado",
        "Anomalias",
        "Predicciones",
        "Variables",
        "Sensores",
        "Modelos",
    ]
)

with tab_overview:
    section_title("Indicadores del estado de las maquinas filtradas")
    c1, c2 = st.columns(2)
    with c1:
        fail_counts = filtered["fail"].value_counts().rename(index={0: "Sin fallo", 1: "Fallo"}).reset_index()
        fail_counts.columns = ["estado", "registros"]
        fig = px.bar(
            fail_counts,
            x="estado",
            y="registros",
            color="estado",
            title="Numero de fallos detectados",
        )
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        risk_counts = filtered["riesgo"].value_counts().reindex(["Bajo", "Medio", "Alto"]).fillna(0).reset_index()
        risk_counts.columns = ["riesgo", "registros"]
        fig = px.pie(
            risk_counts,
            names="riesgo",
            values="registros",
            title="Distribucion de niveles de riesgo",
            hole=0.35,
        )
        st.plotly_chart(fig, use_container_width=True)

    section_title("Registros filtrados")
    st.dataframe(
        filtered[
            [
                "probabilidad_fallo",
                "riesgo",
                "fail",
                "lof_anomaly",
                "VOC",
                "AQ",
                "USS",
                "Temperature",
                "risk_score",
            ]
        ].sort_values("probabilidad_fallo", ascending=False),
        use_container_width=True,
        height=320,
    )

with tab_anomalies:
    section_title("Distribucion de anomalias")
    c1, c2 = st.columns(2)
    with c1:
        anomaly_counts = (
            filtered["lof_anomaly"]
            .map({0: "Normal", 1: "Anomalo"})
            .value_counts()
            .reset_index()
        )
        anomaly_counts.columns = ["tipo", "registros"]
        fig = px.bar(
            anomaly_counts,
            x="tipo",
            y="registros",
            color="tipo",
            title="Registros normales y anomalos",
        )
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        anomaly_fail = (
            filtered.groupby("lof_anomaly")["fail"]
            .mean()
            .mul(100)
            .rename(index={0: "Normal", 1: "Anomalo"})
            .reset_index()
        )
        anomaly_fail.columns = ["tipo", "tasa_fallo"]
        fig = px.bar(
            anomaly_fail,
            x="tipo",
            y="tasa_fallo",
            color="tipo",
            title="Tasa de fallo en registros normales y anomalos",
        )
        fig.update_yaxes(title="Porcentaje de fail = 1")
        st.plotly_chart(fig, use_container_width=True)

    fig = px.scatter(
        filtered,
        x="environmental_mechanical_risk",
        y="air_risk_index",
        color="lof_anomaly",
        symbol="fail",
        hover_data=["probabilidad_fallo", "VOC", "AQ", "USS", "Temperature"],
        title="Anomalias frente a riesgo ambiental y mecanico",
    )
    st.plotly_chart(fig, use_container_width=True)

with tab_risk:
    section_title("Predicciones de riesgo")
    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(
            filtered,
            x="probabilidad_fallo",
            color="fail",
            nbins=30,
            title="Distribucion de probabilidades de fallo",
        )
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.box(
            filtered,
            x="riesgo",
            y="probabilidad_fallo",
            color="riesgo",
            category_orders={"riesgo": ["Bajo", "Medio", "Alto"]},
            title="Probabilidad de fallo por nivel de riesgo",
        )
        st.plotly_chart(fig, use_container_width=True)

    section_title("Top registros con mayor riesgo")
    top_risk = filtered.sort_values("probabilidad_fallo", ascending=False).head(25)
    st.dataframe(
        top_risk[
            [
                "probabilidad_fallo",
                "riesgo",
                "fail",
                "lof_anomaly",
                "VOC",
                "AQ",
                "USS",
                "Temperature",
                "air_risk_index",
                "risk_score",
            ]
        ],
        use_container_width=True,
        height=420,
    )

with tab_variables:
    section_title("Variables mas relevantes")
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(
            feature_importance.head(15),
            x="importancia",
            y="variable",
            orientation="h",
            title="Feature Importance",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.bar(
            permutation_importance.head(15),
            x="importancia_media",
            y="variable",
            orientation="h",
            title="Permutation Importance",
            error_x="importancia_std",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    section_title("Factores que incrementan el riesgo")
    fig = px.bar(
        risk_factors,
        x="variable",
        y="diferencia_altos_menos_bajos",
        title="Diferencia de tasa de fallo entre valores altos y bajos",
    )
    fig.update_yaxes(title="Puntos porcentuales")
    st.plotly_chart(fig, use_container_width=True)

with tab_sensors:
    section_title("Graficas de sensores y metricas relevantes")
    selected_sensor = st.selectbox(
        "Sensor o variable",
        ["VOC", "AQ", "USS", "Temperature", "IP", "RP", "air_risk_index", "risk_score"],
    )
    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(
            filtered,
            x="fail",
            y=selected_sensor,
            color="fail",
            title=f"{selected_sensor} segun fallo",
        )
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.box(
            filtered,
            x="riesgo",
            y=selected_sensor,
            color="riesgo",
            category_orders={"riesgo": ["Bajo", "Medio", "Alto"]},
            title=f"{selected_sensor} segun nivel de riesgo",
        )
        st.plotly_chart(fig, use_container_width=True)

    fig = px.scatter(
        filtered,
        x="VOC",
        y="AQ",
        color="probabilidad_fallo",
        size="risk_score",
        hover_data=["fail", "lof_anomaly", "USS", "Temperature"],
        title="Relacion VOC-AQ coloreada por probabilidad de fallo",
        color_continuous_scale="Reds",
    )
    st.plotly_chart(fig, use_container_width=True)

with tab_model:
    section_title("Metricas de modelos")
    fig = px.bar(
        metrics.melt(
            id_vars="modelo",
            value_vars=["accuracy", "precision_fail_1", "recall_fail_1", "f1_fail_1", "roc_auc"],
            var_name="metrica",
            value_name="valor",
        ),
        x="modelo",
        y="valor",
        color="metrica",
        barmode="group",
        title="Comparacion de modelos",
    )
    fig.update_yaxes(range=[0, 1.05])
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(metrics, use_container_width=True)

    st.info(
        "El modelo final utilizado es Random Forest. Se prioriza el recall de fail = 1 "
        "porque en mantenimiento predictivo es mas critico no detectar un fallo real "
        "que generar una alerta preventiva."
    )
