import streamlit as st
import os
from utils.visualizations import (
    plot_top_roles, 
    plot_remote_onsite, 
    plot_top_companies,
    apply_chart_layout
)
from utils.filters import render_sidebar_filters

# Set page config
st.set_page_config(page_title="Dashboard - Job Trends", page_icon="📊", layout="wide")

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

# Retrieve dataset from session state
df = st.session_state['df']

# Render sidebar filters and get filtered dataset
filtered_df = render_sidebar_filters(df)

# Page header
st.markdown(
    """
    <div class="header-container animated-item">
        <h1 class="header-title">Job Market Trends</h1>
        <p class="header-subtitle">Visualize job title distribution, work-type structures, and top hiring firms</p>
    </div>
    """,
    unsafe_allow_html=True
)

if filtered_df.empty:
    st.warning("⚠️ No records match the current filter selection. Adjust the filters in the sidebar.")
    st.stop()

# Main page layout
col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown("<h3 class='section-heading'>💼 Role Distribution</h3>", unsafe_allow_html=True)
    fig_roles = plot_top_roles(filtered_df)
    st.plotly_chart(fig_roles, use_container_width=True)
    
with col_right:
    st.markdown("<h3 class='section-heading'>🏠 Work Structure</h3>", unsafe_allow_html=True)
    fig_structure = plot_remote_onsite(filtered_df)
    st.plotly_chart(fig_structure, use_container_width=True)

st.markdown("<h3 class='section-heading'>🏢 Top Hiring Companies</h3>", unsafe_allow_html=True)
c_left, c_right = st.columns([2, 1])

with c_left:
    fig_companies = plot_top_companies(filtered_df)
    st.plotly_chart(fig_companies, use_container_width=True)
    
with c_right:
    st.markdown("<div style='padding-top: 15px;'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="glass-card animated-item">
            <h4>💡 Trend Insights</h4>
            <p>
                - Standardized <b>Data Scientist</b> and <b>Machine Learning Engineer</b> roles make up a significant portion of active recruiting listings.
            </p>
            <p>
                - The ratio of <b>Remote</b> vs. <b>Hybrid</b> and <b>Onsite</b> jobs fluctuates heavily by role and company size. Check the filters in the sidebar to see how remote work is distributed among Data Analysts vs. Data Engineers.
            </p>
            <p>
                - Large tech hubs host the majority of the top hiring firms, though remote-first companies represent a growing segment.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
