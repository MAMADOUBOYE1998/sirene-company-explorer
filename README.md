# sirene-company-explorer

Exploratory analysis and interactive dashboard for **French company data from SIRENE** (INSEE national business registry). Covers 10M+ legal entities with filtering by sector, legal form, region, and status.

## Features

- Load and clean the SIRENE `StockUniteLegale` file (chunked reading for large CSV)
- Filter active companies by legal category, NAF sector code, and administrative status
- Compute KPIs: company count by département, top NAF codes, creation trends by year
- Interactive Streamlit dashboard with dynamic filters
- EDA and sector analysis notebooks

## Data Source

Download the latest stock file from INSEE:
```
https://www.data.gouv.fr/fr/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/
```
Place `StockUniteLegale_utf8.csv` in the `data/` folder.

## Installation

```bash
git clone https://github.com/MAMADOUBOYE1998/sirene-company-explorer.git
cd sirene-company-explorer
pip install -r requirements.txt
```

## Usage

### Command line
```python
from src.loader import load_sirene
from src.cleaner import clean_sirene
from src.analyzer import top_naf_sectors, creation_trend

df = load_sirene("data/StockUniteLegale_utf8.csv", nrows=500_000)
df = clean_sirene(df)

print(top_naf_sectors(df, n=10))
print(creation_trend(df))
```

### Streamlit dashboard
```bash
streamlit run src/app.py
```

## Project structure

```
sirene-company-explorer/
├── src/
│   ├── loader.py       # chunked CSV reader
│   ├── cleaner.py      # column selection, type casting, filtering
│   ├── analyzer.py     # aggregations and KPIs
│   └── app.py          # Streamlit dashboard
├── notebooks/
│   ├── 01_eda.ipynb
│   └── 02_sector_analysis.ipynb
└── data/               # place StockUniteLegale_utf8.csv here
```

## Stack

Python · pandas · Streamlit · Plotly · matplotlib · seaborn · Jupyter
