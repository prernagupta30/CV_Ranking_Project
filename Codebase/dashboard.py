"""
Resume Ranking Dashboard - Streamlit
Reads CSV from main.py and shows filters, charts, candidate cards.
Run: streamlit run dashboard.py
"""

import os
import re
import streamlit as st
import pandas as pd
import altair as alt

# Page Config
st.set_page_config(
    page_title="Resume Ranking Dashboard",
    page_icon="chart_with_upwards_trend",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .main-header h1 {
        color: white !important;
        margin: 0 !important;
        font-size: 1.8rem !important;
    }
    .main-header p {
        color: rgba(255,255,255,0.85);
        margin: 0.3rem 0 0 0;
        font-size: 0.95rem;
    }
    div[data-testid="stMetric"] {
        background: #f8f9fc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1rem 1.2rem;
    }
    div[data-testid="stMetric"] label {
        color: #64748b !important;
        font-size: 0.85rem !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        font-size: 1.6rem !important;
        font-weight: 700 !important;
        color: #1e293b !important;
    }
    .skill-yes {
        display: inline-block;
        background: #dcfce7;
        color: #166534;
        padding: 2px 10px;
        border-radius: 12px;
        margin: 2px 3px;
        font-size: 0.82rem;
    }
    .skill-no {
        display: inline-block;
        background: #fee2e2;
        color: #991b1b;
        padding: 2px 10px;
        border-radius: 12px;
        margin: 2px 3px;
        font-size: 0.82rem;
    }
    .feedback-section {
        background: #f8fafc;
        border-left: 3px solid #667eea;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.5rem 0;
        font-size: 0.92rem;
        line-height: 1.5;
    }
    .feedback-strength {
        background: #f0fdf4;
        border-left: 3px solid #16a34a;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.5rem 0;
        font-size: 0.92rem;
        line-height: 1.5;
    }
    .feedback-weakness {
        background: #fef2f2;
        border-left: 3px solid #dc2626;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.5rem 0;
        font-size: 0.92rem;
        line-height: 1.5;
    }
    .feedback-advice {
        background: #eff6ff;
        border-left: 3px solid #2563eb;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.5rem 0;
        font-size: 0.92rem;
        line-height: 1.5;
    }
    .candidate-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    section[data-testid="stSidebar"] {
        background: #f8f9fc;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# Helper Functions

def get_grade(score):
    """Return grade based on score"""
    if score >= 8.0:
        return "EXCELLENT"
    elif score >= 6.0:
        return "GOOD"
    elif score >= 4.0:
        return "MODERATE"
    elif score >= 2.0:
        return "WEAK"
    return "POOR"


def get_grade_emoji(score):
    """Return grade with color indicator"""
    if score >= 8.0:
        return "[GREEN] EXCELLENT"
    elif score >= 6.0:
        return "[BLUE] GOOD"
    elif score >= 4.0:
        return "[YELLOW] MODERATE"
    elif score >= 2.0:
        return "[ORANGE] WEAK"
    return "[RED] POOR"


def parse_skills_summary(summary):
    """Parse skills summary string into matched and missing lists"""
    matched = []
    missing = []
    if not summary or pd.isna(summary):
        return matched, missing

    yes_match = re.search(
        r"YES\s*\(\d+/\d+\):\s*(.*?)(?:\.\s*NO:|$)", summary
    )
    no_match = re.search(r"NO:\s*(.*?)$", summary)

    if yes_match:
        yes_text = yes_match.group(1).strip()
        if yes_text and yes_text.lower() != "none":
            matched = [s.strip() for s in yes_text.split(";") if s.strip()]

    if no_match:
        no_text = no_match.group(1).strip()
        if no_text:
            missing = [s.strip() for s in no_text.split(";") if s.strip()]

    return matched, missing


def render_skills_badges(matched, missing):
    """Create HTML badges for matched and missing skills"""
    html = ""
    for s in matched:
        html += '<span class="skill-yes">[YES] ' + s + '</span> '
    for s in missing:
        html += '<span class="skill-no">[NO] ' + s + '</span> '
    return html


def safe_get(row, *col_names, default="Not available"):
    """Try multiple column names, return first found value"""
    for col in col_names:
        val = row.get(col, None)
        if val is not None and not (isinstance(val, float) and pd.isna(val)):
            return val
    return default


def safe_get_num(row, *col_names, default=0.0):
    """Try multiple column names for numeric values"""
    for col in col_names:
        val = row.get(col, None)
        if val is not None:
            try:
                return float(val)
            except (ValueError, TypeError):
                continue
    return default


def short_name(filename):
    """Convert filename to short display name"""
    name = filename.replace(".pdf", "")
    name = name.replace(".docx", "")
    name = name.replace("_resume", "")
    name = name.replace("_", " ")
    return name.title()


# Grade colors for charts
GRADE_COLORS = {
    "EXCELLENT": "#16a34a",
    "GOOD": "#2563eb",
    "MODERATE": "#d97706",
    "WEAK": "#ea580c",
    "POOR": "#dc2626",
}
GRADE_ORDER = ["EXCELLENT", "GOOD", "MODERATE", "WEAK", "POOR"]


# Load Data
CSV_PATH = os.path.join(
    os.path.dirname(__file__), ".", "results", "resume_rankings.csv"
)

if not os.path.exists(CSV_PATH):
    st.markdown("""
    <div class="main-header">
        <h1>Resume Ranking Dashboard</h1>
        <p>No results found yet</p>
    </div>
    """, unsafe_allow_html=True)
    st.error(
        "**No results CSV found.** Run the ranking pipeline first:\n\n"
        "```bash\ncd try_ranking\npython main.py\n```\n\n"
        "Expected file: " + os.path.abspath(CSV_PATH)
    )
    st.stop()

df = pd.read_csv(CSV_PATH)

# Normalize column names for both old and new CSV formats
COLUMN_RENAMES = {
    "LLM 1 Score (flan-t5-small)": "LLM 1 Score",
    "LLM 2 Score (flan-t5-base)": "LLM 2 Score",
    "LLM 1 Score (Normalized)": "LLM 1 Normalized",
    "LLM 2 Score (Normalized)": "LLM 2 Normalized",
    "LLM 1 Matched Skills": "LLM 1 Matched Skills",
    "LLM 2 Matched Skills": "LLM 2 Matched Skills",
}

for old_name, new_name in COLUMN_RENAMES.items():
    if old_name in df.columns and new_name not in df.columns:
        df.rename(columns={old_name: new_name}, inplace=True)

# Make sure numeric columns are numeric
for col in ["Final Score", "LLM 1 Score", "LLM 2 Score",
            "LLM 1 Normalized", "LLM 2 Normalized"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Add grade column
if "Final Score" in df.columns:
    df["Grade"] = df["Final Score"].apply(get_grade)

# Get model names from CSV
llm1_name = "LLM 1"
llm2_name = "LLM 2"
if "LLM 1 Model" in df.columns and len(df) > 0:
    llm1_name = str(df["LLM 1 Model"].iloc[0])
elif any("flan-t5-small" in str(c) for c in df.columns):
    llm1_name = "flan-t5-small"
if "LLM 2 Model" in df.columns and len(df) > 0:
    llm2_name = str(df["LLM 2 Model"].iloc[0])
elif any("flan-t5-base" in str(c) for c in df.columns):
    llm2_name = "flan-t5-base"

# Check which feedback columns exist
has_strengths = "Strengths" in df.columns
has_weaknesses = "Weaknesses" in df.columns
has_feedback = "Personalized Feedback" in df.columns


# Sidebar Filters
with st.sidebar:
    st.markdown("## Filters")

    score_range = st.slider(
        "Final Score Range",
        min_value=0.0,
        max_value=10.0,
        value=(0.0, 10.0),
        step=0.5,
    )

    grade_options = ["All"] + GRADE_ORDER
    selected_grade = st.selectbox("Grade Filter", grade_options)

    search_query = st.text_input(
        "Search Candidate",
        placeholder="Type a name or filename...",
    )

    sort_options = {
        "Rank (Best First)": ("Rank", True),
        "Rank (Worst First)": ("Rank", False),
        "Score (Highest First)": ("Final Score", False),
        "Score (Lowest First)": ("Final Score", True),
        "Name (A-Z)": ("Resume File", True),
        "Name (Z-A)": ("Resume File", False),
    }
    sort_choice = st.selectbox("Sort By", list(sort_options.keys()))

    st.markdown("---")

    st.markdown("## Models Used")
    st.markdown("**LLM 1:** " + llm1_name)
    st.markdown("**LLM 2:** " + llm2_name)

    st.markdown("---")

    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download CSV",
        data=csv_data,
        file_name="resume_rankings.csv",
        mime="text/csv",
    )


# Apply Filters
filtered_df = df.copy()

filtered_df = filtered_df[
    (filtered_df["Final Score"] >= score_range[0])
    & (filtered_df["Final Score"] <= score_range[1])
]

if selected_grade != "All":
    filtered_df = filtered_df[filtered_df["Grade"] == selected_grade]

if search_query:
    filtered_df = filtered_df[
        filtered_df["Resume File"]
        .str.contains(search_query, case=False, na=False)
    ]

sort_col, sort_asc = sort_options[sort_choice]
filtered_df = filtered_df.sort_values(sort_col, ascending=sort_asc)


# Main Content - Header
st.markdown(
    '<div class="main-header">'
    '<h1>Resume Ranking Dashboard</h1>'
    '<p>Powered by ' + llm1_name + ' + ' + llm2_name + ' via Ollama | '
    + str(len(df)) + ' candidates evaluated</p>'
    '</div>',
    unsafe_allow_html=True
)


# Metrics Row
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Candidates", len(df))
with col2:
    st.metric("Highest Score", str(round(df['Final Score'].max(), 1)) + "/10")
with col3:
    st.metric("Average Score", str(round(df['Final Score'].mean(), 1)) + "/10")
with col4:
    score_min = round(df['Final Score'].min(), 1)
    score_max = round(df['Final Score'].max(), 1)
    st.metric("Score Range", str(score_min) + " - " + str(score_max))

st.markdown("")


# Tabs for different views
tab_overview, tab_feedback, tab_compare = st.tabs([
    "Overview & Rankings",
    "Feedback & Analysis",
    "LLM Comparison",
])


# TAB 1: Overview & Rankings
with tab_overview:

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("### Final Scores by Candidate")

        if len(filtered_df) > 0:
            chart_df = filtered_df[["Resume File", "Final Score"]].copy()
            chart_df["Grade"] = chart_df["Final Score"].apply(get_grade)
            chart_df["Candidate"] = chart_df["Resume File"].apply(short_name)

            bar_chart = (
                alt.Chart(chart_df)
                .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X(
                        "Candidate:N",
                        sort=alt.EncodingSortField(
                            field="Final Score", order="descending"
                        ),
                        axis=alt.Axis(labelAngle=-30, title=None),
                    ),
                    y=alt.Y(
                        "Final Score:Q",
                        scale=alt.Scale(domain=[0, 10.5]),
                        title="Score (0-10)",
                    ),
                    color=alt.Color(
                        "Grade:N",
                        scale=alt.Scale(
                            domain=GRADE_ORDER,
                            range=[GRADE_COLORS[g] for g in GRADE_ORDER],
                        ),
                        legend=alt.Legend(title="Grade"),
                    ),
                    tooltip=[
                        alt.Tooltip("Resume File:N", title="File"),
                        alt.Tooltip(
                            "Final Score:Q", title="Score", format=".1f"
                        ),
                        alt.Tooltip("Grade:N", title="Grade"),
                    ],
                )
                .properties(height=350)
            )

            text = (
                alt.Chart(chart_df)
                .mark_text(dy=-10, fontSize=12, fontWeight="bold")
                .encode(
                    x=alt.X(
                        "Candidate:N",
                        sort=alt.EncodingSortField(
                            field="Final Score", order="descending"
                        ),
                    ),
                    y=alt.Y("Final Score:Q"),
                    text=alt.Text("Final Score:Q", format=".1f"),
                )
            )

            st.altair_chart(bar_chart + text, use_container_width=True)
        else:
            st.info("No candidates match the current filters.")

    with chart_col2:
        st.markdown("### Grade Distribution")

        if len(filtered_df) > 0:
            grade_counts = (
                filtered_df["Grade"]
                .value_counts()
                .reindex(GRADE_ORDER, fill_value=0)
                .reset_index()
            )
            grade_counts.columns = ["Grade", "Count"]

            pie_chart = (
                alt.Chart(grade_counts[grade_counts["Count"] > 0])
                .mark_arc(innerRadius=50, cornerRadius=4)
                .encode(
                    theta=alt.Theta("Count:Q"),
                    color=alt.Color(
                        "Grade:N",
                        scale=alt.Scale(
                            domain=GRADE_ORDER,
                            range=[GRADE_COLORS[g] for g in GRADE_ORDER],
                        ),
                        legend=alt.Legend(title="Grade"),
                    ),
                    tooltip=[
                        alt.Tooltip("Grade:N"),
                        alt.Tooltip("Count:Q"),
                    ],
                )
                .properties(height=350)
            )

            st.altair_chart(pie_chart, use_container_width=True)

    # Rankings Table
    st.markdown("### Rankings Table")

    display_cols = ["Rank", "Resume File", "Final Score"]
    if "LLM 1 Score" in filtered_df.columns:
        display_cols.append("LLM 1 Score")
    if "LLM 2 Score" in filtered_df.columns:
        display_cols.append("LLM 2 Score")
    display_cols.append("Grade")

    table_df = filtered_df[display_cols].copy()

    col_config = {
        "Rank": st.column_config.NumberColumn("Rank", width="small"),
        "Resume File": st.column_config.TextColumn(
            "Candidate", width="large"
        ),
        "Final Score": st.column_config.ProgressColumn(
            "Final Score",
            min_value=0,
            max_value=10,
            format="%.1f/10",
        ),
        "Grade": st.column_config.TextColumn("Grade", width="small"),
    }

    if "LLM 1 Score" in table_df.columns:
        col_config["LLM 1 Score"] = st.column_config.NumberColumn(
            "LLM 1 (" + llm1_name + ")", format="%.1f"
        )
    if "LLM 2 Score" in table_df.columns:
        col_config["LLM 2 Score"] = st.column_config.NumberColumn(
            "LLM 2 (" + llm2_name + ")", format="%.1f"
        )

    st.dataframe(
        table_df,
        use_container_width=True,
        hide_index=True,
        column_config=col_config,
    )

    if len(filtered_df) != len(df):
        st.caption(
            "Showing " + str(len(filtered_df)) + " of " + str(len(df)) +
            " candidates (filters applied)"
        )


# TAB 2: Feedback & Analysis
with tab_feedback:

    st.markdown("### Candidate Feedback & Analysis")
    st.markdown("Strengths, weaknesses, and personalised feedback for each candidate.")

    if not (has_strengths or has_weaknesses or has_feedback):
        st.warning(
            "No feedback columns found in the CSV. "
            "Re-run python main.py to generate feedback."
        )
    else:
        for idx, row in filtered_df.iterrows():
            score = row.get("Final Score", 0)
            rank = row.get("Rank", "?")
            filename = row.get("Resume File", "Unknown")
            grade_badge = get_grade_emoji(score)

            st.markdown("---")
            st.markdown(
                "#### #" + str(rank) + " | " + filename + " | " +
                str(round(score, 1)) + "/10 " + grade_badge
            )

            # Score metrics row
            sc1, sc2, sc3 = st.columns(3)
            with sc1:
                st.metric("Final Score", str(round(score, 1)) + "/10")
            with sc2:
                llm1_s = safe_get_num(row, "LLM 1 Score")
                st.metric("LLM 1 (" + llm1_name + ")", str(round(llm1_s, 1)) + "/10")
            with sc3:
                llm2_s = safe_get_num(row, "LLM 2 Score")
                st.metric("LLM 2 (" + llm2_name + ")", str(round(llm2_s, 1)) + "/10")

            # Skills badges
            sk1, sk2 = st.columns(2)
            with sk1:
                llm1_summary = safe_get(row, "LLM 1 Matched Skills", default="")
                if llm1_summary:
                    m1, x1 = parse_skills_summary(str(llm1_summary))
                    badges = render_skills_badges(m1, x1)
                    if badges:
                        st.markdown("**LLM 1 Skills (" + llm1_name + ")**")
                        st.markdown(badges, unsafe_allow_html=True)

            with sk2:
                llm2_summary = safe_get(row, "LLM 2 Matched Skills", default="")
                if llm2_summary:
                    m2, x2 = parse_skills_summary(str(llm2_summary))
                    badges = render_skills_badges(m2, x2)
                    if badges:
                        st.markdown("**LLM 2 Skills (" + llm2_name + ")**")
                        st.markdown(badges, unsafe_allow_html=True)

            # Strengths & Weaknesses side by side
            fb1, fb2 = st.columns(2)

            with fb1:
                strengths = safe_get(row, "Strengths")
                if strengths and strengths != "Not available":
                    st.markdown("**Strengths**")
                    st.markdown(
                        '<div class="feedback-strength">' + strengths + '</div>',
                        unsafe_allow_html=True,
                    )

            with fb2:
                weaknesses = safe_get(row, "Weaknesses")
                if weaknesses and weaknesses != "Not available":
                    st.markdown("**Weaknesses**")
                    st.markdown(
                        '<div class="feedback-weakness">' + weaknesses + '</div>',
                        unsafe_allow_html=True,
                    )

            # Personalized Feedback - full width
            feedback = safe_get(row, "Personalized Feedback")
            if feedback and feedback != "Not available":
                st.markdown("**Personalized Feedback**")
                st.markdown(
                    '<div class="feedback-advice">' + feedback + '</div>',
                    unsafe_allow_html=True,
                )

            # Assessments
            a1, a2 = st.columns(2)
            with a1:
                abs_assess = safe_get(row, "Absolute Assessment")
                if abs_assess and abs_assess != "Not available":
                    st.markdown("**Absolute Assessment**")
                    st.caption(abs_assess)
            with a2:
                rel_assess = safe_get(row, "Relative Assessment")
                if rel_assess and rel_assess != "Not available":
                    st.markdown("**Relative Assessment**")
                    st.caption(rel_assess)


# TAB 3: LLM Comparison
with tab_compare:

    st.markdown("### LLM Score Comparison")

    if (
        len(filtered_df) > 0
        and "LLM 1 Score" in filtered_df.columns
        and "LLM 2 Score" in filtered_df.columns
    ):
        compare_df = filtered_df[
            ["Resume File", "LLM 1 Score", "LLM 2 Score"]
        ].copy()

        compare_df["Candidate"] = compare_df["Resume File"].apply(short_name)

        melted = compare_df.melt(
            id_vars=["Resume File", "Candidate"],
            value_vars=["LLM 1 Score", "LLM 2 Score"],
            var_name="Model",
            value_name="Score",
        )

        melted["Model"] = melted["Model"].replace({
            "LLM 1 Score": llm1_name,
            "LLM 2 Score": llm2_name,
        })

        grouped_chart = (
            alt.Chart(melted)
            .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(
                x=alt.X(
                    "Candidate:N",
                    sort=alt.EncodingSortField(
                        field="Score", op="max", order="descending"
                    ),
                    axis=alt.Axis(labelAngle=-30, title=None),
                ),
                y=alt.Y(
                    "Score:Q",
                    scale=alt.Scale(domain=[0, 10.5]),
                    title="Score (0-10)",
                ),
                color=alt.Color(
                    "Model:N",
                    scale=alt.Scale(
                        domain=[llm1_name, llm2_name],
                        range=["#8b5cf6", "#06b6d4"],
                    ),
                    legend=alt.Legend(title=None, orient="top"),
                ),
                xOffset="Model:N",
                tooltip=[
                    alt.Tooltip("Resume File:N", title="File"),
                    alt.Tooltip("Model:N", title="Model"),
                    alt.Tooltip("Score:Q", title="Score", format=".1f"),
                ],
            )
            .properties(height=400)
        )

        st.altair_chart(grouped_chart, use_container_width=True)

        # Score difference table
        st.markdown("### Score Difference (LLM 1 vs LLM 2)")

        diff_df = compare_df[["Candidate", "LLM 1 Score", "LLM 2 Score"]].copy()
        diff_df["Difference"] = diff_df["LLM 1 Score"] - diff_df["LLM 2 Score"]
        
        def get_agreement(d):
            if abs(d) <= 2:
                return "Close"
            else:
                return "Divergent"
        
        diff_df["Agreement"] = diff_df["Difference"].apply(get_agreement)

        st.dataframe(
            diff_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "LLM 1 Score": st.column_config.NumberColumn(
                    llm1_name, format="%.1f"
                ),
                "LLM 2 Score": st.column_config.NumberColumn(
                    llm2_name, format="%.1f"
                ),
                "Difference": st.column_config.NumberColumn(
                    "Difference", format="%.1f"
                ),
            },
        )
    else:
        st.info("LLM score columns not found in CSV.")


# Footer
st.markdown("---")
st.markdown(
    '<p style="text-align:center; color:#94a3b8; font-size:0.85rem;">'
    'Resume Ranking Pipeline | Powered by Ollama LLMs | '
    'Models: ' + llm1_name + ' + ' + llm2_name +
    '</p>',
    unsafe_allow_html=True,
)
