import warnings
warnings.filterwarnings("ignore")
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import mysql.connector

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="International Debt Analysis",
    page_icon="💰",
    layout="wide",
)

# ── Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        border-left: 4px solid #1a56db;
    }
    .metric-value { font-size: 1.6rem; font-weight: 700; color: #1a56db; }
    .metric-label { font-size: 0.85rem; color: #6b7280; margin-top: 2px; }
    .section-header {
        font-size: 1.1rem; font-weight: 600;
        color: #111827; margin: 1.2rem 0 0.6rem;
        border-bottom: 2px solid #e5e7eb; padding-bottom: 4px;
    }
    .q-title {
        font-size: 1.25rem; font-weight: 700; color: #1a56db;
        padding: 0.6rem 1rem; background: #eff6ff;
        border-radius: 8px; margin-bottom: 1rem;
        border-left: 5px solid #1a56db;
    }
    .badge {
        display: inline-block; font-size: 0.72rem; font-weight: 600;
        padding: 2px 10px; border-radius: 20px; margin-left: 10px;
        vertical-align: middle;
    }
    .badge-basic        { background:#dcfce7; color:#166534; }
    .badge-intermediate { background:#fef9c3; color:#854d0e; }
    .badge-advanced     { background:#fee2e2; color:#991b1b; }
</style>
""", unsafe_allow_html=True)

# ── DB Connection ───────────────────────────────────────────────
@st.cache_resource
def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="Rv171020",
        database="debt_analysis"
    )

@st.cache_data
def run_query(sql):
    conn = get_connection()
    return pd.read_sql(sql, conn)

# ── Sidebar ─────────────────────────────────────────────────────
st.sidebar.title("Debt Analysis")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Country Analysis", "Indicator Analysis", "Trends & Rankings", "SQL Queries"]
)

# Year filter (sidebar, affects all pages)
years_df = run_query("SELECT DISTINCT year FROM allcountry ORDER BY year")
min_y, max_y = int(years_df['year'].min()), int(years_df['year'].max())
year_range = st.sidebar.slider("Year range", min_y, max_y, (min_y, max_y))

st.sidebar.markdown("---")



# ═══════════════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ═══════════════════════════════════════════════════════════════
if page == "Overview":
    st.title("International Debt — Global Overview")
    st.caption(f"Showing data from {year_range[0]} to {year_range[1]}")

    q_total   = f"SELECT SUM(value) as total FROM allcountry WHERE year BETWEEN {year_range[0]} AND {year_range[1]}"
    q_count   = "SELECT COUNT(DISTINCT country_code) as cnt FROM allcountry"
    q_series  = "SELECT COUNT(DISTINCT series_code) as cnt FROM allcountry"
    q_records = f"SELECT COUNT(*) as cnt FROM allcountry WHERE year BETWEEN {year_range[0]} AND {year_range[1]}"

    total_debt   = run_query(q_total)['total'].iloc[0]
    country_cnt  = run_query(q_count)['cnt'].iloc[0]
    series_cnt   = run_query(q_series)['cnt'].iloc[0]
    record_cnt   = run_query(q_records)['cnt'].iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    def kpi(col, label, value):
        col.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>""", unsafe_allow_html=True)

    kpi(c1, "Total global debt (USD)", f"${total_debt/1e12:.2f}T" if total_debt else "N/A")
    kpi(c2, "Countries tracked", f"{country_cnt}")
    kpi(c3, "Debt indicators", f"{series_cnt}")
    kpi(c4, "Total records", f"{int(record_cnt):,}")

    st.markdown("---")
    col1, col2 = st.columns([1.6, 1])

    with col1:
        st.markdown('<div class="section-header">Top 10 countries by total debt</div>', unsafe_allow_html=True)
        q12 = f"""
            SELECT country_name, ROUND(SUM(value)/1e9, 2) AS total_debt_bn
            FROM allcountry
            WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY country_name ORDER BY total_debt_bn DESC LIMIT 10
        """
        df12 = run_query(q12)
        fig = px.bar(df12, x='total_debt_bn', y='country_name',
                     orientation='h', color='total_debt_bn',
                     color_continuous_scale='Blues',
                     labels={'total_debt_bn': 'Total Debt (USD Billion)', 'country_name': ''},
                     text='total_debt_bn')
        fig.update_traces(texttemplate='$%{text:.0f}B', textposition='outside')
        fig.update_layout(height=380, showlegend=False, coloraxis_showscale=False,
                          yaxis={'categoryorder': 'total ascending'},
                          margin=dict(l=0, r=20, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Share of global debt (top 5)</div>', unsafe_allow_html=True)
        q22 = f"""
            SELECT country_name,
                   ROUND(SUM(value)*100.0 / (SELECT SUM(value) FROM allcountry
                   WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}), 2) AS pct
            FROM allcountry
            WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY country_name ORDER BY pct DESC LIMIT 5
        """
        df22 = run_query(q22)
        fig2 = px.pie(df22, names='country_name', values='pct', hole=0.5,
                      color_discrete_sequence=px.colors.sequential.Blues_r)
        fig2.update_layout(height=380, margin=dict(l=0, r=0, t=10, b=10),
                           legend=dict(orientation='h', yanchor='bottom', y=-0.2))
        fig2.update_traces(textinfo='percent+label')
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-header">World debt map</div>', unsafe_allow_html=True)
    q_map = f"""
        SELECT country_code, country_name, ROUND(SUM(value)/1e9,2) AS total_debt_bn
        FROM allcountry
        WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
        GROUP BY country_code, country_name
    """
    df_map = run_query(q_map)
    fig_map = px.choropleth(df_map, locations='country_code',
                            color='total_debt_bn',
                            hover_name='country_name',
                            color_continuous_scale='Blues',
                            labels={'total_debt_bn': 'Debt (USD Billion)'},
                            title='')
    fig_map.update_layout(height=420, margin=dict(l=0, r=0, t=0, b=0),
                          geo=dict(showframe=False, showcoastlines=True))
    st.plotly_chart(fig_map, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
# PAGE 2 — COUNTRY ANALYSIS
# ═══════════════════════════════════════════════════════════════
elif page == "Country Analysis":
    st.title("Country Deep-Dive")

    col_region, col_country = st.columns([1, 2])
    with col_region:
        regions_df = run_query("""
            SELECT DISTINCT Region FROM countrymeta
            WHERE Region IS NOT NULL AND Region != ''
            ORDER BY Region
        """)
        region_list = ["All Regions"] + regions_df['Region'].tolist()
        selected_region = st.selectbox("Filter by Region", region_list)

    with col_country:
        if selected_region == "All Regions":
            countries = run_query("SELECT DISTINCT country_name FROM allcountry ORDER BY country_name")
        else:
            countries = run_query(f"""
                SELECT DISTINCT a.country_name
                FROM allcountry a
                JOIN countrymeta cm ON a.country_code = cm.country_code
                WHERE cm.Region = '{selected_region}'
                ORDER BY a.country_name
            """)
        selected_country = st.selectbox("Select a country", countries['country_name'].tolist())

    col1, col2 = st.columns([1, 1])

    q_stat = f"""
        SELECT ROUND(SUM(value)/1e9, 2) AS total_bn,
               CASE
                   WHEN SUM(value) >= 1e12 THEN 'High Debt'
                   WHEN SUM(value) >= 1e10 THEN 'Medium Debt'
                   ELSE 'Low Debt'
               END AS category
        FROM allcountry
        WHERE country_name = '{selected_country}'
          AND value IS NOT NULL
          AND year BETWEEN {year_range[0]} AND {year_range[1]}
    """
    df_stat = run_query(q_stat)
    with col1:
        st.metric("Total Debt (USD Billion)", f"${df_stat['total_bn'].iloc[0]:.2f}B")
    with col2:
        st.metric("Debt Category", df_stat['category'].iloc[0])

    st.markdown("---")
    col3, col4 = st.columns(2)

    with col3:
        st.markdown('<div class="section-header">Debt trend over years</div>', unsafe_allow_html=True)
        q_trend = f"""
            SELECT year, ROUND(SUM(value)/1e9, 2) AS yearly_debt_bn
            FROM allcountry
            WHERE country_name = '{selected_country}'
              AND value IS NOT NULL
              AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY year ORDER BY year
        """
        df_trend = run_query(q_trend)
        fig3 = px.line(df_trend, x='year', y='yearly_debt_bn', markers=True,
                       labels={'year': 'Year', 'yearly_debt_bn': 'Debt (USD Billion)'},
                       color_discrete_sequence=['#1a56db'])
        fig3.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=10))
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<div class="section-header">Top 10 indicators for this country</div>', unsafe_allow_html=True)
        q_ind = f"""
            SELECT series_name AS indicator, ROUND(SUM(value)/1e9, 2) AS debt_bn
            FROM allcountry
            WHERE country_name = '{selected_country}'
              AND value IS NOT NULL
              AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY series_name
            ORDER BY debt_bn DESC LIMIT 10
        """
        df_ind = run_query(q_ind)
        fig4 = px.bar(df_ind, x='debt_bn', y='indicator', orientation='h',
                      color='debt_bn', color_continuous_scale='Teal',
                      labels={'debt_bn': 'Debt (USD Billion)', 'indicator': ''})
        fig4.update_layout(height=320, showlegend=False, coloraxis_showscale=False,
                           yaxis={'categoryorder': 'total ascending'},
                           margin=dict(l=0, r=0, t=10, b=10))
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown('<div class="section-header">Country profile</div>', unsafe_allow_html=True)
    q_meta = f"""
        SELECT `Long Name`, `Income Group`, `Region`, `Lending category`, `Currency Unit`
        FROM countrymeta
        WHERE country_code = (
            SELECT DISTINCT country_code FROM allcountry
            WHERE country_name = '{selected_country}' LIMIT 1
        )
    """
    df_meta = run_query(q_meta)
    if not df_meta.empty:
        st.dataframe(df_meta.T.rename(columns={0: 'Value'}), use_container_width=True)


# ═══════════════════════════════════════════════════════════════
# PAGE 3 — INDICATOR ANALYSIS
# ═══════════════════════════════════════════════════════════════
elif page == "Indicator Analysis":
    st.title("Indicator Analysis")
    st.caption("Which debt indicators drive global debt the most")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">Top 5 indicators by total debt</div>', unsafe_allow_html=True)
        q21 = f"""
            SELECT series_name AS indicator, ROUND(SUM(value)/1e9, 2) AS total_bn
            FROM allcountry
            WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY series_name ORDER BY total_bn DESC LIMIT 5
        """
        df21 = run_query(q21)
        fig5 = px.bar(df21, x='total_bn', y='indicator', orientation='h',
                      color='total_bn', color_continuous_scale='Oranges',
                      labels={'total_bn': 'Total Debt (USD Billion)', 'indicator': ''})
        fig5.update_layout(height=320, showlegend=False, coloraxis_showscale=False,
                           yaxis={'categoryorder': 'total ascending'},
                           margin=dict(l=0, r=0, t=10, b=10))
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Indicator share — treemap</div>', unsafe_allow_html=True)
        q14 = f"""
            SELECT series_name AS indicator, ROUND(SUM(value)/1e9, 2) AS total_bn
            FROM allcountry
            WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY series_name ORDER BY total_bn DESC LIMIT 15
        """
        df14 = run_query(q14)
        fig6 = px.treemap(df14, path=['indicator'], values='total_bn',
                          color='total_bn', color_continuous_scale='Blues',
                          labels={'total_bn': 'Debt (USD Billion)'})
        fig6.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=10))
        st.plotly_chart(fig6, use_container_width=True)

    st.markdown('<div class="section-header">Indicators above average debt</div>', unsafe_allow_html=True)
    q28 = f"""
        SELECT series_name AS indicator, ROUND(AVG(value)/1e9, 4) AS avg_debt_bn
        FROM allcountry
        WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
        GROUP BY series_name
        HAVING avg_debt_bn > (
            SELECT AVG(value)/1e9 FROM allcountry WHERE value IS NOT NULL
              AND year BETWEEN {year_range[0]} AND {year_range[1]}
        )
        ORDER BY avg_debt_bn DESC
    """
    df28 = run_query(q28)
    st.dataframe(df28, use_container_width=True, height=280)

    st.markdown('<div class="section-header">Top 3 countries per indicator</div>', unsafe_allow_html=True)
    q23 = f"""
        WITH ranked AS (
            SELECT country_name, series_name AS indicator,
                   ROUND(SUM(value)/1e9, 2) AS debt_bn,
                   RANK() OVER (PARTITION BY series_name ORDER BY SUM(value) DESC) AS rnk
            FROM allcountry
            WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY country_name, series_name
        )
        SELECT indicator, country_name, debt_bn, rnk
        FROM ranked WHERE rnk <= 3
        ORDER BY indicator, rnk
    """
    df23 = run_query(q23)
    selected_ind = st.selectbox("Filter by indicator", ["All"] + df23['indicator'].unique().tolist())
    if selected_ind != "All":
        df23 = df23[df23['indicator'] == selected_ind]
    st.dataframe(df23, use_container_width=True, height=280)


# ═══════════════════════════════════════════════════════════════
# PAGE 4 — TRENDS & RANKINGS
# ═══════════════════════════════════════════════════════════════
elif page == "Trends & Rankings":
    st.title("Trends & Rankings")

    st.markdown('<div class="section-header">Global debt trend year-on-year</div>', unsafe_allow_html=True)
    q_global = f"""
        SELECT year, ROUND(SUM(value)/1e12, 4) AS total_trillion
        FROM allcountry
        WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
        GROUP BY year ORDER BY year
    """
    df_global = run_query(q_global)
    fig7 = px.area(df_global, x='year', y='total_trillion',
                   labels={'year': 'Year', 'total_trillion': 'Total Debt (USD Trillion)'},
                   color_discrete_sequence=['#1a56db'])
    fig7.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=10))
    st.plotly_chart(fig7, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">Top 5 countries — debt over time</div>', unsafe_allow_html=True)
        q_top5 = f"""
            SELECT country_name FROM allcountry
            WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY country_name ORDER BY SUM(value) DESC LIMIT 5
        """
        top5 = run_query(q_top5)['country_name'].tolist()
        top5_str = "', '".join(top5)
        q_lines = f"""
            SELECT country_name, year, ROUND(SUM(value)/1e9, 2) AS debt_bn
            FROM allcountry
            WHERE country_name IN ('{top5_str}')
              AND value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY country_name, year ORDER BY year
        """
        df_lines = run_query(q_lines)
        fig8 = px.line(df_lines, x='year', y='debt_bn', color='country_name',
                       markers=True,
                       labels={'year': 'Year', 'debt_bn': 'Debt (USD Billion)', 'country_name': 'Country'})
        fig8.update_layout(height=340, margin=dict(l=0, r=0, t=10, b=10))
        st.plotly_chart(fig8, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Country rankings by total debt</div>', unsafe_allow_html=True)
        q20 = f"""
            SELECT country_name,
                   ROUND(SUM(value)/1e9, 2) AS total_debt_bn,
                   RANK() OVER (ORDER BY SUM(value) DESC) AS debt_rank
            FROM allcountry
            WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY country_name
            ORDER BY debt_rank LIMIT 20
        """
        df20 = run_query(q20)
        st.dataframe(df20, use_container_width=True, height=340)

    st.markdown('<div class="section-header">Countries contributing more than 5% of global debt</div>', unsafe_allow_html=True)
    q29 = f"""
        SELECT country_name,
               ROUND(SUM(value)/1e9, 2) AS total_debt_bn,
               ROUND(SUM(value)*100.0 / (SELECT SUM(value) FROM allcountry
                     WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}), 2) AS pct
        FROM allcountry
        WHERE value IS NOT NULL AND year BETWEEN {year_range[0]} AND {year_range[1]}
        GROUP BY country_name
        HAVING pct > 5
        ORDER BY pct DESC
    """
    df29 = run_query(q29)
    fig9 = px.bar(df29, x='country_name', y='pct',
                  color='pct', color_continuous_scale='Reds',
                  labels={'country_name': 'Country', 'pct': '% of Global Debt'},
                  text='pct')
    fig9.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig9.update_layout(height=320, showlegend=False, coloraxis_showscale=False,
                       margin=dict(l=0, r=0, t=10, b=10))
    st.plotly_chart(fig9, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
# PAGE 5 — SQL QUERIES
# ═══════════════════════════════════════════════════════════════
elif page == "SQL Queries":
    st.title("SQL Query Results")
    st.caption("Select any of the 30 analytical questions to see its result visualized")

    # ── Section tabs ────────────────────────────────────────────
    section_tab = st.radio(
        "Section",
        ["Basic (Q1–Q10)", "Intermediate (Q11–Q20)", "Advanced (Q21–Q30)"],
        horizontal=True
    )
    section_map = {
        "Basic (Q1–Q10)":          ("Basic",        list(range(1,  11))),
        "Intermediate (Q11–Q20)":  ("Intermediate", list(range(11, 21))),
        "Advanced (Q21–Q30)":      ("Advanced",     list(range(21, 31))),
    }
    section_label, q_nums = section_map[section_tab]

    # ── Question labels ──────────────────────────────────────────
    Q_LABELS = {
        1:  "Q1 — What are all the distinct country names in the dataset?",
        2:  "Q2 — How many countries are available in total?",
        3:  "Q3 — How many unique debt indicators are tracked?",
        4:  "Q4 — What do the first 10 records of the dataset look like?",
        5:  "Q5 — What is the total global debt across all records?",
        6:  "Q6 — What are all the unique indicator names?",
        7:  "Q7 — How many records exist for each country?",
        8:  "Q8 — Which records have a debt value greater than $1 billion USD?",
        9:  "Q9 — What are the minimum, maximum, and average debt values?",
        10: "Q10 — How many total records are in the dataset?",
        11: "Q11 — What is the total debt for each country?",
        12: "Q12 — Which are the top 10 countries with the highest total debt?",
        13: "Q13 — What is the average debt per country?",
        14: "Q14 — What is the total debt contributed by each indicator?",
        15: "Q15 — Which indicator contributes the highest total debt globally?",
        16: "Q16 — Which country has the lowest total debt?",
        17: "Q17 — What is the total debt for each country and indicator combination?",
        18: "Q18 — How many indicators does each country have?",
        19: "Q19 — Which countries have a total debt above the global average?",
        20: "Q20 — How are countries ranked based on their total debt?",
        21: "Q21 — Which are the top 5 indicators contributing most to global debt?",
        22: "Q22 — What is the percentage contribution of each country to total global debt?",
        23: "Q23 — Who are the top 3 countries for each indicator based on total debt?",
        24: "Q24 — What is the difference between max and min debt for each country?",
        25: "Q25 — Which are the top 10 countries with the highest debt? (View)",
        26: "Q26 — How can countries be categorized into High, Medium, or Low debt?",
        27: "Q27 — What is the cumulative debt per country across all years?",
        28: "Q28 — Which indicators have an average debt above the overall average?",
        29: "Q29 — Which countries contribute more than 5% of total global debt?",
        30: "Q30 — What is the most dominant debt indicator for each country?",
    }

    selected_q = st.radio(
        "Choose a question",
        q_nums,
        format_func=lambda n: Q_LABELS[n],
        key="sql_q_radio"
    )

    st.markdown("---")

    badge_cls = {"Basic": "badge-basic", "Intermediate": "badge-intermediate", "Advanced": "badge-advanced"}[section_label]
    st.markdown(
        f'<div class="q-title">{Q_LABELS[selected_q]}'
        f'<span class="badge {badge_cls}">{section_label}</span></div>',
        unsafe_allow_html=True
    )

    # ── Per-question visualization ───────────────────────────────

    if selected_q == 1:
        df = run_query("SELECT DISTINCT country_name FROM allcountry ORDER BY country_name")
        col_a, col_b = st.columns([1, 2])
        with col_a:
            st.metric("Total Distinct Countries", len(df))
        with col_b:
            st.dataframe(df.rename(columns={'country_name': 'Country Name'}), use_container_width=True, height=300)

    elif selected_q == 2:
        df = run_query("SELECT COUNT(DISTINCT country_code) AS total_countries FROM allcountry")
        st.metric("Total Countries", int(df['total_countries'].iloc[0]))

    elif selected_q == 3:
        df = run_query("SELECT COUNT(DISTINCT series_code) AS total_indicators FROM allcountry")
        st.metric("Total Debt Indicators", int(df['total_indicators'].iloc[0]))

    elif selected_q == 4:
        df = run_query("SELECT * FROM allcountry LIMIT 10")
        st.dataframe(df, use_container_width=True)

    elif selected_q == 5:
        df = run_query("SELECT ROUND(SUM(value), 2) AS total_global_debt_usd FROM allcountry WHERE value IS NOT NULL")
        val = df['total_global_debt_usd'].iloc[0]
        st.metric("Total Global Debt (USD)", f"${val/1e12:.4f} Trillion")

    elif selected_q == 6:
        df = run_query("SELECT DISTINCT series_name AS indicator_name FROM allcountry ORDER BY series_name")
        col_a, col_b = st.columns([1, 2])
        with col_a:
            st.metric("Total Unique Indicators", len(df))
        with col_b:
            st.dataframe(df, use_container_width=True, height=300)

    elif selected_q == 7:
        df = run_query("SELECT country_name, COUNT(*) AS record_count FROM allcountry GROUP BY country_name ORDER BY record_count DESC")
        fig = px.bar(df.head(30), x='record_count', y='country_name', orientation='h',
                     color='record_count', color_continuous_scale='Blues',
                     labels={'record_count': 'Number of Records', 'country_name': 'Country'})
        fig.update_layout(height=600, showlegend=False, coloraxis_showscale=False,
                          yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 8:
        df = run_query("""SELECT country_name, series_name, year, ROUND(value/1e9,2) AS debt_bn
                          FROM allcountry WHERE value > 1000000000 ORDER BY value DESC""")
        st.metric("Records with debt > $1B", f"{len(df):,}")
        fig = px.scatter(df.head(200), x='year', y='debt_bn', color='country_name',
                         labels={'debt_bn': 'Debt (USD Billion)', 'year': 'Year'},
                         title='Top 200 records with debt > $1 Billion')
        fig.update_layout(height=400, margin=dict(l=0,r=0,t=30,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 9:
        df = run_query("SELECT ROUND(MIN(value)/1e9,4) AS min_bn, ROUND(MAX(value)/1e9,4) AS max_bn, ROUND(AVG(value)/1e9,4) AS avg_bn FROM allcountry WHERE value IS NOT NULL")
        c1, c2, c3 = st.columns(3)
        c1.metric("Minimum Debt (USD Billion)", df['min_bn'].iloc[0])
        c2.metric("Maximum Debt (USD Billion)", df['max_bn'].iloc[0])
        c3.metric("Average Debt (USD Billion)", df['avg_bn'].iloc[0])

    elif selected_q == 10:
        df = run_query("SELECT COUNT(*) AS total_records FROM allcountry")
        st.metric("Total Records in Dataset", f"{int(df['total_records'].iloc[0]):,}")

    elif selected_q == 11:
        df = run_query("SELECT country_name, ROUND(SUM(value)/1e9,2) AS total_debt_bn FROM allcountry WHERE value IS NOT NULL GROUP BY country_name ORDER BY total_debt_bn DESC")
        fig = px.bar(df.head(25), x='total_debt_bn', y='country_name', orientation='h',
                     color='total_debt_bn', color_continuous_scale='Blues',
                     labels={'total_debt_bn': 'Total Debt (USD Billion)', 'country_name': ''})
        fig.update_layout(height=600, showlegend=False, coloraxis_showscale=False,
                          yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=10,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 12:
        df = run_query("SELECT country_name, ROUND(SUM(value)/1e9,2) AS total_debt_bn FROM allcountry WHERE value IS NOT NULL GROUP BY country_name ORDER BY total_debt_bn DESC LIMIT 10")
        fig = px.bar(df, x='total_debt_bn', y='country_name', orientation='h',
                     color='total_debt_bn', color_continuous_scale='Reds',
                     labels={'total_debt_bn': 'Total Debt (USD Billion)', 'country_name': ''},
                     text='total_debt_bn')
        fig.update_traces(texttemplate='$%{text:.0f}B', textposition='outside')
        fig.update_layout(height=400, showlegend=False, coloraxis_showscale=False,
                          yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=20,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 13:
        df = run_query("SELECT country_name, ROUND(AVG(value)/1e9,4) AS avg_debt_bn FROM allcountry WHERE value IS NOT NULL GROUP BY country_name ORDER BY avg_debt_bn DESC")
        fig = px.bar(df.head(20), x='avg_debt_bn', y='country_name', orientation='h',
                     color='avg_debt_bn', color_continuous_scale='Purples',
                     labels={'avg_debt_bn': 'Average Debt (USD Billion)', 'country_name': ''})
        fig.update_layout(height=500, showlegend=False, coloraxis_showscale=False,
                          yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 14:
        df = run_query("SELECT series_name AS indicator, ROUND(SUM(value)/1e9,2) AS total_debt_bn FROM allcountry WHERE value IS NOT NULL GROUP BY series_name ORDER BY total_debt_bn DESC")
        fig = px.treemap(df.head(20), path=['indicator'], values='total_debt_bn',
                         color='total_debt_bn', color_continuous_scale='Blues',
                         labels={'total_debt_bn': 'Debt (USD Billion)'})
        fig.update_layout(height=450, margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 15:
        df = run_query("SELECT series_name AS indicator, ROUND(SUM(value)/1e9,2) AS total_debt_bn FROM allcountry WHERE value IS NOT NULL GROUP BY series_name ORDER BY total_debt_bn DESC LIMIT 1")
        st.metric("Highest Debt Indicator", df['indicator'].iloc[0],
                  f"${df['total_debt_bn'].iloc[0]:.2f}B total")

    elif selected_q == 16:
        df = run_query("SELECT country_name, ROUND(SUM(value)/1e9,4) AS total_debt_bn FROM allcountry WHERE value IS NOT NULL GROUP BY country_name ORDER BY total_debt_bn ASC LIMIT 1")
        st.metric("Country with Lowest Total Debt", df['country_name'].iloc[0],
                  f"${df['total_debt_bn'].iloc[0]:.4f}B")

    elif selected_q == 17:
        df = run_query("""SELECT country_name, series_name AS indicator, ROUND(SUM(value)/1e9,2) AS total_debt_bn
                          FROM allcountry WHERE value IS NOT NULL
                          GROUP BY country_name, series_name ORDER BY country_name, total_debt_bn DESC""")
        countries_list = df['country_name'].unique().tolist()
        sel_c = st.selectbox("Filter by country", ["All"] + countries_list, key="q17_c")
        if sel_c != "All":
            df = df[df['country_name'] == sel_c]
        st.dataframe(df, use_container_width=True, height=400)

    elif selected_q == 18:
        df = run_query("SELECT country_name, COUNT(DISTINCT series_code) AS indicator_count FROM allcountry GROUP BY country_name ORDER BY indicator_count DESC")
        fig = px.bar(df.head(30), x='indicator_count', y='country_name', orientation='h',
                     color='indicator_count', color_continuous_scale='Greens',
                     labels={'indicator_count': 'Number of Indicators', 'country_name': ''})
        fig.update_layout(height=600, showlegend=False, coloraxis_showscale=False,
                          yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 19:
        df = run_query("""
            SELECT country_name, ROUND(SUM(value)/1e9,2) AS total_debt_bn
            FROM allcountry WHERE value IS NOT NULL
            GROUP BY country_name
            HAVING total_debt_bn > (
                SELECT AVG(country_total)/1e9 FROM (
                    SELECT SUM(value) AS country_total FROM allcountry
                    WHERE value IS NOT NULL GROUP BY country_name
                ) AS sub
            )
            ORDER BY total_debt_bn DESC
        """)
        avg_val = run_query("SELECT AVG(s)/1e9 AS avg_v FROM (SELECT SUM(value) AS s FROM allcountry WHERE value IS NOT NULL GROUP BY country_name) t")['avg_v'].iloc[0]
        st.metric("Countries above global average", len(df), f"Global avg: ${avg_val:.2f}B")
        fig = px.bar(df, x='total_debt_bn', y='country_name', orientation='h',
                     color='total_debt_bn', color_continuous_scale='Oranges',
                     labels={'total_debt_bn': 'Total Debt (USD Billion)', 'country_name': ''})
        fig.update_layout(height=max(400, len(df)*22), showlegend=False, coloraxis_showscale=False,
                          yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 20:
        df = run_query("""SELECT country_name, ROUND(SUM(value)/1e9,2) AS total_debt_bn,
                                 RANK() OVER (ORDER BY SUM(value) DESC) AS debt_rank
                          FROM allcountry WHERE value IS NOT NULL
                          GROUP BY country_name ORDER BY debt_rank""")
        col_a, col_b = st.columns([1, 1.5])
        with col_a:
            st.dataframe(df, use_container_width=True, height=450)
        with col_b:
            fig = px.bar(df.head(20), x='total_debt_bn', y='country_name', orientation='h',
                         color='debt_rank', color_continuous_scale='RdBu_r',
                         labels={'total_debt_bn': 'Total Debt (USD Billion)', 'country_name': '', 'debt_rank': 'Rank'})
            fig.update_layout(height=450, showlegend=False,
                              yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=0,t=10,b=10))
            st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 21:
        df = run_query("SELECT series_name AS indicator, ROUND(SUM(value)/1e9,2) AS total_debt_bn FROM allcountry WHERE value IS NOT NULL GROUP BY series_name ORDER BY total_debt_bn DESC LIMIT 5")
        fig = px.bar(df, x='indicator', y='total_debt_bn',
                     color='total_debt_bn', color_continuous_scale='Oranges',
                     labels={'total_debt_bn': 'Total Debt (USD Billion)', 'indicator': 'Indicator'},
                     text='total_debt_bn')
        fig.update_traces(texttemplate='$%{text:.0f}B', textposition='outside')
        fig.update_layout(height=400, showlegend=False, coloraxis_showscale=False,
                          margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 22:
        df = run_query("""SELECT country_name, ROUND(SUM(value)/1e9,2) AS total_debt_bn,
                                 ROUND(SUM(value)*100.0/SUM(SUM(value)) OVER(),4) AS pct_contribution
                          FROM allcountry WHERE value IS NOT NULL
                          GROUP BY country_name ORDER BY pct_contribution DESC""")
        col_a, col_b = st.columns(2)
        with col_a:
            fig = px.pie(df.head(10), names='country_name', values='pct_contribution', hole=0.4,
                         color_discrete_sequence=px.colors.sequential.Blues_r,
                         title='Top 10 countries — % of global debt')
            fig.update_layout(height=400, margin=dict(l=0,r=0,t=30,b=10))
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            st.dataframe(df, use_container_width=True, height=400)

    elif selected_q == 23:
        df = run_query("""
            WITH ranked_countries AS (
                SELECT country_name, series_name AS indicator,
                       ROUND(SUM(value)/1e9,2) AS total_debt_bn,
                       RANK() OVER (PARTITION BY series_name ORDER BY SUM(value) DESC) AS rnk
                FROM allcountry WHERE value IS NOT NULL
                GROUP BY country_name, series_name
            )
            SELECT indicator, country_name, total_debt_bn, rnk
            FROM ranked_countries WHERE rnk <= 3
            ORDER BY indicator, rnk
        """)
        ind_list = df['indicator'].unique().tolist()
        sel_ind = st.selectbox("Filter by indicator", ["All"] + ind_list, key="q23_ind")
        if sel_ind != "All":
            df = df[df['indicator'] == sel_ind]
        st.dataframe(df, use_container_width=True, height=400)

    elif selected_q == 24:
        df = run_query("""SELECT country_name, ROUND(MAX(value)/1e9,2) AS max_bn,
                                 ROUND(MIN(value)/1e9,4) AS min_bn,
                                 ROUND((MAX(value)-MIN(value))/1e9,2) AS debt_range_bn
                          FROM allcountry WHERE value IS NOT NULL
                          GROUP BY country_name ORDER BY debt_range_bn DESC""")
        fig = px.bar(df.head(20), x='debt_range_bn', y='country_name', orientation='h',
                     color='debt_range_bn', color_continuous_scale='Teal',
                     labels={'debt_range_bn': 'Debt Range (USD Billion)', 'country_name': ''})
        fig.update_layout(height=500, showlegend=False, coloraxis_showscale=False,
                          yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 25:
        df = run_query("SELECT country_name, ROUND(SUM(value)/1e9,2) AS total_debt_bn FROM allcountry WHERE value IS NOT NULL GROUP BY country_name ORDER BY total_debt_bn DESC LIMIT 10")
        fig = px.bar(df, x='country_name', y='total_debt_bn',
                     color='total_debt_bn', color_continuous_scale='Blues',
                     labels={'total_debt_bn': 'Total Debt (USD Billion)', 'country_name': 'Country'},
                     text='total_debt_bn')
        fig.update_traces(texttemplate='$%{text:.0f}B', textposition='outside')
        fig.update_layout(height=420, showlegend=False, coloraxis_showscale=False,
                          margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 26:
        df = run_query("""SELECT country_name, ROUND(SUM(value)/1e9,2) AS total_debt_bn,
                                 CASE WHEN SUM(value) >= 1000000000000 THEN 'High Debt'
                                      WHEN SUM(value) >=   10000000000 THEN 'Medium Debt'
                                      ELSE 'Low Debt' END AS debt_category
                          FROM allcountry WHERE value IS NOT NULL
                          GROUP BY country_name ORDER BY total_debt_bn DESC""")
        col_a, col_b = st.columns(2)
        with col_a:
            cat_counts = df['debt_category'].value_counts().reset_index()
            cat_counts.columns = ['Category', 'Count']
            fig = px.pie(cat_counts, names='Category', values='Count', hole=0.4,
                         color='Category',
                         color_discrete_map={'High Debt': '#ef4444', 'Medium Debt': '#f59e0b', 'Low Debt': '#22c55e'})
            fig.update_layout(height=380, margin=dict(l=0,r=0,t=10,b=10))
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            st.dataframe(df, use_container_width=True, height=380)

    elif selected_q == 27:
        df = run_query("""SELECT country_name, year, ROUND(SUM(value)/1e9,2) AS yearly_debt_bn,
                                 ROUND(SUM(SUM(value)) OVER (
                                     PARTITION BY country_name ORDER BY year
                                     ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                                 )/1e9,2) AS cumulative_debt_bn
                          FROM allcountry WHERE value IS NOT NULL
                          GROUP BY country_name, year ORDER BY country_name, year""")
        countries_list = df['country_name'].unique().tolist()
        sel_c = st.selectbox("Select a country to view cumulative trend", countries_list, key="q27_c")
        df_c = df[df['country_name'] == sel_c]
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df_c['year'], y=df_c['yearly_debt_bn'], name='Yearly Debt', marker_color='#93c5fd'))
        fig.add_trace(go.Scatter(x=df_c['year'], y=df_c['cumulative_debt_bn'], name='Cumulative Debt',
                                 mode='lines+markers', line=dict(color='#1a56db', width=2)))
        fig.update_layout(height=420, xaxis_title='Year', yaxis_title='Debt (USD Billion)',
                          legend=dict(orientation='h'), margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 28:
        df = run_query("""SELECT series_name AS indicator, ROUND(AVG(value)/1e9,4) AS avg_debt_bn
                          FROM allcountry WHERE value IS NOT NULL GROUP BY series_name
                          HAVING avg_debt_bn > (SELECT AVG(value)/1e9 FROM allcountry WHERE value IS NOT NULL)
                          ORDER BY avg_debt_bn DESC""")
        st.metric("Indicators above overall average", len(df))
        fig = px.bar(df, x='avg_debt_bn', y='indicator', orientation='h',
                     color='avg_debt_bn', color_continuous_scale='Oranges',
                     labels={'avg_debt_bn': 'Avg Debt (USD Billion)', 'indicator': ''})
        fig.update_layout(height=max(350, len(df)*30), showlegend=False, coloraxis_showscale=False,
                          yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 29:
        df = run_query("""
            SELECT country_name, total_debt_bn, pct_contribution
            FROM (
                SELECT country_name,
                       ROUND(SUM(value)/1e9, 2) AS total_debt_bn,
                       ROUND(SUM(value)*100.0 / SUM(SUM(value)) OVER (), 4) AS pct_contribution
                FROM allcountry
                WHERE value IS NOT NULL
                GROUP BY country_name
            ) AS sub
            WHERE pct_contribution > 5
            ORDER BY pct_contribution DESC
        """)
        fig = px.bar(df, x='country_name', y='pct_contribution',
                     color='pct_contribution', color_continuous_scale='Reds',
                     labels={'country_name': 'Country', 'pct_contribution': '% of Global Debt'},
                     text='pct_contribution')
        fig.update_traces(texttemplate='%{text:.2f}%', textposition='outside')
        fig.update_layout(height=400, showlegend=False, coloraxis_showscale=False,
                          margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif selected_q == 30:
        df = run_query("""
            WITH indicator_rank AS (
                SELECT country_name, series_name AS indicator,
                       ROUND(SUM(value)/1e9,2) AS total_debt_bn,
                       RANK() OVER (PARTITION BY country_name ORDER BY SUM(value) DESC) AS rnk
                FROM allcountry WHERE value IS NOT NULL
                GROUP BY country_name, series_name
            )
            SELECT country_name, indicator, total_debt_bn
            FROM indicator_rank WHERE rnk = 1
            ORDER BY total_debt_bn DESC
        """)
        col_a, col_b = st.columns(2)
        with col_a:
            top_inds = df['indicator'].value_counts().reset_index()
            top_inds.columns = ['Indicator', 'Countries']
            fig = px.bar(top_inds.head(10), x='Countries', y='Indicator', orientation='h',
                         color='Countries', color_continuous_scale='Purples',
                         labels={'Countries': 'No. of Countries', 'Indicator': ''},
                         title='Most common dominant indicator')
            fig.update_layout(height=380, showlegend=False, coloraxis_showscale=False,
                              yaxis={'categoryorder': 'total ascending'}, margin=dict(l=0,r=0,t=30,b=10))
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            st.dataframe(df, use_container_width=True, height=380)