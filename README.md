# Student Performance Analytics Platform

A Python-based student performance analytics platform designed for teachers and academic advisors.

The project provides two interfaces:

- **CLI (Command-Line Interface)** — a menu-driven terminal application for generating student performance reports.
- **Streamlit Web UI** — an interactive browser-based interface with tables, charts, filters, and CSV/PNG downloads.

The system stores student, subject, and marks data in **MySQL** and uses **Pandas, NumPy, and Matplotlib** for analytics and visualization.

---

## Features

### Student Performance Analytics

- **Load / Seed Data** — Load students, subjects, and marks from CSV files into MySQL.
- **Class Average Report** — Calculate average scores for each subject.
- **Top/Bottom Performers** — Identify students with the highest and lowest average scores.
- **Weak Area Detection** — Identify subjects with low average scores or high failure rates.
- **Grade Distribution** — Analyze the distribution of scores across A–F grade bands.
- **Individual Student Report** — View a student's complete marks, average score, class average, z-score, and performance trend.
- **Pivot Table** — Generate a student × subject matrix containing average scores.
- **Percentile Ranking** — Calculate each student's percentile relative to the selected group.
- **Subject Strengths** — Identify each student's strongest and weakest subjects.
- **Improvement Leaderboard** — Analyze student score improvements or declines over time.
- **Consistency Analysis** — Measure how consistent students are in their performance.
- **Outlier Detection** — Detect students whose average scores significantly deviate from the group.
- **Class Comparison** — Compare average performance across different classes/grades.
- **Pass Rate Summary** — Calculate pass rates by subject or class/grade.
- **Subject Top Performers** — Identify the top-performing students for each subject.
- **Export Reports** — Export generated reports as CSV files and charts as PNG images.

### Filtering

Reports support filtering by:

- Class / Grade
- Subject
- Individual student
- Number of top/bottom performers
- Outlier z-score threshold
- Pass-rate grouping

Subject filtering also supports partial matching. For example:

```text
math
```

can resolve to:

```text
Mathematics
```

---

## Interfaces

### 1. Command-Line Interface

The CLI provides a menu-driven interface:

```text
==================================================
 STUDENT PERFORMANCE ANALYTICS CLI
==================================================
1. Load Data from CSV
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

Run the CLI with:

```bash
python main.py
```

On the first run, select:

```text
1. Load Data from CSV
```

to create the database tables and load the sample CSV data.

---

### 2. Streamlit Web Interface

The Streamlit interface provides the same analytics through an interactive browser UI.

Run:

```bash
streamlit run streamlit_app.py
```

The application provides pages for:

1. Load / Seed Data
2. Class Average Report
3. Top/Bottom Performers
4. Weak Area Detection
5. Grade Distribution
6. Individual Student Report
7. Pivot Table
8. Percentile Ranking
9. Subject Strengths
10. Improvement Leaderboard
11. Consistency Analysis
12. Outlier Detection
13. Class Comparison
14. Pass Rate Summary
15. Subject Top Performers

The Streamlit UI also provides:

- Interactive filters
- Data tables
- Matplotlib visualizations
- CSV download buttons
- PNG chart downloads
- Error handling for missing data and database connection problems

---

## Analytics

### Grade Bands

Scores are grouped into the following grade bands:

| Grade | Score Range |
|---|---:|
| A | 90–100 |
| B | 75–89 |
| C | 60–74 |
| D | 40–59 |
| F | 0–39 |

### Weak Subject Detection

A subject is identified as weak when either:

- Average score is below **55**, or
- Failure rate is above **25%**

### Pass Rate

The default passing score is:

```text
35
```

### Student Trend

Student performance trends are calculated using a simple linear regression slope with NumPy `polyfit`.

The trend is classified as:

- **Improving** — slope > 1.5
- **Declining** — slope < -1.5
- **Stable** — otherwise

### Z-Score

Individual student performance can be compared against the student's own class/grade using a z-score:

```text
z = (student_average - class_average) / class_standard_deviation
```

A student with a z-score below `-1` is flagged by the individual student report as:

```text
Consistently underperforming relative to class.
```

### Outlier Detection

Outlier detection uses student average scores and a configurable z-score threshold.

The default threshold is:

```text
2.0
```

The Streamlit UI allows the threshold to be adjusted between:

```text
0.5 – 5.0
```

---

## Visualizations

The project uses Matplotlib to generate:

- Bar charts
- Horizontal ranked bar charts
- Histograms
- Line charts
- Scatter plots
- Heatmaps
- Subject comparison charts
- Pass-rate charts
- Improvement charts
- Consistency charts
- Outlier charts

Charts can be displayed through the CLI or Streamlit interface and exported as PNG files.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| **Python** | Application logic and CLI |
| **MySQL** | Persistent storage for students, subjects, and marks |
| **Pandas** | Data manipulation, aggregation, pivot tables, and analysis |
| **NumPy** | Statistical calculations, z-scores, trends, and numerical operations |
| **Matplotlib** | Data visualization and chart generation |
| **Streamlit** | Interactive web interface |
| **mysql-connector-python** | Python-to-MySQL database connection |
| **python-dotenv** | Loading database credentials from `.env` |

---

## Project Architecture

The application follows a layered structure:

```text
CSV Files
    │
    ▼
