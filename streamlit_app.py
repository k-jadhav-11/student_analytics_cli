"""
streamlit_app.py — Streamlit UI for the Student Performance Analytics platform.

This is a NEW presentation layer only. It imports src/db_manager.py,
src/queries.py, src/analytics.py, src/charts.py, src/reports.py exactly as
they are — none of that code was touched. src/cli.py and main.py still work
unchanged, so the terminal CLI is not removed, just joined by a second way
to use the same backend.

Run with:
    streamlit run streamlit_app.py
"""
import io
import os

import pandas as pd
import streamlit as st

from src import db_manager, queries, analytics, charts
from src.exceptions import InvalidCSVError, DataNotFoundError, StudentNotFoundError

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "reports")

st.set_page_config(page_title="Student Performance Analytics", layout="wide")

# --------------------------------------------------------------- connection
# A single MySQL connection is cached for the session (st.cache_resource),
# and re-pinged/reconnected on each rerun since Streamlit can idle long
# enough for MySQL to drop the connection.


@st.cache_resource
def _open_connection():
    db_manager.init_db()
    return db_manager.get_connection()


def get_conn():
    conn = _open_connection()
    try:
        conn.ping(reconnect=True, attempts=3, delay=1)
    except Exception:
        _open_connection.clear()
        conn = _open_connection()
    return conn


# ------------------------------------------------------------------ helpers
def show_table(df: pd.DataFrame) -> None:
    if df is None or df.empty:
        st.info("No data.")
    else:
        st.dataframe(df, width="stretch")


def class_filter(conn, key: str):
    classes = queries.get_available_classes(conn)
    if not classes:
        return None
    choice = st.selectbox("Class / grade", ["All classes"] + classes, key=key)
    return None if choice == "All classes" else choice


def subject_filter(conn, key: str):
    subjects = queries.get_available_subjects(conn)
    if not subjects:
        return None
    choice = st.selectbox("Subject", ["Overall (all subjects)"] + subjects, key=key)
    return None if choice == "Overall (all subjects)" else choice


def export_buttons(df: pd.DataFrame, fig, name_hint: str, key_prefix: str) -> None:
    """CSV/PNG download buttons, replacing the CLI's 'Export this report? (y/n)' prompt."""
    col1, col2 = st.columns(2)
    if df is not None and not df.empty:
        col1.download_button(
            "Download CSV",
            df.to_csv(index=False).encode("utf-8"),
            file_name=f"{name_hint}.csv",
            mime="text/csv",
            key=f"{key_prefix}_csv",
        )
    if fig is not None:
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
        col2.download_button(
            "Download PNG",
            buf.getvalue(),
            file_name=f"{name_hint}.png",
            mime="image/png",
            key=f"{key_prefix}_png",
        )


def require_data(conn) -> bool:
    if not db_manager.has_data(conn):
        st.warning("No data found yet. Go to **Load / Seed Data** first.")
        return False
    return True


# --------------------------------------------------------------------- pages
def page_seed_data(conn):
    st.header("Load / Seed Data from CSV")
    st.write(
        "Loads `data/students.csv`, `data/subjects.csv`, and `data/marks.csv` into MySQL. "
        "Existing rows are skipped automatically, so it's safe to re-run after adding new rows."
    )
    if st.button("Seed / Reload Data", type="primary"):
        try:
            summary = db_manager.seed_all(conn, DATA_DIR)
            st.success("Seeding complete.")
            st.json(summary)
        except (InvalidCSVError, FileNotFoundError) as e:
            st.error(f"Error loading data: {e}")


def page_class_average(conn):
    st.header("Class Average Report (per subject)")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "avg_class")
    df = queries.get_class_average_by_subject(conn, class_name=class_name)
    label = class_name or "All Classes"

    show_table(df)
    if not df.empty:
        fig = charts.plot_class_average_bar(df, title=f"Class Average by Subject — {label}")
        st.pyplot(fig)
        export_buttons(df, fig, f"class_average_{label}", "avg")


