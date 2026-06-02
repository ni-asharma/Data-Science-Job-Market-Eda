import pandas as pd
import numpy as np
import re

def clean_company_name(company_val):
    """
    Cleans company names. Typically Glassdoor datasets have rating appended at the end of the text.
    E.g. "Google\n4.5" -> "Google"
    """
    if pd.isna(company_val):
        return "Unknown"
    company_str = str(company_val)
    if "\n" in company_str:
        return company_str.split("\n")[0].strip()
    return company_str.strip()

def parse_single_salary(salary_str):
    """
    Parses a single salary estimate string into (min_salary, max_salary, is_hourly).
    Returns (np.nan, np.nan, False) if parsing fails.
    Values are returned in USD (annual equivalent).
    """
    if pd.isna(salary_str) or not isinstance(salary_str, str):
        return np.nan, np.nan, False
        
    s = salary_str.lower().strip()
    
    # Check if hourly
    is_hourly = False
    if "hour" in s or "/hr" in s or "per hour" in s:
        is_hourly = True
        
    # Remove commas, dollar signs, and other text
    s = s.replace(",", "").replace("$", "")
    s = re.sub(r'\(glassdoor\s*est\.\)', '', s)
    s = re.sub(r'employer\s*est\.', '', s)
    s = s.replace("/yr", "").replace("yr", "")
    
    # Extract numbers
    # Patterns like 100k-150k or 100000-150000 or 45-65
    numbers = re.findall(r'\d+', s)
    
    if len(numbers) >= 2:
        try:
            val1 = float(numbers[0])
            val2 = float(numbers[1])
            
            # Handle 'k' multiplier
            # If numbers are small and not hourly, they represent thousands
            # (e.g. 100-150 instead of 100000-150000)
            if not is_hourly:
                if val1 < 1000:
                    val1 *= 1000
                if val2 < 1000:
                    val2 *= 1000
            else:
                # Hourly to annual: multiply hourly rate by 2000 (40 hrs/week * 50 weeks)
                val1 *= 2000
                val2 *= 2000
                
            return min(val1, val2), max(val1, val2), is_hourly
        except ValueError:
            return np.nan, np.nan, False
    elif len(numbers) == 1:
        try:
            val = float(numbers[0])
            if not is_hourly:
                if val < 1000:
                    val *= 1000
            else:
                val *= 2000
            return val, val, is_hourly
        except ValueError:
            return np.nan, np.nan, False
            
    return np.nan, np.nan, False

def extract_experience(desc_val):
    """
    Extracts minimum years of experience required from the job description.
    Returns 0 if no experience requirement is explicitly mentioned.
    """
    if pd.isna(desc_val) or not isinstance(desc_val, str):
        return 0
        
    desc = desc_val.lower()
    
    # Look for patterns like "5+ years", "3 to 5 years", "minimum 4 years", "1-3 years"
    patterns = [
        r'(\d+)\s*-\s*(\d+)\s*years?',          # "3-5 years" or "1 - 3 years"
        r'(\d+)\s*to\s*(\d+)\s*years?',         # "3 to 5 years"
        r'(\d+)\s*\+\s*years?',                 # "5+ years"
        r'(\d+)\s*years?\s*of\s*experience',    # "3 years of experience"
        r'minimum\s*of\s*(\d+)\s*years?',        # "minimum of 2 years"
        r'at\s*least\s*(\d+)\s*years?',         # "at least 4 years"
        r'(\d+)\s*yr\b'                         # "3 yr"
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, desc)
        if matches:
            # Handle tuple matches from groups
            match = matches[0]
            if isinstance(match, tuple):
                # Return the minimum from range, e.g. "3-5 years" -> 3
                try:
                    return int(match[0])
                except ValueError:
                    continue
            else:
                try:
                    return int(match)
                except ValueError:
                    continue
                    
    return 0

def normalize_title(title_val):
    """
    Normalizes messy job titles into standardized job roles.
    """
    if pd.isna(title_val):
        return "Other"
    
    t = str(title_val).lower().strip()
    
    if "data scientist" in t or "data science" in t:
        return "Data Scientist"
    elif "machine learning" in t or "ml" in t or "nlp" in t or "deep learning" in t or "ai engineer" in t or "artificial intelligence" in t:
        return "Machine Learning Engineer"
    elif "data engineer" in t or "database engineer" in t or "etl" in t:
        return "Data Engineer"
    elif "business analyst" in t or "bi analyst" in t:
        return "Business Analyst"
    elif "data analyst" in t or "analytics" in t or "analyst" in t:
        return "Data Analyst"
    else:
        return "Other"