Database Manager
    │
    ▼
MySQL Database
    │
    ▼
SQL Query Layer
    │
    ▼
Analytics Layer
    │
    ├── Statistical Analysis
    ├── Performance Analysis
    ├── Trend Analysis
    ├── Percentile Analysis
    ├── Outlier Detection
    └── Class Comparison
    │
    ▼
Presentation Layer
    │
    ├── CLI
    │
    └── Streamlit UI
    │
    ▼
Reports / Charts
```

---

## Project Structure

```text
student_analytics_cli/
│
├── .vscode/
│   └── launch.json
│
├── README.md
├── main.py
├── streamlit_app.py
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── students.csv
│   ├── subjects.csv
│   └── marks.csv
│
├── db/
│   └── schema.sql
│
├── src/
│   ├── __init__.py
│   ├── analytics.py
│   ├── charts.py
│   ├── cli.py
│   ├── db_config.py
│   ├── db_manager.py
│   ├── exceptions.py
│   ├── queries.py
│   └── reports.py
│
└── reports/
    └── exported CSV / PNG files
```

---

## File Responsibilities

### `main.py`

Main entry point for the CLI application.

Run with:

```bash
python main.py
```

---

### `streamlit_app.py`

Provides the Streamlit web interface.

It uses the existing backend modules:

```text
src/db_manager.py
src/queries.py
src/analytics.py
src/charts.py
src/reports.py
```

Run with:

```bash
streamlit run streamlit_app.py
```

---

### `src/db_manager.py`

Responsible for:

- MySQL connection
- Database initialization
- Schema creation
- CSV loading
- Duplicate handling
- Data validation
- Checking whether data exists

The CSV loaders also handle unknown student or subject references.

---

### `src/queries.py`

Contains the SQL query layer.

Responsibilities include:

- Getting available classes
- Getting available subjects
- Calculating class averages
- Calculating student averages
- Finding top/bottom performers
- Calculating subject failure rates
- Retrieving student marks
- Finding students
- Retrieving student scores over time

---

### `src/analytics.py`

Contains the data analysis and statistical logic.

Responsibilities include:

- Weak subject detection
- Grade-band calculation
- Z-score calculation
- Trend classification
- Pivot-table generation
- Class statistics
- Percentile ranking
- Improvement analysis
- Consistency analysis
- Outlier detection
- Class comparison
- Pass-rate calculation
- Subject ranking

---

### `src/charts.py`

Contains Matplotlib chart-generation functions.

Each chart function returns a Matplotlib `Figure`, allowing the same chart to be:

- Displayed in the application
- Exported as PNG

---

### `src/reports.py`

Responsible for report exports.

Supported formats:

```text
CSV
PNG
```

Exported files are stored in:

```text
reports/
```

Filenames include timestamps to prevent previous reports from being overwritten.

---

### `src/cli.py`

Contains the complete terminal interface, including:

- Menu handling
- User input
- Filters
- Report generation
- Error handling
- Export prompts

---

### `src/db_config.py`

Loads MySQL configuration from environment variables using `.env`.

Database credentials are not hardcoded in the source code.

---

### `src/exceptions.py`

Defines application-specific exceptions such as:

```text
DataNotFoundError
StudentNotFoundError
InvalidCSVError
```

---

## Database Design

The project uses three main MySQL tables:

```text
students
    │
    │ student_id
    ▼
marks
    │
    │ subject_id
    ▼
subjects
```

### Students

```text
students
├── student_id
├── name
├── roll_number
└── class_name
```

### Subjects

```text
subjects
├── subject_id
└── subject_name
```

### Marks

```text
marks
├── mark_id
├── student_id
├── subject_id
├── test_name
├── score
├── max_score
└── test_date
```

Foreign keys connect marks to students and subjects.

A unique constraint prevents duplicate records for the same:

```text
student + subject + test
```

Indexes are also created on:

```text
student_id
subject_id
```

to support query performance.

---

## Sample Dataset

The project includes three CSV files:

```text
data/
├── students.csv
├── subjects.csv
└── marks.csv
```

The sample dataset contains:

- **147 students**
- Grades **5th–10th**
- **4 subjects**
- **4 tests per subject**
- Approximately **2,352 mark records**

---

## Setup

### Prerequisites

Install the following:

- Python 3.12
- MySQL Server 8.0+
- Git

---

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd student_analytics_cli
```

