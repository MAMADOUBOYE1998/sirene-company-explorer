"""Chunked CSV loader for the SIRENE StockUniteLegale file."""

import pandas as pd
from pathlib import Path

USEFUL_COLS = [
    "siren",
    "statutDiffusionUniteLegale",
    "dateCreationUniteLegale",
    "sigleUniteLegale",
    "categorieJuridiqueUniteLegale",
    "activitePrincipaleUniteLegale",
    "nomenclatureActivitePrincipaleUniteLegale",
    "categorieEntreprise",
    "etatAdministratifUniteLegale",
    "denominationUniteLegale",
    "denominationUsuelle1UniteLegale",
    "economieSocialeSolidaireUniteLegale",
    "societeMissionUniteLegale",
]


def load_sirene(path: str, nrows: int = None, chunksize: int = 200_000,
                usecols: list = None) -> pd.DataFrame:
    """
    Load the SIRENE StockUniteLegale CSV.

    For very large files, uses chunked reading to avoid OOM.
    Only keeps columns listed in USEFUL_COLS (or a custom list).

    Args:
        path: path to StockUniteLegale_utf8.csv
        nrows: limit rows (useful for testing). None = load all.
        chunksize: rows per chunk for chunked loading (ignored if nrows set)
        usecols: override default column selection

    Returns:
        DataFrame with selected columns
    """
    cols = usecols or [c for c in USEFUL_COLS]
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(
            f"SIRENE file not found: {path}\n"
            "Download from: https://www.data.gouv.fr/fr/datasets/"
            "base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/"
        )

    read_kwargs = dict(
        filepath_or_buffer=str(path),
        sep=",",
        encoding="utf-8",
        low_memory=False,
        dtype=str,
    )

    available_cols = pd.read_csv(str(path), nrows=0).columns.tolist()
    cols = [c for c in cols if c in available_cols]

    if nrows:
        df = pd.read_csv(**read_kwargs, usecols=cols, nrows=nrows)
    else:
        chunks = []
        for chunk in pd.read_csv(**read_kwargs, usecols=cols, chunksize=chunksize):
            chunks.append(chunk)
        df = pd.concat(chunks, ignore_index=True)

    print(f"Loaded {len(df):,} rows, {len(df.columns)} columns from {path.name}")
    return df


def sample_sirene(path: str, n: int = 10_000, seed: int = 42) -> pd.DataFrame:
    """Load a random sample — useful for quick prototyping."""
    df = load_sirene(path, nrows=500_000)
    return df.sample(n=min(n, len(df)), random_state=seed).reset_index(drop=True)
