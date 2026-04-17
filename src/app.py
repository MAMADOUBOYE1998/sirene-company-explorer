"""Streamlit dashboard for SIRENE company data exploration."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px

from src.loader import load_sirene
from src.cleaner import clean_sirene, NAF_SECTION_LABELS
from src.analyzer import (
    top_naf_sectors,
    creation_trend,
    sector_by_naf_section,
    category_enterprise_share,
)

DATA_PATH = "data/StockUniteLegale_utf8.csv"
NROWS = 500_000

st.set_page_config(
    page_title="SIRENE Explorer",
    page_icon="🏢",
    layout="wide",
)

st.title("🏢 SIRENE Company Explorer")
st.caption("Analyse des entreprises françaises — source : INSEE / data.gouv.fr")


@st.cache_data(show_spinner="Chargement des données SIRENE…")
def get_data(path: str, nrows: int) -> pd.DataFrame:
    df = load_sirene(path, nrows=nrows)
    return clean_sirene(df, active_only=True)


if not Path(DATA_PATH).exists():
    st.error(
        f"Fichier SIRENE introuvable : `{DATA_PATH}`\n\n"
        "Télécharge `StockUniteLegale_utf8.csv` sur "
        "[data.gouv.fr](https://www.data.gouv.fr/fr/datasets/"
        "base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/) "
        "et place-le dans le dossier `data/`."
    )
    st.stop()

df = get_data(DATA_PATH, NROWS)

with st.sidebar:
    st.header("Filtres")

    sections = sorted(df["nafSection"].dropna().unique())
    section_options = ["Tous"] + [f"{s} — {NAF_SECTION_LABELS.get(s, s)}" for s in sections]
    selected_section = st.selectbox("Secteur NAF", section_options)

    if "categorieEntreprise" in df.columns:
        cat_options = ["Tous"] + sorted(df["categorieEntreprise"].dropna().unique().tolist())
        selected_cat = st.selectbox("Taille d'entreprise", cat_options)
    else:
        selected_cat = "Tous"

    year_min = int(df["anneeCreation"].min()) if "anneeCreation" in df.columns else 2000
    year_max = int(df["anneeCreation"].max()) if "anneeCreation" in df.columns else 2024
    year_range = st.slider("Année de création", year_min, year_max, (2010, year_max))

filtered = df.copy()

if selected_section != "Tous":
    sec_code = selected_section.split(" — ")[0]
    filtered = filtered[filtered["nafSection"] == sec_code]

if selected_cat != "Tous" and "categorieEntreprise" in filtered.columns:
    filtered = filtered[filtered["categorieEntreprise"] == selected_cat]

if "anneeCreation" in filtered.columns:
    filtered = filtered[
        filtered["anneeCreation"].between(year_range[0], year_range[1], inclusive="both")
    ]

col1, col2, col3 = st.columns(3)
col1.metric("Entreprises actives", f"{len(filtered):,}")
if "anneeCreation" in filtered.columns:
    recent = filtered[filtered["anneeCreation"] >= year_max - 1]
    col2.metric(f"Créées en {year_max - 1}–{year_max}", f"{len(recent):,}")
if "nafSection" in filtered.columns:
    col3.metric("Secteurs NAF représentés", filtered["nafSection"].nunique())

st.markdown("---")

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Créations par année")
    if "anneeCreation" in filtered.columns and not filtered.empty:
        trend = creation_trend(filtered, freq="year")
        fig = px.bar(trend, x="year", y="count", color_discrete_sequence=["#4C72B0"])
        fig.update_layout(xaxis_title="Année", yaxis_title="Nombre d'entreprises", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

with col_b:
    st.subheader("Top 10 codes NAF")
    if "activitePrincipaleUniteLegale" in filtered.columns and not filtered.empty:
        top_naf = top_naf_sectors(filtered, n=10)
        fig2 = px.bar(top_naf, x="count", y="naf_code", orientation="h",
                      color_discrete_sequence=["#55A868"])
        fig2.update_layout(yaxis_title="Code NAF", xaxis_title="Nombre", showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

st.subheader("Répartition par section NAF")
if "nafSection" in filtered.columns and not filtered.empty:
    sec_data = sector_by_naf_section(filtered)
    fig3 = px.treemap(sec_data, path=["nafSection", "nafSectionLabel"], values="count",
                      color="count", color_continuous_scale="Blues")
    st.plotly_chart(fig3, use_container_width=True)

st.subheader("Taille des entreprises (categorieEntreprise)")
if "categorieEntreprise" in filtered.columns and not filtered.empty:
    cat_data = category_enterprise_share(filtered)
    fig4 = px.pie(cat_data, names="categorie", values="count",
                  color_discrete_sequence=px.colors.qualitative.Set2)
    st.plotly_chart(fig4, use_container_width=True)
