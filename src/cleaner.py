"""Cleaning and preprocessing for SIRENE data."""

import pandas as pd

ETAT_ACTIF = "A"

LEGAL_CATEGORY_LABELS = {
    "1000": "Entrepreneur individuel",
    "5499": "Société à responsabilité limitée",
    "5710": "SAS",
    "5720": "SASU",
    "6540": "Société civile",
    "9220": "Association loi 1901",
}

NAF_SECTION_LABELS = {
    "A": "Agriculture", "B": "Industries extractives",
    "C": "Industrie manufacturière", "D": "Énergie",
    "E": "Eau / déchets", "F": "Construction",
    "G": "Commerce", "H": "Transport",
    "I": "Hébergement / restauration", "J": "Information / communication",
    "K": "Finance / assurance", "L": "Immobilier",
    "M": "Activités spécialisées", "N": "Services administratifs",
    "O": "Administration publique", "P": "Enseignement",
    "Q": "Santé / action sociale", "R": "Arts / loisirs",
    "S": "Autres services", "T": "Ménages", "U": "Organisations extraterritoriales",
}


def clean_sirene(df: pd.DataFrame, active_only: bool = True) -> pd.DataFrame:
    """
    Clean and enrich a raw SIRENE DataFrame.

    Steps:
    - Parse dateCreationUniteLegale as datetime
    - Extract creation year and month
    - Map categorieJuridique to 4-digit code prefix for grouping
    - Add NAF section letter (first letter of activitePrincipale)
    - Optionally filter to active companies only (etatAdministratif == 'A')
    - Drop rows with missing siren
    """
    df = df.copy()

    df.columns = df.columns.str.strip()

    if "dateCreationUniteLegale" in df.columns:
        df["dateCreationUniteLegale"] = pd.to_datetime(
            df["dateCreationUniteLegale"], errors="coerce"
        )
        df["anneeCreation"] = df["dateCreationUniteLegale"].dt.year.astype("Int64")
        df["moisCreation"] = df["dateCreationUniteLegale"].dt.month.astype("Int64")

    if "activitePrincipaleUniteLegale" in df.columns:
        df["nafSection"] = df["activitePrincipaleUniteLegale"].str[:1].str.upper()
        df["nafSectionLabel"] = df["nafSection"].map(NAF_SECTION_LABELS)

    if "categorieJuridiqueUniteLegale" in df.columns:
        df["categorieJuridique4"] = (
            df["categorieJuridiqueUniteLegale"].str[:4].str.zfill(4)
        )

    if active_only and "etatAdministratifUniteLegale" in df.columns:
        df = df[df["etatAdministratifUniteLegale"] == ETAT_ACTIF].copy()

    if "denominationUniteLegale" in df.columns and "denominationUsuelle1UniteLegale" in df.columns:
        df["nom"] = df["denominationUniteLegale"].fillna(
            df["denominationUsuelle1UniteLegale"]
        )

    df = df.dropna(subset=["siren"])
    df = df.reset_index(drop=True)

    return df


def fix_encoding(series: pd.Series) -> pd.Series:
    """Repair common UTF-8 mojibake in French city/company names (vectorized)."""
    replacements = {
        "Ã©": "é", "Ã¨": "è", "Ã ": "à", "Ã§": "ç",
        "Ã®": "î", "Ã´": "ô", "Ã»": "û", "Ã‰": "É",
    }
    for bad, good in replacements.items():
        series = series.str.replace(bad, good, regex=False)
    return series
