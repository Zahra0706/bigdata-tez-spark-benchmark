import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Big Data Benchmark",
    page_icon=str(
        Path(__file__).resolve().parent
        / "assets" / "favicon.png"
    ),
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "benchmark"

ASSETS = Path(__file__).resolve().parent / "assets"

css = (ASSETS / "style.css").read_text(encoding="utf-8")

st.markdown(
    f"<style>{css}</style>",
    unsafe_allow_html=True
)

ENGINE_LABELS = {
    "hive": "Hive / Tez",
    "spark": "Spark SQL",
    "pig": "Pig / MapReduce"
}

QUERY_LABELS = {
    "q1": "Q1 - Projection",
    "q2": "Q2 - Filtrage",
    "q3": "Q3 - Agrégation",
    "q4": "Q4 - Jointure"
}

VOLUME_LABELS = {
    "100k": "100K",
    "500k": "500K",
    "1m": "1M"
}

COLORS = {
    "Hive / Tez": "#0D9488",
    "Spark SQL": "#EA580C",
    "Pig / MapReduce": "#6366F1"
}

ENGINE_ORDER = list(ENGINE_LABELS.values())
QUERY_ORDER = list(QUERY_LABELS.values())
VOLUME_ORDER = list(VOLUME_LABELS.values())

ORDERS = {
    "Moteur": ENGINE_ORDER,
    "Traitement": QUERY_ORDER,
    "Volume": VOLUME_ORDER
}


# ==========================================
# DATA LOADING
# ==========================================

@st.cache_data
def load_data():

    summary = pd.read_csv(
        RESULTS / "summary.csv"
    )

    attempts = pd.read_csv(
        RESULTS / "measurements.csv"
    )

    report = json.loads(
        (RESULTS / "analysis_report.json").read_text(
            encoding="utf-8"
        )
    )

    valid_runs = attempts[
        (attempts["mode"] == "official")
        & (attempts["status"] == "SUCCESS")
        & (attempts["validation_status"] == "PASS")
    ].copy()

    excluded = attempts.loc[
        ~attempts.index.isin(valid_runs.index)
    ].copy()

    for frame in [summary, valid_runs]:

        frame["Moteur"] = frame["engine"].map(
            ENGINE_LABELS
        )

        frame["Traitement"] = frame["query"].map(
            QUERY_LABELS
        )

        frame["Volume"] = frame["volume"].map(
            VOLUME_LABELS
        )

    for frame in [summary, valid_runs]:

        frame["Volume"] = pd.Categorical(
            frame["Volume"],
            categories=VOLUME_ORDER,
            ordered=True
        )

        frame["Traitement"] = pd.Categorical(
            frame["Traitement"],
            categories=QUERY_ORDER,
            ordered=True
        )

        frame["Moteur"] = pd.Categorical(
            frame["Moteur"],
            categories=ENGINE_ORDER,
            ordered=True
        )

    summary = summary.sort_values(
        ["Volume", "Traitement", "Moteur"]
    ).reset_index(drop=True)

    return summary, valid_runs, excluded, report


try:

    summary, runs, excluded, report = load_data()

except (FileNotFoundError, ValueError, KeyError) as error:

    st.error(f"Impossible de charger les résultats : {error}")
    st.stop()


# ==========================================
# DATA INTEGRITY
# ==========================================

if (
    len(runs) != 108
    or len(summary) != 36
    or not report.get("valid")
    or runs.duplicated(
        ["engine", "query", "volume", "repetition"]
    ).any()
    or summary.duplicated(
        ["engine", "query", "volume"]
    ).any()
):

    st.error(
        "Les fichiers du benchmark sont incomplets "
        "ou contiennent des doublons."
    )

    st.stop()


# ==========================================
# SIDEBAR FILTERS
# ==========================================

with st.sidebar:

    st.title("Big Data Analytics")

    st.divider()

    st.header("Filtres")

    engines = st.multiselect(
        "Moteurs",
        ENGINE_ORDER,
        default=ENGINE_ORDER
    )

    queries = st.multiselect(
        "Traitements",
        QUERY_ORDER,
        default=QUERY_ORDER
    )

    volumes = st.multiselect(
        "Volumes de données",
        VOLUME_ORDER,
        default=VOLUME_ORDER
    )

    st.divider()

    if st.button("Actualiser les données"):

        st.cache_data.clear()
        st.rerun()

    st.caption(
        "Hadoop 3.3.6 · Hive 4.0.1 · "
        "Tez 0.10.4 · Spark 3.5.8 · Pig 0.18.0"
    )