def page_top_bottom(conn):
    st.header("Top/Bottom Performers")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "tb_class")
    subject = subject_filter(conn, "tb_subject")
    n = st.number_input("How many top/bottom students to show?", min_value=1, max_value=50, value=5)

    top, bottom = queries.get_top_bottom_students(conn, n=int(n), subject=subject, class_name=class_name)
    if top.empty:
        st.info("No matching data found.")
        return

    label = class_name or "All Classes"
    st.subheader(f"Top {n} — {label}" + (f" ({subject})" if subject else ""))
    show_table(top)
    st.subheader(f"Bottom {n} — {label}" + (f" ({subject})" if subject else ""))
    show_table(bottom)

    title = f"Top/Bottom Performers — {label}" + (f" — {subject}" if subject else "")
    fig = charts.plot_ranked_bar(top, bottom, title=title)
    st.pyplot(fig)
    combined = pd.concat([top.assign(group="Top"), bottom.assign(group="Bottom")])
    export_buttons(combined, fig, f"top_bottom_{label}", "tb")


def page_weak_subjects(conn):
    st.header("Subject-wise Weak Area Detection")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "weak_class")

    avg_df = queries.get_class_average_by_subject(conn, class_name=class_name)
    fail_df = queries.get_subject_failure_rates(conn, pass_mark=35, class_name=class_name)
    weak_df = analytics.identify_weak_subjects(avg_df, fail_df)
    label = class_name or "All Classes"

    show_table(weak_df)
    if not weak_df.empty:
        fig = charts.plot_weak_subjects(weak_df, title=f"Subject Averages — {label} (Weak Subjects Highlighted)")
        st.pyplot(fig)
        export_buttons(weak_df, fig, f"weak_subjects_{label}", "weak")


def page_grade_distribution(conn):
    st.header("Grade Distribution")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "grade_class")
    subject = subject_filter(conn, "grade_subject")

    scores_df = queries.get_all_scores(conn, subject=subject, class_name=class_name)
    if scores_df.empty:
        st.info("No matching data found.")
        return

    label = class_name or "All Classes"
    band_counts = analytics.compute_grade_bands(scores_df["score"].values)
    band_df = band_counts.reset_index()
    band_df.columns = ["grade_band", "count"]
    show_table(band_df)

    title = f"Grade Distribution — {label}" + (f" — {subject}" if subject else "")
    fig = charts.plot_grade_histogram(scores_df["score"].values, title=title)
    st.pyplot(fig)
    export_buttons(band_df, fig, f"grade_distribution_{label}", "grade")


def page_student_report(conn):
    st.header("Individual Student Report")
    if not require_data(conn):
        return
    search_term = st.text_input("Enter student name or roll number")
    if not search_term:
        return

    matches = queries.find_student(conn, search_term)
    if matches.empty:
        st.info(f"No student found matching '{search_term}'.")
        return

    if len(matches) > 1:
        st.write("Multiple matches found — pick one:")
        options = {
            f"{row['name']} ({row['roll_number']}, Class {row['class_name']})": row
            for _, row in matches.iterrows()
        }
        pick = st.selectbox("Student", list(options.keys()), key="student_pick")
        student = options[pick]
    else:
        student = matches.iloc[0]

    student_id = int(student["student_id"])
    scores_df = queries.get_student_scores_over_time(conn, student_id)
    if scores_df.empty:
        st.info(f"{student['name']} has no recorded marks yet.")
        return

    # Z-score is computed against the student's own class/grade, not the whole school.
    class_scores = queries.get_all_scores(conn, class_name=student["class_name"])
    stats = analytics.class_stats(class_scores["score"].values)
    student_avg = scores_df["score"].mean()
    zscore = analytics.compute_zscore(student_avg, stats["mean"], stats["std"])

    per_test = scores_df.groupby("test_name")["score"].mean().reindex(scores_df["test_name"].unique())
    trend = analytics.classify_trend(per_test.values)

    st.subheader(f"{student['name']} ({student['roll_number']}, Class {student['class_name']})")
    show_table(scores_df)

    c1, c2, c3 = st.columns(3)
    c1.metric("Student average", f"{student_avg:.2f}")
    c2.metric(f"Class {student['class_name']} average", f"{stats['mean']:.2f}")
    c3.metric("Z-score (vs own class)", zscore)
    st.write(f"**Trend:** {trend}")
    if zscore < -1:
        st.warning("Flag: Consistently underperforming relative to class.")

    trend_df = pd.DataFrame({"test_name": per_test.index, "score": per_test.values})
    fig = charts.plot_student_trend(trend_df, student["name"], stats["mean"])
    st.pyplot(fig)
    export_buttons(scores_df, fig, f"student_report_{student['roll_number']}", "student")


