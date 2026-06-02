import streamlit as st
import os
import pandas as pd
from utils.regex_skills import get_skill_frequencies, get_skill_cooccurrence, SKILL_PATTERNS
from utils.visualizations import plot_skill_demand, plot_skill_heatmap, generate_wordcloud
from utils.filters import render_sidebar_filters

# Set page config
st.set_page_config(page_title="Skill Analysis - Demand & Words", page_icon="🧠", layout="wide")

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
        <h1 class="header-title">Data Science Skill Analysis</h1>
        <p class="header-subtitle">Analyze skill frequencies, co-occurrences, and review keyword densities using interactive plots and custom WordClouds</p>
    </div>
    """,
    unsafe_allow_html=True
)

if filtered_df.empty:
    st.warning("⚠️ No records match the current filter selection. Adjust the filters in the sidebar.")
    st.stop()

# Compute frequencies and co-occurrences
freq_df = get_skill_frequencies(filtered_df)
co_df = get_skill_cooccurrence(filtered_df)

# Split view for Charts and Table
tab_charts, tab_wordcloud = st.tabs(["📊 Skill Frequencies & Heatmap", "☁️ Customizable WordClouds"])

with tab_charts:
    col_l, col_r = st.columns([1, 1])
    
    with col_l:
        st.markdown("<h3 class='section-heading'>📈 Skill Demand Frequency</h3>", unsafe_allow_html=True)
        fig_demand = plot_skill_demand(freq_df)
        st.plotly_chart(fig_demand, use_container_width=True)
        
        st.markdown("<h3 class='section-heading'>📋 Skill Frequency Table</h3>", unsafe_allow_html=True)
        # Format table beautifully
        table_df = freq_df.copy().reset_index()
        table_df.columns = ['Skill Keyword', 'Job Count', 'Market Frequency (%)']
        st.dataframe(table_df, use_container_width=True, height=300)
        
    with col_r:
        st.markdown("<h3 class='section-heading'>🧠 Skill Co-occurrence Matrix</h3>", unsafe_allow_html=True)
        fig_heat = plot_skill_heatmap(co_df)
        st.plotly_chart(fig_heat, use_container_width=True)
        
        st.markdown(
            """
            <div class="glass-card animated-item" style="margin-top: 20px;">
                <h4>💡 Skill Association Rules</h4>
                <p>
                    - The co-occurrence matrix reveals <b>high-affinity pairs</b> like <b>Python + Machine Learning</b> or <b>SQL + Tableau</b>, indicating common tool stacks.
                </p>
                <p>
                    - Broad core technologies (like <b>Python</b> and <b>SQL</b>) form the foundation, with specialized cloud (<b>AWS/Azure</b>) and big data (<b>Spark/Hadoop</b>) technologies added for senior or engineering-focused positions.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

with tab_wordcloud:
    st.markdown("<h3 class='section-heading'>☁️ Visual Word Densities</h3>", unsafe_allow_html=True)
    
    wc_col1, wc_col2 = st.columns([1, 3])
    
    with wc_col1:
        st.markdown("<div style='padding-top: 10px;'></div>", unsafe_allow_html=True)
        st.markdown("##### ⚙️ WordCloud Controls")
        
        wc_source = st.selectbox(
            "Select Text Source",
            options=["description", "skills", "title"],
            format_func=lambda x: {
                "description": "📝 Job Descriptions",
                "skills": "🧠 Extracted Skill Keywords",
                "title": "💼 Job Titles"
            }[x]
        )
        
        wc_theme = st.radio(
            "Background Color Theme",
            options=["Dark Theme", "Light Theme"],
            index=0
        )
        
        bg_val = "dark" if wc_theme == "Dark Theme" else "light"
        
        st.info("The WordCloud analyzes the selected text column across the currently filtered subset of jobs and maps text frequencies to word sizes.")
        
    with wc_col2:
        with st.spinner("Generating WordCloud..."):
            try:
                wc_image = generate_wordcloud(filtered_df, text_type=wc_source, bg_theme=bg_val)
                st.image(wc_image, use_container_width=True)
            except Exception as e:
                st.error(f"Error generating WordCloud: {e}")