def apply_filters(frame):

    return frame[
        frame["Moteur"].isin(engines)
        & frame["Traitement"].isin(queries)
        & frame["Volume"].isin(volumes)
    ].copy()


filtered = apply_filters(summary)

filtered_runs = apply_filters(runs)

if filtered.empty:

    st.warning(
        "Sélectionnez au moins un moteur, "
        "un traitement et un volume."
    )

    st.stop()


# ==========================================
# CHART HELPER
# ==========================================

def display_chart(fig):

    fig.update_layout(
        template="plotly_white",
        font=dict(
            family="Arial, sans-serif",
            size=13,
            color="#334155"
        ),
        title=dict(
            font=dict(
                size=17,
                color="#14243B"
            ),
            x=0.02
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0
        ),
        margin=dict(
            l=25,
            r=25,
            t=95,
            b=35
        ),
        height=420,
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_size=13
        )
    )

    fig.update_xaxes(
        showgrid=False,
        automargin=True,
        linecolor="#CBD5E1"
    )

    fig.update_yaxes(
        gridcolor="#E2E8F0",
        zerolinecolor="#CBD5E1",
        automargin=True
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# HEADER
# ==========================================

st.title("Benchmark comparatif Big Data")

st.markdown(
    "### Apache Tez vs Apache Spark vs Apache Pig"
)

st.caption(
    "MovieLens 1M | Hadoop YARN | Ubuntu WSL2"
)

st.success(
    "Benchmark officiel complet : "
    "108 expériences validées."
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Expériences sélectionnées",
    len(filtered_runs)
)

c2.metric(
    "Groupes statistiques",
    len(filtered)
)

c3.metric(
    "Moteurs sélectionnés",
    len(engines)
)

c4.metric(
    "Volumes sélectionnés",
    len(volumes)
)

st.divider()


# ==========================================
# TABS
# ==========================================

overview, comparison, speedup, stability, raw = st.tabs([
    "Vue générale",
    "Performances",
    "Speedup et débit",
    "Stabilité",
    "Données et méthodologie"
])


# ==========================================
# TAB 1 - OVERVIEW
# ==========================================

with overview:

    st.subheader("Résultats globaux du benchmark")

    wins = pd.DataFrame({
        "Moteur": ENGINE_ORDER,
        "Configurations gagnées": [
            report["wins"].get(engine, 0)
            for engine in ENGINE_LABELS
        ]
    })

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            wins,
            x="Moteur",
            y="Configurations gagnées",
            color="Moteur",
            color_discrete_map=COLORS,
            text="Configurations gagnées",
            title="Meilleurs temps moyens - 12 configurations"
        )

        fig.update_layout(
            yaxis_range=[0, 12]
        )

        display_chart(fig)

    with right:

        volumes_data = pd.DataFrame({
            "Volume": VOLUME_ORDER,
            "Évaluations": [
                100000,
                500000,
                1000209
            ]
        })

        fig = px.bar(
            volumes_data,
            x="Volume",
            y="Évaluations",
            text="Évaluations",
            title="Volumes du dataset MovieLens"
        )

        fig.update_traces(
            marker_color="#2563EB",
            textposition="outside"
        )

        display_chart(fig)

    st.caption(
        "Ces deux graphiques présentent le bilan global, "
        "indépendamment des filtres de la barre latérale."
    )

    st.subheader("Meilleurs moteurs dans la sélection")

    best_indices = filtered.groupby(
        ["Volume", "Traitement"],
        observed=True
    )["mean_seconds"].idxmin()

    best = filtered.loc[
        best_indices,
        [
            "Volume",
            "Traitement",
            "Moteur",
            "mean_seconds",
            "speedup_vs_hive"
        ]
    ].copy()

    best = best.sort_values(
        ["Volume", "Traitement"]
    )

    st.dataframe(
        best,
        use_container_width=True,
        hide_index=True,
        height=min(460, 36 + 35 * len(best)),
        column_config={
            "mean_seconds": st.column_config.NumberColumn(
                "Temps moyen (s)",
                format="%.2f"
            ),
            "speedup_vs_hive": st.column_config.NumberColumn(
                "Speedup",
                format="%.3f"
            )
        }
    )

    st.caption(
        "Le meilleur moteur est déterminé uniquement "
        "parmi les moteurs sélectionnés."
    )


