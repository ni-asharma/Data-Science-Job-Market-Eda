import streamlit as st
import os
import pandas as pd
import numpy as np
import plotly.express as px
from utils.insights import train_salary_predictor, predict_salary, get_skill_recommendations, analyze_sentiment_description
from utils.visualizations import THEME_COLORS, apply_chart_layout
from utils.filters import render_sidebar_filters
from utils.regex_skills import SKILL_PATTERNS

# Set page config
st.set_page_config(page_title="Advanced Analytics & ML", page_icon="🤖", layout="wide")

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

# Train ML model on full cleaned dataset (cached)
@st.cache_resource
def load_trained_model(_df):
    """
    Trains the salary predictor pipeline on the full dataset.
    """
    model_pipeline, features = train_salary_predictor(_df)
    return model_pipeline, features

with st.spinner("Training Salary Predictor Model..."):
    try:
        model, model_features = load_trained_model(df)
    except Exception as e:
        st.error(f"Error training model: {e}")
        st.stop()

# Render sidebar filters and get filtered dataset for visual parts
filtered_df = render_sidebar_filters(df)

# Page header
st.markdown(
    """
    <div class="header-container animated-item">
        <h1 class="header-title">Advanced Analytics & ML Engine</h1>
        <p class="header-subtitle">Estimate market salaries with Random Forest Regressors, get skill advisor insights, and audit listing sentiment</p>
    </div>
    """,
    unsafe_allow_html=True
)

tab_predictor, tab_advisor, tab_sentiment = st.tabs([
    "💵 ML Salary Predictor", 
    "🧠 Complementary Skill Advisor", 
    "🎭 Job Sentiment NLP Analysis"
])

