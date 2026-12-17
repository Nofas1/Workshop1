# Beyond GDP
### What the number doesn't tell you

> *"GDP measures everything except that which makes life worthwhile."*
> — Robert F. Kennedy, 1968

GDP is the most-quoted economic statistic in the world. Politicians celebrate it, news channels track it, textbooks define nations by it. But it hides more than it reveals.

This project asks a different question: **what does the economy actually mean for a family living in a country?**

We combine five Eurostat national accounts datasets to compute metrics that go beyond raw output — household spending per person, government investment in citizens, employment rates, labor productivity — and reveal the gap between what a nation *produces* and what its people *experience*.

---

## The Revelations

| Finding | What it means |
|---------|--------------|
| **"Rich but Hollow"** | High GDP/capita but low household consumption share — wealth exists, families don't see it |
| **"Humble but Human"** | Lower GDP but high household consumption share — more equitable distribution |
| **Busy-But-Broke** | High employment but low consumption per capita — people work but don't get ahead |
| **State Investment** | Govt vs household consumption split — who pays for public services? |

---

## Datasets (all from Eurostat)

| # | File | Eurostat Code | What it contains |
|---|------|--------------|-----------------|
| 1 | `data/raw/gdp.csv` | `nama_10_gdp · B1GQ` | Gross domestic product at market prices |
| 2 | `data/raw/household_consumption.csv` | `nama_10_fcs · P31_S14` | Household final consumption expenditure |
| 3 | `data/raw/govt_consumption.csv` | `nama_10_gdp · P3_S13` | Government final consumption expenditure |
| 4 | `data/raw/population.csv` | `demo_pjan` | Population on 1 January |
| 5 | `data/raw/employment.csv` | `lfsi_emp_a · EMP_LFS` | Total employment (LFS, age 15–64) |

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download data from Eurostat (Person 2)
python data/fetch_data.py

# 3. Run analysis pipeline (Person 3)
python analysis/run_pipeline.py

# 4. Start the API and open the dashboard (Person 4)
uvicorn app.api:app --reload
# Open http://localhost:8000
```

---

## Project Structure

```
beyond-gdp/
├── config.py                   ← Shared constants (everyone imports this)
├── requirements.txt
├── README.md
│
├── findings/                   ← Person 1: motivation and narrative
│   ├── motivation.md
│   ├── revelations.md
│   └── methodology.md
│
├── data/                       ← Person 2: data collection
│   ├── fetch_data.py           downloads all 5 datasets from Eurostat
│   ├── raw/                    raw CSVs (git-ignored if large)
│   └── README.md               documents each dataset
│
├── analysis/                   ← Person 3: data processing
│   ├── clean.py                filter to EU countries, drop bad rows
│   ├── merge.py                join all 5 datasets on country + year
│   ├── metrics.py              compute 7 derived metrics
│   ├── run_pipeline.py         run all steps in sequence
│   └── output/
│       └── final_dataset.csv   merged, clean output
│
└── app/                        ← Person 4: API and frontend
    ├── api.py                  FastAPI backend
    └── frontend/
        └── index.html          interactive dashboard
```

---

## Team

| Role | Owns |
|------|------|
| Person 1 — Motivation & Findings | `README.md`, `findings/` |
| Person 2 — Data Manager | `data/` |
| Person 3 — Data Analyst | `analysis/` |
| Person 4 — App Builder | `app/` |

---

## Course

Tools of Data Science · Workshop 1 · December 2026
Team of 4 · 5 Datasets · Grade = score + 4