def normalize_location(loc_val, title_val=""):
    """
    Parses location into State, City, and Work Type (Remote, Hybrid, Onsite).
    Returns a dict with State, City, and Work_Type.
    """
    state = "Unknown"
    city = "Unknown"
    work_type = "Onsite"
    
    title_str = str(title_val).lower() if not pd.isna(title_val) else ""
    
    if pd.isna(loc_val):
        loc_str = ""
    else:
        loc_str = str(loc_val).strip()
        
    loc_lower = loc_str.lower()
    
    # Determine work type
    if "remote" in loc_lower or "remote" in title_str:
        work_type = "Remote"
        state = "Remote"
        city = "Remote"
    elif "hybrid" in loc_lower or "hybrid" in title_str:
        work_type = "Hybrid"
    else:
        work_type = "Onsite"
        
    # Extract City and State from city, state format
    if loc_str and "," in loc_str:
        parts = loc_str.split(",")
        city = parts[0].strip()
        state_part = parts[1].strip()
        # Clean state part (e.g. "CA 94103" -> "CA")
        state_match = re.search(r'\b[a-zA-Z]{2}\b', state_part)
        if state_match:
            state = state_match.group(0).upper()
        else:
            state = state_part
            
    elif loc_str and work_type != "Remote":
        city = loc_str
        state = "USA"
        
    return {
        "Cleaned_State": state,
        "Cleaned_City": city,
        "Work_Type": work_type
    }

def clean_dataset(df):
    """
    Cleans the entire dataset and adds parsed columns.
    Returns the cleaned DataFrame.
    """
    # 1. Copy dataframe
    cleaned_df = df.copy()
    
    # 2. Remove duplicates
    cleaned_df.drop_duplicates(inplace=True)
    
    # 3. Clean Company Name
    if "Company Name" in cleaned_df.columns:
        cleaned_df["Clean_Company"] = cleaned_df["Company Name"].apply(clean_company_name)
    else:
        cleaned_df["Clean_Company"] = "Unknown"
        
    # 4. Parse Salaries
    if "Salary Estimate" in cleaned_df.columns:
        salaries = cleaned_df["Salary Estimate"].apply(parse_single_salary)
        cleaned_df["Min_Salary"] = [s[0] for s in salaries]
        cleaned_df["Max_Salary"] = [s[1] for s in salaries]
        cleaned_df["Is_Hourly"] = [s[2] for s in salaries]
        # Impute missing salary values with median
        median_min = cleaned_df["Min_Salary"].median()
        median_max = cleaned_df["Max_Salary"].median()
        cleaned_df["Min_Salary"] = cleaned_df["Min_Salary"].fillna(median_min if not pd.isna(median_min) else 80000)
        cleaned_df["Max_Salary"] = cleaned_df["Max_Salary"].fillna(median_max if not pd.isna(median_max) else 120000)
        cleaned_df["Avg_Salary"] = (cleaned_df["Min_Salary"] + cleaned_df["Max_Salary"]) / 2
    else:
        cleaned_df["Min_Salary"] = 80000.0
        cleaned_df["Max_Salary"] = 120000.0
        cleaned_df["Avg_Salary"] = 100000.0
        cleaned_df["Is_Hourly"] = False
        
    # 5. Extract Experience
    if "Job Description" in cleaned_df.columns:
        cleaned_df["Exp_Required"] = cleaned_df["Job Description"].apply(extract_experience)
    else:
        cleaned_df["Exp_Required"] = 0
        
    # 6. Normalize Job Titles
    if "Job Title" in cleaned_df.columns:
        cleaned_df["Normalized_Role"] = cleaned_df["Job Title"].apply(normalize_title)
    else:
        cleaned_df["Normalized_Role"] = "Other"
        
    # 7. Normalize Location
    if "Location" in cleaned_df.columns:
        locations_parsed = [
            normalize_location(row["Location"], row.get("Job Title", ""))
            for _, row in cleaned_df.iterrows()
        ]
        cleaned_df["State"] = [l["Cleaned_State"] for l in locations_parsed]
        cleaned_df["City"] = [l["Cleaned_City"] for l in locations_parsed]
        cleaned_df["Work_Type"] = [l["Work_Type"] for l in locations_parsed]
    else:
        cleaned_df["State"] = "Unknown"
        cleaned_df["City"] = "Unknown"
        cleaned_df["Work_Type"] = "Onsite"
        
    # 8. Clean Numeric columns like Rating
    if "Rating" in cleaned_df.columns:
        # Values like -1 or NaN are converted to median or NaN
        cleaned_df["Rating"] = pd.to_numeric(cleaned_df["Rating"], errors="coerce")
        cleaned_df["Rating"] = cleaned_df["Rating"].apply(lambda x: np.nan if x < 0 else x)
        median_rating = cleaned_df["Rating"].median()
        cleaned_df["Rating"] = cleaned_df["Rating"].fillna(median_rating if not pd.isna(median_rating) else 4.0)
    else:
        cleaned_df["Rating"] = 4.0
        
    # 9. Handle Null Values in categorical columns
    categorical_cols = ["Industry", "Size", "Revenue", "Type of ownership", "Seniority Level", "Employment Type"]
    for col in categorical_cols:
        if col in cleaned_df.columns:
            cleaned_df[col] = cleaned_df[col].fillna("Unknown").replace("-1", "Unknown")
        else:
            cleaned_df[col] = "Unknown"
            
    return cleaned_df
