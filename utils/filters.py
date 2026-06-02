import streamlit as st
import pandas as pd
from utils.regex_skills import SKILL_PATTERNS

def render_sidebar_filters(df):
    """
    Renders standard dashboard filters in the Streamlit sidebar.
    Returns the filtered DataFrame.
    """
    st.sidebar.markdown("### 🔍 Filter Listings")
    
    # 1. Salary Filter
    min_sal = float(df["Avg_Salary"].min())
    max_sal = float(df["Avg_Salary"].max())
    # Round to nearest 5k
    min_sal_rd = max(0.0, float(min_sal // 5000 * 5000))
    max_sal_rd = float((max_sal // 5000 + 1) * 5000)
    
    salary_range = st.sidebar.slider(
        "Average Salary Range ($)",
        min_value=min_sal_rd,
        max_value=max_sal_rd,
        value=(min_sal_rd, max_sal_rd),
        step=5000.0,
        format="$%d"
    )
    
    # 2. Experience Filter
    max_exp = int(df["Exp_Required"].max())
    exp_range = st.sidebar.slider(
        "Required Experience (Years)",
        min_value=0,
        max_value=max(5, max_exp),
        value=(0, max(5, max_exp)),
        step=1
    )
    
    # 3. Work Type Filter (Remote/Hybrid/Onsite)
    work_types = sorted(df["Work_Type"].dropna().unique().tolist())
    selected_work_types = st.sidebar.multiselect(
        "Work Structure",
        options=work_types,
        default=work_types
    )
    
    # 4. Role Filter
    roles = sorted(df["Normalized_Role"].dropna().unique().tolist())
    selected_roles = st.sidebar.multiselect(
        "Job Role",
        options=roles,
        default=roles
    )
    
    # 5. State Filter
    states = sorted(df["State"].dropna().unique().tolist())
    selected_states = st.sidebar.multiselect(
        "Location (State Code)",
        options=states,
        default=states
    )
    
    # 6. Skill Filter
    skills = list(SKILL_PATTERNS.keys())
    selected_skills = st.sidebar.multiselect(
        "Skills Required",
        options=skills,
        default=[]
    )
    
    skill_match_mode = "Any"
    if len(selected_skills) > 0:
        skill_match_mode = st.sidebar.radio(
            "Skill Matching Logic",
            options=["Any (OR)", "All (AND)"],
            horizontal=True
        )
        
    # Apply filtering
    filtered_df = df.copy()
    
    # Salary
    filtered_df = filtered_df[
        (filtered_df["Avg_Salary"] >= salary_range[0]) & 
        (filtered_df["Avg_Salary"] <= salary_range[1])
    ]
    
    # Experience
    filtered_df = filtered_df[
        (filtered_df["Exp_Required"] >= exp_range[0]) & 
        (filtered_df["Exp_Required"] <= exp_range[1])
    ]
    
    # Work Type
    if selected_work_types:
        filtered_df = filtered_df[filtered_df["Work_Type"].isin(selected_work_types)]
    else:
        filtered_df = pd.DataFrame(columns=df.columns) # empty if none selected
        
    # Role
    if selected_roles:
        filtered_df = filtered_df[filtered_df["Normalized_Role"].isin(selected_roles)]
    else:
        filtered_df = pd.DataFrame(columns=df.columns)
        
    # State
    if selected_states:
        filtered_df = filtered_df[filtered_df["State"].isin(selected_states)]
    else:
        filtered_df = pd.DataFrame(columns=df.columns)
        
    # Skills
    if selected_skills:
        if "All" in skill_match_mode:
            # Match jobs having ALL selected skills
            for skill in selected_skills:
                filtered_df = filtered_df[filtered_df[skill] == 1]
        else:
            # Match jobs having ANY of the selected skills
            skill_mask = None
            for skill in selected_skills:
                if skill_mask is None:
                    skill_mask = (filtered_df[skill] == 1)
                else:
                    skill_mask = skill_mask | (filtered_df[skill] == 1)
            filtered_df = filtered_df[skill_mask]
            
    # Display summary at bottom of sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Results matched**: `{len(filtered_df)}` / `{len(df)}` jobs")
    
    return filtered_df
