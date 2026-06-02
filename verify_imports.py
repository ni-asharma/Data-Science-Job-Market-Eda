import os
import sys

def verify():
    print("Starting automated imports and pipeline verification...")
    
    # Check paths
    project_dir = "C:/Users/ASUS/.gemini/antigravity/scratch/data_science_job_market_eda"
    sys.path.append(project_dir)
    
    # 1. Test Dataset exists
    sample_path = os.path.join(project_dir, "data", "sample_jobs.csv")
    if not os.path.exists(sample_path):
        print(f"❌ Error: Sample dataset does not exist at {sample_path}")
        return False
    print("✅ Sample dataset exists.")
    
    # 2. Try importing modules
    try:
        import pandas as pd
        import numpy as np
        from utils.cleaning import clean_dataset
        from utils.regex_skills import add_skills_to_df, get_skill_frequencies
        from utils.insights import train_salary_predictor, predict_salary, get_skill_recommendations
        from utils.filters import render_sidebar_filters
        print("✅ All module imports successful.")
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False
        
    # 3. Test pipeline run
    try:
        df = pd.read_csv(sample_path)
        print(f"Loaded {len(df)} raw rows successfully.")
        
        cleaned = clean_dataset(df)
        print("✅ Data cleaning complete.")
        
        skills_df = add_skills_to_df(cleaned)
        print("✅ Regex skill extraction complete.")
        
        # Test ML training
        model, features = train_salary_predictor(skills_df)
        print("✅ ML Salary Predictor trained successfully.")
        
        # Test single prediction
        est = predict_salary(model, "Data Scientist", "CA", "Remote", 3, ["Python", "SQL", "Machine Learning"])
        print(f"✅ Prediction test: Estimated salary is ${est:,.2f}")
        
    except Exception as e:
        print(f"❌ Processing error: {e}")
        return False
        
    print("\n🎉 Verification SUCCESSFUL! All scripts are syntactically correct and functioning.")
    return True

if __name__ == "__main__":
    success = verify()
    sys.exit(0 if success else 1)
