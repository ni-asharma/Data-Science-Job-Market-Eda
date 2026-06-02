import pandas as pd
import numpy as np
import re

# Define precise regex patterns for key data science skills
SKILL_PATTERNS = {
    "Python": r'\bpython\b',
    "SQL": r'\bsql\b|\bpostgresql\b|\bmysql\b|\bsqlite\b|\bpl/sql\b',
    "R": r'\b[rR]\b', # Note: word boundary for single character
    "Excel": r'\bexcel\b|\bmicrosoft excel\b|\bxls\b',
    "Tableau": r'\btableau\b',
    "Power BI": r'\bpower\s?bi\b|\bpbi\b',
    "Machine Learning": r'\bmachine\s?learning\b|\bml\b',
    "Deep Learning": r'\bdeep\s?learning\b',
    "NLP": r'\bnlp\b|\bnatural\s?language\s?processing\b',
    "TensorFlow": r'\btensorflow\b',
    "PyTorch": r'\bpytorch\b|\btorch\b',
    "AWS": r'\baws\b|\bamazon\s?web\s?services\b',
    "Azure": r'\bazure\b|\bmicrosoft azure\b',
    "GCP": r'\bgcp\b|\bgoogle\s?cloud\b',
    "Spark": r'\bspark\b|\bpyspark\b|\bapache\s?spark\b',
    "Hadoop": r'\bhadoop\b|\bmapreduce\b',
    "Git": r'\bgit\b|\bgithub\b|\bgitlab\b',
    "Docker": r'\bdocker\b',
    "Kubernetes": r'\bkubernetes\b|\bk8s\b',
    "Statistics": r'\bstatistics?\b|\bstatistical\b|\bprobability\b|\bhypothesis testing\b',
    "Communication": r'\bcommunication\b|\bverbal\b|\bwritten\b|\bpresentation\s?skills\b|\bpresenting\b'
}

def extract_skills_from_text(text, patterns=SKILL_PATTERNS):
    """
    Checks for the presence of each skill in a text.
    Returns a dictionary of {skill_name: 1 or 0}.
    """
    if pd.isna(text) or not isinstance(text, str):
        return {skill: 0 for skill in patterns}
        
    text_lower = text.lower()
    matches = {}
    for skill, pattern in patterns.items():
        # Compile pattern with case-insensitive search
        # Special check for R to ensure it is not part of a word or noise
        if skill == "R":
            # Using case-sensitive for single letter R since 'r' is extremely common,
            # or boundary matching that ensures it is standing alone in uppercase,
            # or in lists like "Python, R, SQL".
            # Let's search text (original casing) for R
            match = re.search(r'\bR\b', text)
            matches[skill] = 1 if match else 0
        else:
            match = re.search(pattern, text_lower)
            matches[skill] = 1 if match else 0
            
    return matches

def add_skills_to_df(df, desc_col="Job Description", patterns=SKILL_PATTERNS):
    """
    Parses the description column and appends skill indicators (0 or 1) as columns.
    """
    if desc_col not in df.columns:
        # Create dummy zero columns if description is missing
        for skill in patterns:
            df[skill] = 0
        return df
        
    # Apply extraction to all descriptions
    skills_series = df[desc_col].apply(lambda x: extract_skills_from_text(x, patterns))
    skills_df = pd.DataFrame(skills_series.tolist(), index=df.index)
    
    # Concatenate columns
    res_df = pd.concat([df, skills_df], axis=1)
    return res_df

def get_skill_frequencies(df, skills_list=None):
    """
    Calculates the percentage and frequency count of each skill in the dataset.
    """
    if skills_list is None:
        skills_list = list(SKILL_PATTERNS.keys())
        
    # Ensure they exist in df
    valid_skills = [s for s in skills_list if s in df.columns]
    if not valid_skills:
        return pd.DataFrame(columns=["Count", "Percentage"])
        
    counts = df[valid_skills].sum().astype(int)
    percentages = (df[valid_skills].mean() * 100).round(1)
    
    freq_df = pd.DataFrame({
        "Count": counts,
        "Percentage": percentages
    }).sort_values(by="Count", ascending=False)
    
    return freq_df

def get_skill_cooccurrence(df, skills_list=None):
    """
    Calculates the co-occurrence matrix for skills.
    Value at (i, j) represents how many times skill i and skill j appear together.
    """
    if skills_list is None:
        skills_list = list(SKILL_PATTERNS.keys())
        
    valid_skills = [s for s in skills_list if s in df.columns]
    if not valid_skills:
        return pd.DataFrame()
        
    skills_data = df[valid_skills]
    
    # Matrix dot product of transpose of the matrix with itself
    co_matrix = np.dot(skills_data.T, skills_data)
    
    co_df = pd.DataFrame(co_matrix, index=valid_skills, columns=valid_skills)
    return co_df
