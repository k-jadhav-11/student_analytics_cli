# Student Performance & Risk Analytics Platform

A two-sprint analytics platform for teachers and academic advisors:

- **Sprint 2 — Student Performance Analytics (CLI + Streamlit):** centralizes student marks in MySQL and gives instant, query-based insights — averages, trends, outliers, percentiles — from a terminal menu or a web UI.
- **Sprint 3 — Risk Prediction:** predicts which students are at risk of failing or withdrawing, using two real, published education datasets (UCI Student Performance, OULAD) and three trained models — CatBoost, XGBoost, and a custom PyTorch GRU sequence model — surfaced through nine interactive Streamlit pages.

Built on **Python, MySQL, Pandas, NumPy, Matplotlib, scikit-learn, XGBoost, CatBoost, PyTorch, and Streamlit**.

---

## Features

### Sprint 2 — Student Performance Analytics

- **Data Loading** — load students, subjects, and marks from CSV into MySQL
- **Class Average Report** — average score per subject, as a table + bar chart
- **Top/Bottom Performers** — ranked list of highest/lowest scoring students
- **Weak Area Detection** — flags subjects with low averages or high failure rates
- **Grade Distribution** — histogram of scores across A–F grade bands
- **Individual Student Report** — score trend over time, z-score vs. class, improving/declining classification
- **Pivot Table** — student × subject matrix of average scores
- **Percentile Ranking** — where each student stands vs. the group ("top 10%")
- **Subject Strengths** — each student's strongest and weakest subject
- **Improvement Leaderboard** — biggest score gains/declines, first test to last test
- **Consistency Analysis** — steady performers vs. erratic ones (scatter plot)
- **Outlier Detection** — auto-flags unusually high/low scorers (scatter plot)
- **Class Comparison** — grade-vs-grade averages, overall and per-subject (heatmap)
- **Pass Rate Summary** — % passing, grouped by subject or by class
- **Subject Top Performers** — best student(s) in each individual subject
- **Export** — save any report as CSV and/or PNG to `reports/`
- **Filter by class/grade (5th–10th) and/or subject** on every relevant report, with typo-tolerant matching (e.g. typing "math" resolves to "Mathematics")

**Chart types:** bar, horizontal/ranked bar, diverging bar, histogram, line, scatter, and heatmap.

Included sample dataset: **147 students across grades 5th–10th**, 4 subjects, 4 tests each (~2,352 mark records).

### Sprint 3 — Risk Prediction

Two independent risk pipelines, each trained on a real public dataset and served through its own set of dashboard pages:

| Dataset | Model | Input |
|---|---|---|
| **UCI Student Performance** (math + Portuguese) | CatBoost | one row of features per student |
| **OULAD** (Open University) | XGBoost | one row of aggregate features per student |
| **OULAD** (same students) | GRU (PyTorch, custom) | full 40-week clickstream **sequence** per student |

Streamlit pages (`Sprint 3 — Risk Prediction` in the sidebar):

- **Risk Dashboard — UCI / OULAD** — every scored student, filterable by risk level, with model metadata pulled live off the loaded model object
- **Predict Risk — New Student (UCI / OULAD)** — a form to score a hypothetical student on demand
- **Student Time-Series Risk Explorer (GRU)** — pick a real OULAD student (sampled per outcome — Pass/Fail/Withdrawn/Distinction) or type any `id_student`; streams `studentVle.csv` for that one student's weekly click/active-day history, and shows the GRU's full-sequence risk score next to XGBoost's aggregate-feature score for the *same* student, plus a two-panel engagement/risk-trajectory chart
- **Risk Model Performance — UCI / OULAD** — precision/recall curves, risk-score distributions, risk-level counts, and a live sampled GRU-vs-XGBoost comparison
- **Clustering Explorer (K-Means)** — live elbow/silhouette search and PCA-projected cluster scatter, fit on demand
- **Performance Personas** — precomputed persona labels with a risk-by-persona boxplot

---

## Tech Stack