---

### 2. Create a Virtual Environment

#### Windows

```cmd
py -3.12 -m venv venv
venv\Scripts\activate
```

#### macOS / Linux

```bash
python3.12 -m venv venv
source venv/bin/activate
```

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## MySQL Configuration

### 1. Create the Database

Open MySQL:

```bash
mysql -u root -p
```

Create the database:

```sql
CREATE DATABASE student_analytics CHARACTER SET utf8mb4;
```

Create a dedicated database user:

```sql
CREATE USER 'analytics_user'@'localhost'
IDENTIFIED BY 'your_strong_password';
```

Grant permissions:

```sql
GRANT ALL PRIVILEGES
ON student_analytics.*
TO 'analytics_user'@'localhost';

FLUSH PRIVILEGES;
```

---

### 2. Create `.env`

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=analytics_user
DB_PASSWORD=your_strong_password
DB_NAME=student_analytics
```

The `.env` file should remain private and should not be committed to GitHub.

---

## Running the Application

### CLI

Start the CLI:

```bash
python main.py
```

Select:

```text
1. Load Data from CSV
```

This creates the required database tables and loads:

```text
students.csv
subjects.csv
marks.csv
```

After the data is loaded, you can select any analytics report from the menu.

---

### Streamlit

Start the web application:

```bash
streamlit run streamlit_app.py
```

The application will open in your browser.

Use the sidebar to navigate between the available reports.

---

## Using Your Own Data

You can replace the sample CSV files with your own data.

### `students.csv`

Required columns:

```text
name
roll_number
class_name
```

Example:

```csv
name,roll_number,class_name
Rahul Sharma,101,10th
Priya Patil,102,10th
Amit Joshi,103,9th
```

---

### `subjects.csv`

Required column:

```text
subject_name
```

Example:

```csv
subject_name
Mathematics
Science
English
Social Science
```

---

### `marks.csv`

Required columns:

```text
roll_number
subject_name
test_name
score
max_score
test_date
```

Example:

```csv
roll_number,subject_name,test_name,score,max_score,test_date
101,Mathematics,Test 1,82,100,2025-01-10
101,Science,Test 1,76,100,2025-01-11
102,Mathematics,Test 1,91,100,2025-01-10
```

Then run:

```bash
python main.py
```

and select:

```text
1. Load Data from CSV
```

Existing records are skipped automatically when duplicate constraints are encountered.

---

## Error Handling

The application includes error handling for common situations such as:

- Missing CSV columns
- Invalid CSV files
- Missing students
- Missing data
- Unknown student references
- Unknown subject references
- Duplicate database records
- MySQL connection errors
- Invalid CLI input
- Unexpected application errors

The CLI contains a final error guard so that an unexpected exception does not terminate the entire menu loop.

The Streamlit application displays errors directly in the web interface.

---

## Exporting Reports

### CLI

After generating a report, the CLI asks:

```text
Export this report? (y/n):
```

If `y` is selected, the report can be exported as:

```text
CSV
PNG
```

depending on whether the report contains a table and/or chart.

---

### Streamlit

The Streamlit interface provides:

```text
Download CSV
Download PNG
```

buttons for supported reports.

Exported files are saved to:

```text
reports/
```

with timestamped filenames in the CLI.

---

## Example Use Cases

This platform can help teachers and academic advisors answer questions such as:

- What is the average score for each subject?
- Which students have the highest or lowest averages?
- Which subjects have the highest failure rates?
- How are scores distributed across grade bands?
- How is a particular student's performance changing over time?
- How does a student's performance compare with their class?
- Which students are in the top percentile?
- Which subjects are individual students strongest or weakest in?
- Which students have improved the most?
- Which students have inconsistent performance?
- Which students are statistical outliers?
- How does performance differ between grades?
- What is the pass rate for each subject?
- Who are the top performers in each subject?

---

## Future Improvements

Potential future extensions include:

- Automated unit and integration tests
- Authentication and role-based access
- Additional statistical analysis
- More advanced dashboards
- Database query optimization
- Automated report scheduling
- Cloud deployment
- Student progress notifications
- Historical performance tracking
- Additional visualization options

---

## License

Internal / educational project.

If this project is released publicly, add an appropriate open-source license.
