# Student Performance Analytics CLI

A terminal-based tool for teachers to analyze student marks across subjects, tests, and grades — built on **Python, MySQL, Pandas, NumPy, and Matplotlib**.

Teachers often have student marks scattered across spreadsheets with no easy way to spot trends, weak subjects, or at-risk students. This tool centralizes that data into a proper relational database and gives instant, query-based insights and visual reports — all from a simple terminal menu, no web app or GUI required.

---

## Features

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

**Chart types:** bar, horizontal/ranked bar, diverging bar, histogram, line, scatter, and heatmap — 7 different visualization types across the 15 reports, not just one chart style reused everywhere.

Included sample dataset: **147 students across grades 5th–10th**, 4 subjects, 4 tests each (~2,352 mark records).

---

## Tech Stack

| Tool | Role |
|---|---|
| **MySQL** | Stores students, subjects, and marks; JOIN + GROUP BY queries for aggregation |
| **Pandas** | SQL → DataFrame conversion, pivot tables, CSV read/write |
| **NumPy** | Mean, std dev, z-scores, trend detection (`polyfit`), grade-band binning |
| **Matplotlib** | Bar charts, histograms, line charts, saved as PNG |
| **Core Python** | Menu-driven CLI, input validation, error handling |
| **python-dotenv** | Loads MySQL credentials from `.env` (never hardcoded) |

---

## Project Structure

```
student_analytics_cli/
├── data/
│   ├── students.csv          # 147 students, grades 5th–10th
│   ├── subjects.csv          # Mathematics, Science, English, History
│   └── marks.csv             # ~2,3352 mark records
├── db/
│   └── schema.sql            # MySQL schema: students, subjects, marks tables
├── src/
│   ├── db_config.py          # Reads MySQL credentials from .env
│   ├── db_manager.py         # Connects to MySQL, creates schema, seeds CSVs
│   ├── queries.py            # All SQL queries (returns pandas DataFrames)
│   ├── analytics.py          # Statistics: averages, z-scores, trends, outliers, pivot
│   ├── charts.py             # Matplotlib chart generation
│   ├── reports.py            # CSV/PNG export to reports/
│   ├── cli.py                # Menu loop tying everything together
│   └── exceptions.py         # Custom error types
├── reports/                  # Exported CSV/PNG files land here
├── main.py                   # Entry point — run this file
├── requirements.txt

```

---

## Setup

### 1. Prerequisites

- Python 3.12
- MySQL Server 8.0+ ([download](https://dev.mysql.com/downloads/installer/))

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

### 4. Create the MySQL database and user

Open a MySQL client (`mysql -u root -p`) and run:

```sql
CREATE DATABASE student_analytics CHARACTER SET utf8mb4;
CREATE DATABASE student_analytics_test CHARACTER SET utf8mb4;   -- used by the test suite

CREATE USER 'analytics_user'@'localhost' IDENTIFIED BY 'your_strong_password';
GRANT ALL PRIVILEGES ON student_analytics.* TO 'analytics_user'@'localhost';
GRANT ALL PRIVILEGES ON student_analytics_test.* TO 'analytics_user'@'localhost';
FLUSH PRIVILEGES;
```

### 5. Configure credentials

```bash
cp .env.example .env
```
Edit `.env` with your real values:
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=analytics_user
DB_PASSWORD=your_strong_password
DB_NAME=student_analytics
```
`.env` is gitignored — your credentials never get committed.

---

## Usage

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

---
## Streamlit UI (alternative to the CLI)

The same backend (`db_manager`, `queries`, `analytics`, `charts`) now also powers a
Streamlit web UI — `streamlit_app.py`, at the project root. It's a second, additional
presentation layer: `main.py` / `src/cli.py` are unchanged and still work exactly as
before.

```bash
streamlit run streamlit_app.py
```

## Running Tests

```bash
pytest -v
```

Tests run against a separate `student_analytics_test` database (created in Setup step 4) so your real data is never touched. Each test resets its own schema before running.

---

## Using Your Own Data

Replace the CSVs in `data/` with your own, keeping the same columns:

| File | Required columns |
|---|---|
| `students.csv` | `name, roll_number, class_name` |
| `subjects.csv` | `subject_name` |
| `marks.csv` | `roll_number, subject_name, test_name, score, max_score, test_date` |

Then re-run option 1 from the menu. Existing rows (matched on `roll_number` / `subject_name` / student+subject+test combo) are skipped automatically, so it's safe to re-seed after adding new rows.

---

## License

Internal / educational project — add a license here if this will be shared publicly.