# ==========================================
# TAB 2 - COMPARISON
# ==========================================

with comparison:

    st.subheader("Comparaison des temps d'exécution")

    metrics = {
        "Temps moyen": "mean_seconds",
        "Temps médian": "median_seconds",
        "Temps minimum": "min_seconds",
        "Temps maximum": "max_seconds"
    }

    selected_metric = st.selectbox(
        "Indicateur temporel",
        list(metrics.keys())
    )

    metric = metrics[selected_metric]

    for volume in VOLUME_ORDER:

        current = filtered[
            filtered["Volume"] == volume
        ]

        if current.empty:
            continue

        fig = px.bar(
            current,
            x="Traitement",
            y=metric,
            color="Moteur",
            barmode="group",
            color_discrete_map=COLORS,
            category_orders=ORDERS,
            error_y=(
                "std_seconds"
                if metric == "mean_seconds"
                else None
            ),
            title=f"{selected_metric} - {volume}",
            labels={
                metric: "Durée (secondes)"
            }
        )

        display_chart(fig)

    st.caption(
        "Pour les moyennes, les barres d'erreur "
        "représentent l'écart-type échantillonnal, "
        "et non un intervalle de confiance."
    )

    st.subheader("Évolution selon le volume")

    for query in QUERY_ORDER:

        current = filtered[
            filtered["Traitement"] == query
        ].sort_values("input_rows")

        if current.empty:
            continue

        fig = px.line(
            current,
            x="Volume",
            y=metric,
            color="Moteur",
            markers=True,
            color_discrete_map=COLORS,
            category_orders=ORDERS,
            title=query,
            labels={
                metric: "Durée (secondes)"
            }
        )

        display_chart(fig)


# ==========================================
# TAB 3 - SPEEDUP
# ==========================================

with speedup:

    st.subheader("Accélération par rapport à Hive / Tez")

    st.latex(
        r"Speedup = \frac{T_{Hive/Tez}}{T_{moteur}}"
    )

    st.caption(
        "Speedup > 1 : moteur plus rapide que Hive/Tez. "
        "Speedup < 1 : moteur plus lent."
    )

    for volume in VOLUME_ORDER:

        current = filtered[
            filtered["Volume"] == volume
        ]

        if current.empty:
            continue

        fig = px.bar(
            current,
            x="Traitement",
            y="speedup_vs_hive",
            color="Moteur",
            barmode="group",
            color_discrete_map=COLORS,
            category_orders=ORDERS,
            title=f"Speedup - {volume}",
            labels={
                "speedup_vs_hive": "Facteur d'accélération"
            }
        )

        fig.add_hline(
            y=1,
            line_dash="dash",
            annotation_text="Référence Hive/Tez"
        )

        display_chart(fig)

    st.subheader("Débit de traitement")

    st.caption(
        "Moyenne des débits des trois répétitions, "
        "exprimés en évaluations d'entrée par seconde."
    )

    for volume in VOLUME_ORDER:

        current = filtered[
            filtered["Volume"] == volume
        ]

        if current.empty:
            continue

        fig = px.bar(
            current,
            x="Traitement",
            y="mean_throughput_rows_s",
            color="Moteur",
            barmode="group",
            category_orders=ORDERS,
            color_discrete_map=COLORS,
            title=f"Débit moyen - {volume}",
            labels={
                "mean_throughput_rows_s":
                    "Évaluations / seconde"
            }
        )

        display_chart(fig)


# ==========================================
# TAB 4 - STABILITY
# ==========================================