| Tool | Role |
|---|---|
| **MySQL** | Sprint 2 only — stores students, subjects, and marks; JOIN + GROUP BY queries for aggregation |
| **Pandas** | SQL/CSV → DataFrame conversion, pivot tables, feature engineering, weekly time-series aggregation |
| **NumPy** | Mean, std dev, z-scores, trend detection (`polyfit`), grade-band binning, batched tensor construction |
| **Matplotlib / Seaborn** | Bar charts, histograms, line charts, boxplots, PR curves |
| **scikit-learn** | Train/test splits, K-Means, PCA, StandardScaler, precision-recall curves, silhouette score |
| **XGBoost / CatBoost** | Gradient-boosted risk classifiers (OULAD and UCI respectively) |
| **PyTorch** | `EngagementGRU` — a 1-layer, 32-hidden-unit GRU sequence model for OULAD weekly engagement |
| **Streamlit** | Web UI for both sprints |
| **Core Python** | Menu-driven CLI, input validation, error handling |
| **python-dotenv** | Loads MySQL credentials from `.env` (never hardcoded) |

---

## Project Structure

```
student_analytics_cli/
├── .vscode/
├── README.md
├── main.py                            # Sprint 2 CLI entry point
├── streamlit_app.py                   # combined entry point -- both sprints
├── requirements.txt
├── .env                                # MySQL config (gitignored -- not committed)
├── data/
│   ├── students.csv, subjects.csv, marks.csv    # Sprint 2 sample dataset (147 students)
│   ├── raw/
│   │   ├── uci_data/                  # student-mat.csv, student-por.csv
│   │   └── oulad_data/                # OULAD CSVs (~453 MB, dominated by studentVle.csv)
│   └── processed/                     # per-dataset feature_matrix / risk_scores / personas CSVs
├── db/
│   ├── schema.sql                     # Sprint 2 MySQL schema
│   └── schema_risk.sql                # reserved, currently empty -- Sprint 3 reads models/CSVs
│                                         from disk directly, no DB involved
├── models/                            # trained artifacts (.joblib/.txt/.pt/.json), read by src/risk_service.py
├── notebooks/
│   ├── uci_notebooks/                 # EDA, feature engineering, training, inference
│   ├── oulad_notebooks/               # + GRU training/inference, catboost_info/ training logs
│   └── shared_notebooks/              # clustering/personas, shared charts, db/CLI integration
├── src/
│   ├── db_config.py                   # reads MySQL credentials from .env
│   ├── db_manager.py                  # connects to MySQL, creates schema, seeds CSVs
│   ├── queries.py                     # raw SQL query functions, one per report
│   ├── analytics.py                   # Pandas/NumPy stats + transforms on top of query results
│   ├── charts.py                      # matplotlib chart generation
│   ├── reports.py                     # CSV/PNG export with timestamped filenames
│   ├── exceptions.py                  # DataNotFoundError / StudentNotFoundError / InvalidCSVError
│   ├── cli.py                         # Sprint 2 terminal menu loop
│   └── risk_service.py                # Sprint 3 -- model loading, prediction, clustering, GRU
│                                         inference; reads models/ + data/processed/ from disk
└── reports/                           # exported CSV/PNG from either sprint land here
```

**Note on `src/`:** this is the flat, single-file layout `risk_service.py` was originally written in — everything Sprint 3 needs (model loading, tree-model prediction, K-Means clustering, and the GRU sequence model) lives in that one file rather than split into subpackages.

---

## Setup

### 1. Prerequisites