# 1. Salary Predictor Tab
with tab_predictor:
    st.markdown("<h3 class='section-heading'>💵 Estimate Your Market Worth</h3>", unsafe_allow_html=True)
    st.write("Enter your profile details below to predict a tailored market salary based on current hiring data.")
    
    col_form, col_pred = st.columns([3, 2])
    
    with col_form:
        pred_role = st.selectbox(
            "Select Job Role",
            options=sorted(df["Normalized_Role"].unique().tolist())
        )
        
        pred_state = st.selectbox(
            "Target State Location",
            options=sorted(df["State"].unique().tolist())
        )
        
        pred_work = st.selectbox(
            "Work Structure",
            options=sorted(df["Work_Type"].unique().tolist())
        )
        
        pred_exp = st.slider(
            "Years of Relevant Experience",
            min_value=0,
            max_value=15,
            value=3
        )
        
        pred_skills = st.multiselect(
            "Select Technical Skills you possess",
            options=list(SKILL_PATTERNS.keys()),
            default=["Python", "SQL"]
        )
        
        estimate_btn = st.button("🔮 Calculate Salary Estimate", use_container_width=True, type="primary")
        
    with col_pred:
        st.markdown("<div style='padding-top: 15px;'></div>", unsafe_allow_html=True)
        if estimate_btn or 'prediction_val' in st.session_state:
            # Run prediction
            predicted_val = predict_salary(model, pred_role, pred_state, pred_work, pred_exp, pred_skills)
            st.session_state['prediction_val'] = predicted_val
            
            # Simple confidence intervals
            std_dev = df['Avg_Salary'].std()
            if pd.isna(std_dev):
                std_dev = 15000.0
            margin = std_dev * 0.25 # arbitrary standard margin
            low_bound = max(30000.0, predicted_val - margin)
            high_bound = predicted_val + margin
            
            st.markdown(
                f"""
                <div class="glass-card animated-item" style="text-align: center;">
                    <h4>Estimated Market Salary</h4>
                    <div class="metric-value">${predicted_val:,.0f}</div>
                    <p style="color:#9CA3AF; margin-bottom:1.5rem;">Per Year (Annual Equivalent)</p>
                    
                    <div style="display:flex; justify-content: space-around; border-top:1px solid #374151; padding-top:1rem;">
                        <div>
                            <div style="font-size:0.85rem; color:#9CA3AF;">LOW RANGE</div>
                            <div style="font-size:1.2rem; font-weight:700; color:#818CF8;">${low_bound:,.0f}</div>
                        </div>
                        <div>
                            <div style="font-size:0.85rem; color:#9CA3AF;">HIGH RANGE</div>
                            <div style="font-size:1.2rem; font-weight:700; color:#EC4899;">${high_bound:,.0f}</div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # Explain features
            st.markdown(
                f"""
                <div class="glass-card animated-item" style="margin-top:15px; font-size:0.9rem;">
                    <h5>📝 Feature Importance Insights</h5>
                    - <b>Location Premium</b>: Salaries in locations like <code>{pred_state}</code> are heavily influenced by local market indexations.
                    <br>- <b>Experience Weight</b>: <code>{pred_exp} years</code> of experience acts as a strong linear scaler in the regression model.
                    <br>- <b>Skill Stack</b>: possessing <code>{", ".join(pred_skills) if pred_skills else "none"}</code> added technical coefficients to your baseline estimate.
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.info("👈 Enter your details and click the button to generate an estimate!")

# 2. Skill Advisor Tab
with tab_advisor:
    st.markdown("<h3 class='section-heading'>🧠 Skill Recommendation Engine</h3>", unsafe_allow_html=True)
    st.write("Select the technical skills you already have, and our engine will recommend the most high-value complementary skills to learn next based on market co-occurrence.")
    
    current_skills_select = st.multiselect(
        "Select your Current Skills",
        options=list(SKILL_PATTERNS.keys()),
        default=["Python"]
    )
    
    if current_skills_select:
        recs = get_skill_recommendations(df, current_skills_select)
        
        if recs:
            st.write("#### 🎯 Recommended Skills to Learn Next:")
            
            for idx, rec in enumerate(recs):
                skill_name = rec['skill']
                pct = rec['percentage']
                cnt = rec['count']
                
                st.markdown(
                    f"""
                    <div class="glass-card animated-item">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <div>
                                <span style="font-size:1.2rem; font-weight:700; color:#818CF8; margin-right:15px;">#{idx+1} {skill_name}</span>
                                <span class="badge-pill">High demand match</span>
                            </div>
                            <div style="text-align:right;">
                                <div style="font-size:1.3rem; font-weight:800; color:#EC4899;">{pct}%</div>
                                <div style="font-size:0.8rem; color:#9CA3AF;">of matching jobs require this</div>
                            </div>
                        </div>
                        <p style="margin-top:10px; margin-bottom:0; font-size:0.9rem;">
                            There are <b>{cnt} listings</b> requiring <b>{skill_name}</b> that also search for your current skills: <i>{", ".join(current_skills_select)}</i>. Learning this skill will help you qualify for these listings.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.info("No complementary skills found. Adjust your current skills.")
    else:
        st.info("Select at least one skill in the dropdown to get recommendations!")

# 3. Sentiment Analysis Tab
with tab_sentiment:
    st.markdown("<h3 class='section-heading'>🎭 Job Description Sentiment Audit</h3>", unsafe_allow_html=True)
    st.write("This audit analyzes the textual tone of job descriptions in your filtered dataset, categorizing them based on positive/growth language versus demanding requirements.")
    
    # Calculate sentiment for each row in filtered dataset
    with st.spinner("Analyzing text sentiment..."):
        # We can create a copy and apply sentiment analysis
        sent_df = filtered_df.copy()
        sent_df["Sentiment"] = sent_df["Job Description"].apply(analyze_sentiment_description)
        
    s_counts = sent_df["Sentiment"].value_counts().reset_index()
    s_counts.columns = ["Tone Category", "Listing Count"]
    
    col_sent_chart, col_sent_desc = st.columns([3, 2])
    
    with col_sent_chart:
        fig_sent = px.pie(
            s_counts,
            values="Listing Count",
            names="Tone Category",
            hole=0.4,
            title="Job Description Tone Distribution",
            color="Tone Category",
            color_discrete_map={
                "Positive / Inspiring": "#3B82F6",    # Blue
                "Demanding / Structured": "#EC4899", # Pink
                "Balanced / Neutral": "#9CA3AF"      # Gray
            }
        )
        st.plotly_chart(apply_chart_layout(fig_sent), use_container_width=True)
        
    with col_sent_desc:
        st.markdown("<div style='padding-top: 15px;'></div>", unsafe_allow_html=True)
        st.markdown(
            """
            <div class="glass-card animated-item">
                <h4>🔍 What does this mean?</h4>
                <p>
                    - <b>Positive / Inspiring</b> job posts use heavy encouraging vocabulary surrounding <i>"growth", "learning", "innovation", "diversity"</i>, and <i>"collaboration"</i>. These often correspond to modern startup cultures or mature engineering firms looking to mentor.
                </p>
                <p>
                    - <b>Demanding / Structured</b> job posts focus heavily on strict requirements, keywords like <i>"under pressure", "must have", "strict deadlines", "heavy workload"</i>. These represent high-intensity environments or strictly standardized roles.
                </p>
                <p>
                    - <b>Balanced / Neutral</b> job descriptions are standard listings listing tasks and requirements without emotional framing.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