def page_pivot_table(conn):
    st.header("Pivot Table (Subject vs Student)")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "pivot_class")

    scores_df = queries.get_all_scores(conn, class_name=class_name)
    pivot = analytics.build_pivot_table(scores_df)
    label = class_name or "All Classes"

    pivot_out = pivot.reset_index()
    show_table(pivot_out)
    export_buttons(pivot_out, None, f"pivot_table_{label}", "pivot")


def page_percentile_ranking(conn):
    st.header("Percentile Ranking")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "pct_class")
    subject = subject_filter(conn, "pct_subject")

    avg_df = queries.get_student_averages(conn, subject=subject, class_name=class_name)
    if avg_df.empty:
        st.info("No matching data found.")
        return

    label = class_name or "All Classes"
    ranked = analytics.add_percentile_ranks(avg_df)
    show_table(ranked)

    title = f"Percentile Ranking — {label}" + (f" — {subject}" if subject else "")
    fig = charts.plot_percentile_ranks(ranked, title=title)
    st.pyplot(fig)
    export_buttons(ranked, fig, f"percentile_ranking_{label}", "pct")


def page_subject_strengths(conn):
    st.header("Subject Strengths (Best vs Weakest)")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "strength_class")

    scores_df = queries.get_all_scores(conn, class_name=class_name)
    if scores_df.empty:
        st.info("No matching data found.")
        return

    label = class_name or "All Classes"
    pivot = analytics.build_pivot_table(scores_df)
    strengths = analytics.find_subject_strengths(pivot)
    show_table(strengths)

    fig = charts.plot_subject_strengths(strengths, title=f"Subject Strengths — {label}")
    st.pyplot(fig)
    export_buttons(strengths, fig, f"subject_strengths_{label}", "strength")


def page_improvement(conn):
    st.header("Improvement Leaderboard")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "imp_class")
    subject = subject_filter(conn, "imp_subject")

    scores_df = queries.get_all_scores(conn, subject=subject, class_name=class_name)
    if scores_df.empty:
        st.info("No matching data found.")
        return

    label = class_name or "All Classes"
    improve_df = analytics.compute_improvement_by_student(scores_df)
    show_table(improve_df)

    title = f"Improvement Leaderboard — {label}" + (f" — {subject}" if subject else "")
    fig = charts.plot_improvement(improve_df, title=title)
    st.pyplot(fig)
    export_buttons(improve_df, fig, f"improvement_{label}", "imp")


def page_consistency(conn):
    st.header("Consistency Analysis")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "cons_class")
    subject = subject_filter(conn, "cons_subject")

    scores_df = queries.get_all_scores(conn, subject=subject, class_name=class_name)
    if scores_df.empty:
        st.info("No matching data found.")
        return

    label = class_name or "All Classes"
    cons_df = analytics.compute_consistency_by_student(scores_df)
    show_table(cons_df)

    title = f"Consistency — {label}" + (f" — {subject}" if subject else "")
    fig = charts.plot_consistency_scatter(cons_df, title=title)
    st.pyplot(fig)
    export_buttons(cons_df, fig, f"consistency_{label}", "cons")


def page_outlier_detection(conn):
    st.header("Outlier Detection")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "out_class")
    subject = subject_filter(conn, "out_subject")
    threshold = st.number_input("Outlier sensitivity (z-score threshold)", min_value=0.5, max_value=5.0, value=2.0, step=0.1)

    avg_df = queries.get_student_averages(conn, subject=subject, class_name=class_name)
    if avg_df.empty:
        st.info("No matching data found.")
        return

    label = class_name or "All Classes"
    full_df = analytics.add_zscore_column(avg_df)
    outliers = analytics.detect_outliers(avg_df, threshold=threshold)

    st.write(f"Threshold = {threshold}")
    if outliers.empty:
        st.info("No outliers found at this threshold.")
    else:
        show_table(outliers)

    title = f"Outlier Detection — {label}" + (f" — {subject}" if subject else "")
    fig = charts.plot_outliers_scatter(full_df, outliers, title=title)
    st.pyplot(fig)
    export_buttons(outliers, fig, f"outliers_{label}", "out")