- Python 3.12
- MySQL Server 8.0+ ([download](https://dev.mysql.com/downloads/installer/)) — **required for Sprint 2 only**; Sprint 3 reads directly from `models/` and `data/` and needs no database at all
- The OULAD raw data already in `data/raw/oulad_data/` (~460 MB) plus `torch` for the GRU model — budget ~1 GB free disk

### 2. Create a virtual environment

```cmd
py -3.12 -m venv venv
venv\Scripts\activate        :: Windows
source venv/bin/activate     # macOS/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the MySQL database and user (Sprint 2 only)

Open a MySQL client (`mysql -u root -p`) and run:

```sql
CREATE DATABASE student_analytics CHARACTER SET utf8mb4;

CREATE USER 'analytics_user'@'localhost' IDENTIFIED BY 'your_strong_password';
GRANT ALL PRIVILEGES ON student_analytics.* TO 'analytics_user'@'localhost';
FLUSH PRIVILEGES;
```

### 5. Configure credentials

Create a `.env` file in the project root (gitignored, never committed):

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=analytics_user
DB_PASSWORD=your_strong_password
DB_NAME=student_analytics
```

Leave these blank if you only plan to use Sprint 3 — it reads from `models/`/`data/` and never opens a database connection.

---

## Usage

### CLI (Sprint 2)

```bash
python main.py
```

On first run, choose **option 1** to create the schema and load the sample CSVs. Then explore any of the reports:

```
==================================================
 STUDENT PERFORMANCE ANALYTICS CLI
==================================================
1. Load / Seed Data from CSV
2. Class Average Report (per subject)
3. Top/Bottom Performers
4. Subject-wise Weak Area Detection
5. Grade Distribution
6. Individual Student Report
7. Pivot Table (Subject vs Student)
8. Percentile Ranking
9. Subject Strengths (Best vs Weakest)
10. Improvement Leaderboard
11. Consistency Analysis
12. Outlier Detection
13. Class Comparison (Grade vs Grade)
14. Pass Rate Summary
15. Subject Top Performers
16. Export Last Report
0. Exit
--------------------------------------------------
```

Most reports will prompt `Filter by class/grade?` and/or `Filter by subject?` — leave blank for a school-wide view, or type a value (partial names like "math" work too).

### Streamlit UI (both sprints)

```bash
streamlit run streamlit_app.py
```

This opens a browser tab with a **Module** dropdown at the top of the sidebar:

- **Sprint 2 — Student Performance Analytics**: the same 15 reports as the CLI menu, plus **Load / Seed Data**. Filters are dropdowns instead of typed input, every chart renders inline, and each report has **Download CSV** / **Download PNG** buttons in place of the CLI's export prompt. Uses the same `.env` file as the CLI.
- **Sprint 3 — Risk Prediction**: the nine pages described in [Features](#sprint-3--risk-prediction) above. No `.env` / MySQL needed; everything reads from `models/` and `data/`.

---

## Using Your Own Data

### Sprint 2

Replace the CSVs in `data/` with your own, keeping the same columns:

| File | Required columns |
|---|---|
| `students.csv` | `name, roll_number, class_name` |
| `subjects.csv` | `subject_name` |
| `marks.csv` | `roll_number, subject_name, test_name, score, max_score, test_date` |

Then re-run option 1 from the menu. Existing rows (matched on `roll_number` / `subject_name` / student+subject+test combo) are skipped automatically, so it's safe to re-seed after adding new rows.

### Sprint 3

Swap in a different UCI-shaped or OULAD-shaped dataset under `data/raw/`, re-run the matching notebooks in `notebooks/` (`feature_eng_*` / `feature_engineering_*` → `model_training_*` / `model_gru_oulad` → `inference_*`) to regenerate `models/*.joblib` / `*.pt` and `data/processed/*.csv`, and the Streamlit pages will pick up the retrained artifacts automatically on next rerun — `src/risk_service.py` always reads whatever's currently on disk, no code changes needed.

---

## Known Gaps (worth knowing before you extend this)

- **No automated test suite yet.** No `tests/` directory currently exists in this project — every page and function has been verified manually rather than by an automated suite.
- **`db/schema_risk.sql` is an empty placeholder.** Sprint 3 doesn't use a database at all — it reads trained model files and processed CSVs directly off disk — so this file exists but has no content yet.

---

## License

Internal / educational project — add a license here if this will be shared publicly.
#   S t u d e n t - R i s k - P r e d i c t i o n - E n g i n e  
 