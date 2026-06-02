import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from utils.regex_skills import SKILL_PATTERNS

def generate_market_insights(df):
    """
    Analyzes the cleaned dataframe and returns a dictionary of insights.
    """
    insights = {}
    
    # 1. Top 10 skills
    from utils.regex_skills import get_skill_frequencies
    freq_df = get_skill_frequencies(df)
    insights['top_skills'] = freq_df.head(10).to_dict(orient='index')
    
    # 2. Highest paying technologies
    # For each skill, calculate average salary when skill is present
    skill_salaries = {}
    for skill in SKILL_PATTERNS.keys():
        if skill in df.columns:
            has_skill = df[df[skill] == 1]
            if len(has_skill) >= 5: # Min 5 listings to be stable
                skill_salaries[skill] = has_skill['Avg_Salary'].mean()
                
    sorted_skills_by_sal = sorted(skill_salaries.items(), key=lambda x: x[1], reverse=True)
    insights['high_paying_skills'] = sorted_skills_by_sal[:8]
    
    # 3. Best cities for data science jobs (High salary & reasonable count)
    city_salaries = df.groupby('City').agg(
        Avg_Sal=('Avg_Salary', 'mean'),
        Count=('Avg_Salary', 'count')
    ).reset_index()
    # Filter for cities with at least 5 jobs, then sort by salary
    best_cities = city_salaries[city_salaries['Count'] >= 5].sort_values(by='Avg_Sal', ascending=False).head(5)
    insights['best_cities'] = best_cities.to_dict(orient='records')
    
    # 4. Junior vs Senior trends
    seniority_stats = df.groupby('Seniority Level').agg(
        Avg_Sal=('Avg_Salary', 'mean'),
        Count=('Avg_Salary', 'count'),
        Avg_Exp=('Exp_Required', 'mean')
    ).reset_index()
    insights['seniority'] = seniority_stats.to_dict(orient='records')
    
    # 5. Valuable skill combinations (check co-occurrence)
    # Find jobs with multiple top skills (e.g. Python + SQL, or Python + PyTorch)
    # We can compute percentages of jobs that have both
    combinations = []
    combo_pairs = [
        ("Python", "SQL"),
        ("Python", "Machine Learning"),
        ("Machine Learning", "Deep Learning"),
        ("Python", "Spark"),
        ("SQL", "Tableau"),
        ("Python", "AWS"),
        ("Deep Learning", "PyTorch"),
        ("SQL", "Power BI")
    ]
    for skill_a, skill_b in combo_pairs:
        if skill_a in df.columns and skill_b in df.columns:
            both_count = df[(df[skill_a] == 1) & (df[skill_b] == 1)].shape[0]
            pct = (both_count / len(df)) * 100
            combinations.append({
                "combo": f"{skill_a} + {skill_b}",
                "count": both_count,
                "percentage": round(pct, 1)
            })
    insights['skill_combinations'] = sorted(combinations, key=lambda x: x['count'], reverse=True)
    
    return insights

def train_salary_predictor(df):
    """
    Trains a Scikit-Learn Pipeline (OneHotEncoder + RandomForestRegressor) to predict salaries.
    """
    # Prepare X and y
    # Features: Normalized_Role, State, Work_Type, Exp_Required, plus all skill columns
    skill_cols = list(SKILL_PATTERNS.keys())
    # Ensure they exist in df
    skills_in_df = [s for s in skill_cols if s in df.columns]
    
    cat_features = ['Normalized_Role', 'State', 'Work_Type']
    num_features = ['Exp_Required'] + skills_in_df
    
    features = cat_features + num_features
    X = df[features].copy()
    y = df['Avg_Salary'].copy()
    
    # Impute missing states or roles
    for col in cat_features:
        X[col] = X[col].fillna('Unknown')
    X['Exp_Required'] = X['Exp_Required'].fillna(0)
    
    # Define Column Transformer for OneHotEncoding
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat_features)
        ],
        remainder='passthrough'
    )
    
    # Random Forest Regressor works well with both categorical and numeric indicators
    model_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(n_estimators=50, random_state=42, max_depth=10))
    ])
    
    # Train the pipeline
    model_pipeline.fit(X, y)
    
    return model_pipeline, features

def predict_salary(pipeline, normalized_role, state, work_type, exp_required, selected_skills):
    """
    Predicts salary using the trained pipeline.
    """
    # Create input row dictionary
    input_dict = {
        'Normalized_Role': normalized_role,
        'State': state,
        'Work_Type': work_type,
        'Exp_Required': float(exp_required)
    }
    
    # Add skills
    for skill in SKILL_PATTERNS.keys():
        input_dict[skill] = 1 if skill in selected_skills else 0
        
    input_df = pd.DataFrame([input_dict])
    
    # Make prediction
    prediction = pipeline.predict(input_df)[0]
    return float(prediction)

def get_skill_recommendations(df, current_skills, top_n=5):
    """
    Recommends top complementary skills based on user's current skills.
    Looks at jobs requiring the user's current skills, and finds the most frequent
    co-occurring skills that the user does not currently know.
    """
    if not current_skills:
        # If no skills provided, recommend overall top skills
        from utils.regex_skills import get_skill_frequencies
        freq_df = get_skill_frequencies(df)
        return freq_df.head(top_n).index.tolist()
        
    # Filter dataset to jobs requiring AT LEAST one of the current skills
    # Preferably all, but if it narrows down too much, do logical OR
    query_mask = None
    for skill in current_skills:
        if skill in df.columns:
            if query_mask is None:
                query_mask = (df[skill] == 1)
            else:
                query_mask = query_mask | (df[skill] == 1)
                
    if query_mask is None:
        return []
        
    filtered_df = df[query_mask]
    
    # Calculate skill frequency in this filtered subset
    from utils.regex_skills import get_skill_frequencies
    freq_df = get_skill_frequencies(filtered_df)
    
    # Exclude skills currently owned
    recommendations = []
    for skill, row in freq_df.iterrows():
        if skill not in current_skills:
            recommendations.append({
                "skill": skill,
                "percentage": row['Percentage'],
                "count": int(row['Count'])
            })
            
    # Return top N
    return recommendations[:top_n]

def analyze_sentiment_description(desc_text):
    """
    Performs a lightweight, dictionary-based sentiment scoring on job description text.
    Classifies description sentiment into positive/inspiring, demanding/structured, or neutral.
    """
    if pd.isna(desc_text) or not isinstance(desc_text, str):
        return "Neutral"
        
    text = desc_text.lower()
    
    # Define positive/growth keywords vs demanding/intense keywords
    positive_words = [
        "growth", "innovative", "dynamic", "excellent", "passionate", "collaborative", 
        "cutting-edge", "exciting", "learn", "flexible", "mentorship", "supportive",
        "diversity", "inclusive", "creative", "empower", "opportunity"
    ]
    
    demanding_words = [
        "required", "must have", "strict", "fast-paced", "tight deadlines", "demanding",
        "work overtime", "under pressure", "heavy workload", "long hours", "rigorous"
    ]
    
    pos_count = sum(1 for w in positive_words if w in text)
    neg_count = sum(1 for w in demanding_words if w in text)
    
    score = pos_count - neg_count
    
    if score > 1:
        return "Positive / Inspiring"
    elif score < -1:
        return "Demanding / Structured"
    else:
        return "Balanced / Neutral"