with stability:

    st.subheader("Variabilité des durées")

    for volume in VOLUME_ORDER:

        current = filtered[
            filtered["Volume"] == volume
        ]

        if current.empty:
            continue

        fig = px.bar(
            current,
            x="Traitement",
            y="cv_percent",
            color="Moteur",
            barmode="group",
            category_orders=ORDERS,
            color_discrete_map=COLORS,
            title=f"Coefficient de variation - {volume}",
            labels={
                "cv_percent": "Coefficient de variation (%)"
            }
        )

        display_chart(fig)

    st.subheader("Durées des répétitions individuelles")

    selected_query = st.selectbox(
        "Traitement à examiner",
        queries
    )

    selected_volume = st.selectbox(
        "Volume à examiner",
        volumes
    )

    selected_runs = filtered_runs[
        (filtered_runs["Traitement"] == selected_query)
        & (filtered_runs["Volume"] == selected_volume)
    ]

    fig = px.strip(
        selected_runs,
        x="Moteur",
        y="duration_seconds",
        color="Moteur",
        category_orders=ORDERS,
        color_discrete_map=COLORS,
        hover_data=["repetition", "run_id"],
        title="Distribution des trois répétitions",
        labels={
            "duration_seconds": "Durée (secondes)"
        }
    )

    display_chart(fig)

    st.dataframe(
        selected_runs[
            [
                "Moteur",
                "repetition",
                "duration_seconds",
                "application_count",
                "validation_status"
            ]
        ].round(3),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# TAB 5 - RAW DATA AND METHODOLOGY
# ==========================================

with raw:

    st.subheader("Résumé statistique")

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
        column_order=[
            "Moteur",
            "Traitement",
            "Volume",
            "repetitions",
            "input_rows",
            "output_rows",
            "mean_seconds",
            "median_seconds",
            "min_seconds",
            "max_seconds",
            "std_seconds",
            "cv_percent",
            "mean_throughput_rows_s",
            "mean_output_bytes",
            "mean_application_count",
            "speedup_vs_hive",
            "time_reduction_vs_hive_percent",
            "best_engine"
        ],
        column_config={
            "repetitions": "Répétitions",
            "input_rows": "Lignes en entrée",
            "output_rows": "Lignes en sortie",
            "mean_seconds": st.column_config.NumberColumn(
                "Moyenne (s)",
                format="%.2f"
            ),
            "median_seconds": st.column_config.NumberColumn(
                "Médiane (s)",
                format="%.2f"
            ),
            "min_seconds": st.column_config.NumberColumn(
                "Minimum (s)",
                format="%.2f"
            ),
            "max_seconds": st.column_config.NumberColumn(
                "Maximum (s)",
                format="%.2f"
            ),
            "std_seconds": st.column_config.NumberColumn(
                "Écart-type (s)",
                format="%.2f"
            ),
            "cv_percent": st.column_config.NumberColumn(
                "CV (%)",
                format="%.2f"
            ),
            "mean_throughput_rows_s":
                st.column_config.NumberColumn(
                    "Débit (lignes/s)",
                    format="%.2f"
                ),
            "mean_output_bytes": "Taille moyenne (octets)",
            "mean_application_count": "Applications YARN",
            "speedup_vs_hive":
                st.column_config.NumberColumn(
                    "Speedup",
                    format="%.3f"
                ),
            "time_reduction_vs_hive_percent":
                st.column_config.NumberColumn(
                    "Réduction du temps (%)",
                    format="%.2f"
                ),
            "best_engine": "Meilleur temps"
        }
    )

    st.download_button(
        "Télécharger le résumé filtré",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="benchmark_summary_filtered.csv",
        mime="text/csv"
    )

    st.subheader("Mesures expérimentales")

    st.dataframe(
        filtered_runs,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Télécharger les mesures filtrées",
        data=filtered_runs.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="benchmark_measurements_filtered.csv",
        mime="text/csv"
    )

    with st.expander("Tentatives exclues de l'analyse"):

        st.write(
            f"Nombre de tentatives exclues : {len(excluded)}"
        )

        st.dataframe(
            excluded,
            use_container_width=True,
            hide_index=True
        )

    with st.expander("Protocole expérimental"):

        st.markdown("""
        - Trois moteurs de traitement.
        - Quatre requêtes comparatives.
        - Trois volumes de données.
        - Trois répétitions par combinaison.
        - 108 expériences officielles réussies.
        - Exécutions séquentielles sur Hadoop YARN.
        - Rotation de l'ordre des moteurs.
        - Mesure du temps de bout en bout du processus.
        - Validation indépendante après chaque exécution.
        - Nettoyage et attente de finalisation YARN
          exclus du chronométrage.
        """)

    with st.expander("Limites expérimentales"):

        st.markdown("""
        - Infrastructure mono-nœud sous WSL2.
        - Taille relativement limitée des fichiers.
        - Influence possible du démarrage des moteurs.
        - Effets de cache non contrôlés strictement.
        - Variations de charge du système hôte.
        - Trois répétitions seulement par configuration.
        - Sous-ensembles 100K et 500K constitués
          des premières lignes du dataset.
        - Comparaison de piles logicielles complètes,
          et non des moteurs de calcul isolés.
        - Les résultats ne constituent pas un
          classement universel des technologies.
        """)

    st.subheader("Rapport de validation")

    st.json(report)


# ==========================================
# FOOTER
# ==========================================