def page_class_comparison(conn):
    st.header("Class Comparison (Grade vs Grade)")
    if not require_data(conn):
        return
    subject = subject_filter(conn, "cmp_subject")

    scores_df = queries.get_all_scores(conn, subject=subject)
    if scores_df.empty:
        st.info("No matching data found.")
        return

    overall = analytics.compare_classes(scores_df)
    by_subject = analytics.compare_classes_by_subject(scores_df)

    st.subheader("Overall Average")
    show_table(overall)
    st.subheader("By Subject")
    by_subject_out = by_subject.reset_index()
    show_table(by_subject_out)

    title = "Class vs Subject Comparison" + (f" — {subject}" if subject else "")
    fig = charts.plot_class_comparison_heatmap(by_subject, title=title)
    st.pyplot(fig)
    export_buttons(by_subject_out, fig, "class_comparison", "cmp")


def page_pass_rate(conn):
    st.header("Pass Rate Summary")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "pass_class")

    group_by = "subject"
    if not class_name:
        choice = st.radio("Group pass rate by", ["Subject", "Class/Grade"], horizontal=True)
        group_by = "subject" if choice == "Subject" else "class_name"

    scores_df = queries.get_all_scores(conn, class_name=class_name)
    if scores_df.empty:
        st.info("No matching data found.")
        return

    label = class_name or "All Classes"
    pass_df = analytics.compute_pass_rate(scores_df, pass_mark=35, group_by=group_by)
    show_table(pass_df)

    fig = charts.plot_pass_rate_bar(pass_df, title=f"Pass Rate — {label}")
    st.pyplot(fig)
    export_buttons(pass_df, fig, f"pass_rate_{label}", "pass")


def page_subject_top_performers(conn):
    st.header("Subject Top Performers")
    if not require_data(conn):
        return
    class_name = class_filter(conn, "stp_class")
    top_n = st.number_input("How many top performers per subject?", min_value=1, max_value=20, value=1)

    scores_df = queries.get_all_scores(conn, class_name=class_name)
    if scores_df.empty:
        st.info("No matching data found.")
        return

    label = class_name or "All Classes"
    top_df = analytics.rank_subject_performers(scores_df, top_n=int(top_n))
    show_table(top_df)

    fig = charts.plot_subject_top_performers(top_df, title=f"Top Performers by Subject — {label}")
    st.pyplot(fig)
    export_buttons(top_df, fig, f"subject_top_performers_{label}", "stp")


PAGES = {
    "Load / Seed Data": page_seed_data,
    "Class Average Report": page_class_average,
    "Top/Bottom Performers": page_top_bottom,
    "Weak Area Detection": page_weak_subjects,
    "Grade Distribution": page_grade_distribution,
    "Individual Student Report": page_student_report,
    "Pivot Table": page_pivot_table,
    "Percentile Ranking": page_percentile_ranking,
    "Subject Strengths": page_subject_strengths,
    "Improvement Leaderboard": page_improvement,
    "Consistency Analysis": page_consistency,
    "Outlier Detection": page_outlier_detection,
    "Class Comparison": page_class_comparison,
    "Pass Rate Summary": page_pass_rate,
    "Subject Top Performers": page_subject_top_performers,
}


def main():
    st.sidebar.title("Student Performance Analytics")
    choice = st.sidebar.radio("Report", list(PAGES.keys()))

    try:
        conn = get_conn()
    except Exception as e:
        st.error(
            "Could not connect to MySQL. Check your `.env` (DB_HOST/DB_PORT/DB_USER/"
            f"DB_PASSWORD/DB_NAME) and that MySQL is running.\n\nDetails: {e}"
        )
        return

    try:
        PAGES[choice](conn)
    except (DataNotFoundError, StudentNotFoundError) as e:
        st.error(str(e))
    except Exception as e:  # last-resort guard so the app never hard-crashes
        st.error(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
