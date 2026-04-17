"""Aggregations and KPIs on cleaned SIRENE data."""

import pandas as pd


def top_naf_sectors(df: pd.DataFrame, n: int = 15,
                    col: str = "activitePrincipaleUniteLegale") -> pd.DataFrame:
    """Return the top N NAF codes by company count."""
    if col not in df.columns:
        raise KeyError(f"Column '{col}' not found in DataFrame.")
    return (
        df[col]
        .value_counts()
        .head(n)
        .rename_axis("naf_code")
        .reset_index(name="count")
    )


def creation_trend(df: pd.DataFrame, freq: str = "year") -> pd.DataFrame:
    """
    Return company creation counts grouped by year or month.

    Args:
        df: cleaned DataFrame with 'anneeCreation' and optionally 'moisCreation'
        freq: 'year' or 'month'
    """
    if freq == "year" and "anneeCreation" in df.columns:
        return (
            df["anneeCreation"]
            .value_counts()
            .sort_index()
            .rename_axis("year")
            .reset_index(name="count")
        )
    if freq == "month" and "anneeCreation" in df.columns and "moisCreation" in df.columns:
        df = df.copy()
        df["period"] = (
            df["anneeCreation"].astype(str) + "-"
            + df["moisCreation"].astype(str).str.zfill(2)
        )
        return (
            df["period"]
            .value_counts()
            .sort_index()
            .rename_axis("period")
            .reset_index(name="count")
        )
    raise ValueError(f"Unsupported freq='{freq}' or missing columns.")


def legal_category_distribution(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Top N legal categories by count."""
    col = "categorieJuridiqueUniteLegale"
    if col not in df.columns:
        raise KeyError(f"Column '{col}' not found.")
    return (
        df[col]
        .value_counts()
        .head(n)
        .rename_axis("categorie_juridique")
        .reset_index(name="count")
    )


def sector_by_naf_section(df: pd.DataFrame) -> pd.DataFrame:
    """Count companies per NAF section (A–U) with label."""
    required = {"nafSection", "nafSectionLabel"}
    if not required.issubset(df.columns):
        raise KeyError("Run clean_sirene() first to generate nafSection columns.")
    return (
        df.groupby(["nafSection", "nafSectionLabel"], dropna=True)
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )


def category_enterprise_share(df: pd.DataFrame) -> pd.DataFrame:
    """Share of micro/small/medium/large companies (categorieEntreprise)."""
    col = "categorieEntreprise"
    if col not in df.columns:
        raise KeyError(f"Column '{col}' not found.")
    counts = df[col].value_counts(dropna=False)
    result = counts.rename_axis("categorie").reset_index(name="count")
    result["share_pct"] = (result["count"] / result["count"].sum() * 100).round(2)
    return result
