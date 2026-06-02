import streamlit as st
import os
import pandas as pd
from utils.visualizations import (
    plot_salary_distribution, 
    plot_salary_by_role, 
    plot_salary_by_location, 
    plot_salary_by_experience
)
from utils.filters import render_sidebar_filters

# Set page config
st.set_page_config(page_title="EDA - Salary Analysis", page_icon="📈", layout="wide")

# Helper to load and inject CSS
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

local_css("styles/custom.css")

# Verify data is loaded
if 'df' not in st.session_state:
    st.warning("⚠️ No data loaded yet. Please go to the [Home/Landing Page](file:///app.py) first to upload or load data.")
    st.stop()

# Retrieve dataset
df = st.session_state['df']

# Render sidebar filters and get filtered dataset
filtered_df = render_sidebar_filters(df)

# Page header
st.markdown(
    """
    <div class="header-container animated-item">
        <h1 class="header-title">Salary & Experience Analysis</h1>
        <p class="header-subtitle">Analyze compensation distributions, check salary ranges by role, and explore geography/experience correlations</p>
    </div>
    """,
    unsafe_allow_html=True
)

if filtered_df.empty:
    st.warning("⚠️ No records match the current filter selection. Adjust the filters in the sidebar.")
    st.stop()

# Stats Callout Row
st.markdown("<h3 class='section-heading'>📊 Descriptive Salary Statistics</h3>", unsafe_allow_html=True)

s_min = filtered_df["Min_Salary"].min()
s_max = filtered_df["Max_Salary"].max()
s_mean = filtered_df["Avg_Salary"].mean()
s_med = filtered_df["Avg_Salary"].median()
s_std = filtered_df["Avg_Salary"].std()

col_stats1, col_stats2 = st.columns([1, 2])

with col_stats1:
    st.markdown(
        f"""
        <div class="glass-card animated-item" style="height: 250px;">
            <h4>Compensation Overview</h4>
            <table style="width:100%; font-size:0.95rem; color:#FAFAFA; border-collapse: collapse;">
                <tr style="border-bottom: 1px solid #374151; height: 35px;">
                    <td><b>Minimum Salary</b></td>
                    <td style="text-align: right; color:#818CF8;">${s_min:,.0f}</td>
                </tr>
                <tr style="border-bottom: 1px solid #374151; height: 35px;">
                    <td><b>Maximum Salary</b></td>
                    <td style="text-align: right; color:#EC4899;">${s_max:,.0f}</td>
                </tr>
                <tr style="border-bottom: 1px solid #374151; height: 35px;">
                    <td><b>Mean Salary</b></td>
                    <td style="text-align: right; color:#818CF8;">${s_mean:,.0f}</td>
                </tr>
                <tr style="border-bottom: 1px solid #374151; height: 35px;">
                    <td><b>Median Salary</b></td>
                    <td style="text-align: right; color:#FAFAFA;">${s_med:,.0f}</td>
                </tr>
                <tr style="height: 35px;">
                    <td><b>Std Dev</b></td>
                    <td style="text-align: right; color:#9CA3AF;">${s_std:,.0f if not pd.isna(s_std) else 0}</td>
                </tr>
            </table>
        </div>
        """,
        unsafe_allow_html=True
    )
    
with col_stats2:
    st.markdown(
        """
        <div class="glass-card animated-item" style="height: 250px;">
            <h4>💡 Compensation Insights</h4>
            <p>
                - <b>Role Hierarchy</b>: Senior and Director roles command significant premiums compared to junior or analytics positions, reflecting the high value placed on leadership and advanced architectural design.
            </p>
            <p>
                - <b>Hourly vs Annual</b>: Our data normalizer automatically scales hourly listings to annual equivalencies, showing a unified dataset.
            </p>
            <p>
                - <b>Location Impact</b>: Tech capitals (like CA, NY, and WA) usually skew higher in salary distribution due to localized cost of living premiums and intense tech competition.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

# Visualizations grid
col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown("<h3 class='section-heading'>📊 Salary Distribution</h3>", unsafe_allow_html=True)
    fig_dist = plot_salary_distribution(filtered_df)
    st.plotly_chart(fig_dist, use_container_width=True)
    
    st.markdown("<h3 class='section-heading'>📍 Highest Paying States</h3>", unsafe_allow_html=True)
    fig_loc = plot_salary_by_location(filtered_df)
    st.plotly_chart(fig_loc, use_container_width=True)

with col_right:
    st.markdown("<h3 class='section-heading'>🎓 Salary Ranges by Job Role</h3>", unsafe_allow_html=True)
    fig_role = plot_salary_by_role(filtered_df)
    st.plotly_chart(fig_role, use_container_width=True)
    
    st.markdown("<h3 class='section-heading'>📈 Experience vs Salary</h3>", unsafe_allow_html=True)
    fig_exp = plot_salary_by_experience(filtered_df)
    st.plotly_chart(fig_exp, use_container_width=True)
