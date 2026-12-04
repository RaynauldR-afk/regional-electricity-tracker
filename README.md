# Regional Electricity Consumption Tracker

A Python + Streamlit dashboard for analysing electricity consumption across regions, estimating regional costs, visualising trends, and exporting summaries.

## Features

- Upload your own consumption records in CSV format.
- Included sample dataset so the dashboard works immediately.
- Filter by date range and region.
- Calculate total consumption, estimated cost, number of regions, and average consumption.
- Compare regional consumption and estimated electricity costs.
- View monthly consumption trends and top-region consumption share.
- Download a regional summary as CSV.
- Basic automated tests for data cleaning and aggregation.

## Technology

- Python
- Streamlit
- Pandas
- Plotly
- python-dotenv
- pytest

## Project structure

```text
regional-electricity-tracker/
├── app.py
├── data/
│   └── sample_consumption.csv
├── src/
│   └── electricity_tracker/
│       ├── __init__.py
│       ├── analytics.py
│       └── data.py
├── tests/
│   └── test_analytics.py
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 1. Requirements

- Python 3.10 or newer
- Git
- Internet access for installing dependencies

## 2. Run locally (Windows PowerShell)

Open PowerShell in the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks virtual-environment activation, run this for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

You can also skip activation and run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`. Open it in your browser.

## 3. CSV input format

Your uploaded CSV must contain these columns:

| Column | Required | Meaning | Example |
|---|---|---|---|
| `date` | Yes | Reading or reporting date | `2026-01-01` |
| `region` | Yes | Region name | `Nairobi Metro` |
| `consumption_kwh` | Yes | Electricity used in kWh | `128400` |
| `customer_count` | No | Number of customers/meters represented | `8200` |

Each row represents consumption for one region on one date. Multiple rows per region and month are supported and will be added together in the analysis.

Example:

```csv
date,region,consumption_kwh,customer_count
2026-01-01,Nairobi Metro,128400,8200
2026-01-01,Coast,59300,3900
2026-02-01,Nairobi Metro,131200,8250
```

Invalid dates, missing values, blank region names, and negative consumption values are excluded during cleaning.

## 4. Estimated electricity cost

The dashboard calculates:

```text
Estimated regional cost = regional consumption (kWh) × estimated price per kWh
```

The default is **KES 25.00/kWh**, which is an illustrative placeholder, not a claim about the current Kenya Power tariff. Change the price in the dashboard sidebar or edit `.env`:

```env
DEFAULT_RATE_KES_PER_KWH=25.00
CURRENCY=KES
```

Actual electricity bills may include tariff bands, fuel and forex adjustments, taxes, levies, demand charges, fixed charges, and other items. For accurate invoicing, replace the simple rate calculation with the applicable tariff schedule and billing rules.

## 5. Run tests

```powershell
pytest -q
```

## 6. Push to GitHub

Create an empty repository on GitHub, then run these commands from this project folder:

```powershell
git init
git add .
git commit -m "Build regional electricity consumption tracker"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/regional-electricity-tracker.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username and use the repository URL GitHub provides.

The `.gitignore` excludes `.env` so local settings are not pushed. `.env.example` documents the required configuration. The included `.env` contains only non-secret defaults; it is still intentionally ignored by Git.

## Data note

The included CSV is synthetic demonstration data for six illustrative regions over six months. It is not official utility or regional consumption data. Replace it with verified meter, billing, or regional reporting data before using the dashboard for operational decisions.
