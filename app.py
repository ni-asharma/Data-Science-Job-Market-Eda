import streamlit as st
import pandas as pd
import numpy as np
import os
from utils.cleaning import clean_dataset
from utils.regex_skills import add_skills_to_df, get_skill_frequencies
from utils.visualizations import THEME_COLORS

# Set page config
st.set_page_config(
    page_title="Data Science Job Market EDA",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Helper to load and inject CSS
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Inject custom CSS
local_css("styles/custom.css")

# Cache data loading, cleaning, and skill extraction
@st.cache_data
def process_data(file_source, is_file_upload=False):
    """
    Reads the dataset, runs the cleaning pipeline, and extracts skills.
    Returns (raw_df, cleaned_df).
    """
    if is_file_upload:
        raw_df = pd.read_csv(file_source)
    else:
        # Load from local sample path
        raw_df = pd.read_csv(file_source)
        
    cleaned_df = clean_dataset(raw_df)
    cleaned_with_skills = add_skills_to_df(cleaned_df)
    return raw_df, cleaned_with_skills

# Hero Section
st.markdown(
    """
    <div class="header-container animated-item">
        <h1 class="header-title">Data Science Job Market EDA Dashboard</h1>
        <p class="header-subtitle">Analyze 7000+ Data Science Job Listings to Discover Industry Trends, Skills, Salaries, and Hiring Insights</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Sidebar initialization info
st.sidebar.image("https://img.icons8.com/isometric-line/100/4f46e5/analysis.png", width=80)
st.sidebar.title("App Controller")

# Upload and Load logic
st.markdown("<h2 class='section-heading'>📂 Data Source Selection</h2>", unsafe_allow_html=True)

col_upload, col_sample = st.columns([2, 1])

with col_upload:
    uploaded_file = st.file_uploader(
        "Upload a Data Science Jobs CSV (e.g., Kaggle Glassdoor dataset)", 
        type=["csv"],
        help="Upload a CSV dataset containing Job Title, Salary Estimate, Job Description, Company Name, etc."
    )

with col_sample:
    st.markdown("<div style='padding-top: 25px;'></div>", unsafe_allow_html=True)
    load_sample = st.button(
        "⚡ Use Sample Dataset (~1100 listings)", 
        use_container_width=True,
        type="primary" if uploaded_file is None else "secondary"
    )

# Determine the active dataset source
data_source = None
is_upload = False

if uploaded_file is not None:
    data_source = uploaded_file
    is_upload = True
elif load_sample or 'df' not in st.session_state:
    sample_path = "data/sample_jobs.csv"
    if os.path.exists(sample_path):
        data_source = sample_path
        is_upload = False
    else:
        st.error(f"Sample dataset not found at {sample_path}. Please run data generation first.")

# Process data if source is active
if data_source is not None:
    try:
        raw_df, cleaned_df = process_data(data_source, is_file_upload=is_upload)
        
        # Save to session state to share across pages
        st.session_state['raw_df'] = raw_df
        st.session_state['df'] = cleaned_df
        st.toast("Dataset loaded and parsed successfully!", icon="✅")
    except Exception as e:
        st.error(f"Error parsing dataset: {e}")
        st.info("Ensure the CSV has column names like 'Job Title', 'Salary Estimate', 'Job Description', etc.")

# Render landing page widgets if dataset is in state
if 'df' in st.session_state:
    df = st.session_state['df']
    raw_df = st.session_state['raw_df']
    
    # 1. Metric Cards
    st.markdown("<h2 class='section-heading'>📈 Key Job Market Metrics</h2>", unsafe_allow_html=True)
    
    total_jobs = len(df)
    avg_salary = df["Avg_Salary"].mean()
    
    # Top role
    top_role = df["Normalized_Role"].value_counts().index[0] if not df.empty else "N/A"
    
    # Top skill
    freq_skills = get_skill_frequencies(df)
    top_skill = freq_skills.index[0] if not freq_skills.empty else "N/A"
    
    # Unique companies & locations
    num_companies = df["Clean_Company"].nunique()
    num_locations = df["State"].nunique()
    
    # Display in glassmorphism grids
    m_col1, m_col2, m_col3 = st.columns(3)
    m_col4, m_col5, m_col6 = st.columns(3)
    
    metrics = [
        (m_col1, f"{total_jobs:,}", "Total Jobs Analyzed"),
        (m_col2, f"${avg_salary:,.0f}", "Average Salary (USD)"),
        (m_col3, top_role, "Top Hiring Job Role"),
        (m_col4, top_skill, "Most In-Demand Skill"),
        (m_col5, f"{num_companies:,}", "Hiring Companies"),
        (m_col6, f"{num_locations:,}", "Unique Job Locations (States)")
    ]
    
    for col, val, label in metrics:
        with col:
            st.markdown(
                f"""
                <div class="glass-card animated-item">
                    <div class="metric-container">
                        <div class="metric-value">{val}</div>
                        <div class="metric-label">{label}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
    # 2. Before vs After Cleaning comparison
    st.markdown("<h2 class='section-heading'>🧼 Data Cleaning & Normalization Audit</h2>", unsafe_allow_html=True)
    
    audit_tab1, audit_tab2 = st.tabs(["🧹 Cleaning Diagnostics", "📄 Clean Dataset Preview"])
    
    with audit_tab1:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Raw Dataset Metrics")
            st.write(f"- **Dimensions**: `{raw_df.shape[0]} rows` x `{raw_df.shape[1]} columns`")
            missing_pct_raw = (raw_df.isnull().sum().sum() / (raw_df.shape[0] * raw_df.shape[1])) * 100
            st.write(f"- **Total Missing Cells**: `{raw_df.isnull().sum().sum()} ({missing_pct_raw:.1f}%)`")
            
            # Check messy salaries
            if "Salary Estimate" in raw_df.columns:
                messy_sample = raw_df["Salary Estimate"].dropna().head(3).tolist()
                st.write(f"- **Sample Raw Salaries**: `{messy_sample}`")
            
            # Duplicates
            raw_dups = raw_df.duplicated().sum()
            st.write(f"- **Duplicate Rows**: `{raw_dups}`")
            
        with c2:
            st.subheader("Cleaned Dataset Metrics")
            st.write(f"- **Dimensions**: `{df.shape[0]} rows` x `{df.shape[1]} columns`")
            missing_pct_cleaned = (df.isnull().sum().sum() / (df.shape[0] * df.shape[1])) * 100
            st.write(f"- **Total Missing Cells**: `{df.isnull().sum().sum()} ({missing_pct_cleaned:.2f}%)` (Imputed/Categorized)")
            
            # Parsed salaries
            parsed_sample = df[["Min_Salary", "Max_Salary", "Avg_Salary"]].head(3).values.tolist()
            parsed_str = [f"${int(x[0]):,}-${int(x[1]):,} (Avg: ${int(x[2]):,})" for x in parsed_sample]
            st.write(f"- **Sample Parsed Salaries**: `{parsed_str}`")
            
            # Experience
            parsed_exp = df["Exp_Required"].head(3).tolist()
            st.write(f"- **Sample Extracted Experience**: `{parsed_exp} years`")
            
        # Clean progress bar
        st.success("Successfully completed data processing including: Salary Parsing (hourly to annual equivalents), Location State Extraction, Job Title Standardization, Experience Term matching, and Duplicate Drop.")
        
    with audit_tab2:
        st.dataframe(df.head(20), use_container_width=True)
        
    st.info("👈 **Use the Sidebar Navigation** to explore deep job trends, interact with Plotly charts, perform skill co-occurrence audits, predict salaries using machine learning, and download reports!")
    
else:
    st.info("Please upload a CSV file or click '⚡ Use Sample Dataset' to begin the exploration!")
