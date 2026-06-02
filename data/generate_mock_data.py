import csv
import random
import os

# Set seed for reproducibility
random.seed(42)

roles = [
    "Data Scientist", "Senior Data Scientist", "Lead Data Scientist", "Principal Data Scientist",
    "Data Analyst", "Senior Data Analyst", "Junior Data Analyst", "Business Analyst", "Senior Business Analyst",
    "Data Engineer", "Senior Data Engineer", "Machine Learning Engineer", "Senior Machine Learning Engineer",
    "MLOps Engineer", "NLP Research Scientist", "AI Engineer", "Director of Data Science", "Analytics Manager"
]

companies = [
    "Google", "Meta", "Amazon", "Microsoft", "Apple", "Netflix", "Salesforce", "Nvidia", "OpenAI",
    "Stripe", "Airbnb", "Uber", "Lyft", "Spotify", "DataTech Solutions", "InnoData Labs",
    "HealthPulse AI", "FinanceFlow", "RetailPulse", "AutoDrive ML", "CloudScale", "QuantGroup",
    "BioGenetics", "CyberShield", "EduTech Corp", "LogisticsGenie", "MarketVision", "AlphaAnalytics"
]

locations = [
    "San Francisco, CA", "New York, NY", "Austin, TX", "Seattle, WA", "Boston, MA", "Chicago, IL",
    "Los Angeles, CA", "Denver, CO", "Atlanta, GA", "Washington, DC", "San Diego, CA", "Dallas, TX",
    "San Jose, CA", "Pittsburgh, PA", "Portland, OR", "Boulder, CO", "Remote, USA", "Hybrid - New York, NY",
    "Hybrid - San Francisco, CA", "Hybrid - Austin, TX"
]

industries = [
    "Technology", "Finance & Banking", "Healthcare & Biotech", "E-commerce & Retail",
    "Automotive & Autonomous Vehicles", "Consulting & Professional Services",
    "Entertainment & Media", "Cybersecurity", "Education Tech", "Logistics & Supply Chain"
]

ownership_types = [
    "Company - Public", "Company - Private", "Subsidiary or Business Segment",
    "Nonprofit Organization", "Government Entity", "Self-employed"
]

sizes = [
    "1 to 50 employees", "51 to 200 employees", "201 to 500 employees",
    "510 to 1000 employees", "1001 to 5000 employees", "5001 to 10000 employees",
    "10000+ employees", "Unknown"
]

revenues = [
    "Less than $1 million (USD)", "$1 to $5 million (USD)", "$5 to $10 million (USD)",
    "$10 to $25 million (USD)", "$25 to $50 million (USD)", "$50 to $100 million (USD)",
    "$100 to $500 million (USD)", "$500 million to $1 billion (USD)", "$1 to $2 billion (USD)",
    "$2 to $5 billion (USD)", "$5 to $10 billion (USD)", "$10+ billion (USD)", "Unknown / Non-Applicable"
]

employment_types = ["Full-time", "Full-time", "Full-time", "Contract", "Part-time", "Internship"]

# Generate dictionary of skills and corresponding template texts to inject
skill_keywords = {
    "Python": ["Python programming", "advanced Python scripts", "Python (Pandas, NumPy, Scikit-learn)"],
    "SQL": ["SQL queries", "relational databases (SQL)", "SQL server and schema design"],
    "R": ["R programming", "R-statistical packages", "statistical computing in R"],
    "Excel": ["Excel spreadsheets", "advanced Excel formulas", "VBA or Excel analysis"],
    "Tableau": ["Tableau dashboards", "visualizations in Tableau", "interactive Tableau reports"],
    "Power BI": ["Power BI reporting", "DAX in Power BI", "Power BI datasets"],
    "Machine Learning": ["Machine Learning models", "supervised and unsupervised machine learning", "Scikit-Learn ML pipelines"],
    "Deep Learning": ["Deep Learning neural networks", "deep learning algorithms", "TensorFlow/PyTorch deep learning"],
    "NLP": ["Natural Language Processing (NLP)", "NLP models", "text processing and NLP frameworks"],
    "TensorFlow": ["TensorFlow framework", "TensorFlow models", "deep learning in TensorFlow"],
    "PyTorch": ["PyTorch modeling", "deep learning using PyTorch", "PyTorch frameworks"],
    "AWS": ["Amazon Web Services (AWS)", "AWS cloud deployment", "AWS services (S3, EC2, SageMaker)"],
    "Azure": ["Microsoft Azure", "Azure cloud", "Azure ML Studio"],
    "GCP": ["Google Cloud Platform (GCP)", "GCP cloud resources", "BigQuery on GCP"],
    "Spark": ["Apache Spark", "PySpark big data pipelines", "Spark clustering"],
    "Hadoop": ["Hadoop ecosystem", "Hadoop and MapReduce", "Hadoop cluster storage"],
    "Git": ["Git version control", "GitHub repositories", "Git workflow"],
    "Docker": ["Docker containers", "Docker orchestration", "Dockerizing ML models"],
    "Kubernetes": ["Kubernetes clusters", "K8s container orchestration", "Kubernetes deployment"],
    "Statistics": ["statistical analysis", "hypothesis testing and statistics", "probability and statistics"],
    "Communication": ["strong communication skills", "written and verbal communication", "communicate insights to stakeholders"]
}

# Generate raw descriptions based on job title and injecting skills
def generate_description(title, selected_skills):
    paragraphs = [
        f"We are seeking a highly motivated {title} to join our growing analytics team. In this role, you will work closely with cross-functional partners to identify opportunities and build solutions that drive business outcomes.",
        "Responsibilities include:",
        f"- Analyze complex datasets to draw actionable insights.",
        f"- Collaborate with engineering and product teams to integrate models and data products.",
        f"- Develop reports and dashboards to convey performance trends.",
        "Qualifications and Skills Required:"
    ]
    
    requirements = []
    for skill in selected_skills:
        requirements.append(f"- Proficiency in {random.choice(skill_keywords[skill])}")
    
    # Add random extra requirements
    requirements.append("- Bachelor's or Master's degree in a quantitative field (Computer Science, Statistics, Mathematics, Economics, etc.).")
    
    desc = "\n".join(paragraphs) + "\n" + "\n".join(requirements)
    
    # Randomly inject experience text
    exp_year = random.choice([1, 2, 3, 4, 5, 6, 7, 8, 10])
    exp_phrase = random.choice([
        f"Requires {exp_year}+ years of experience in data science or analytics.",
        f"Minimum of {exp_year} years of professional experience required.",
        f"At least {exp_year} years working as a data professional.",
        f"Candidate should have {exp_year} to {exp_year + 3} years of hands-on experience."
    ])
    desc += f"\n\nExperience: {exp_phrase}"
    
    return desc

def generate_salary_estimate():
    est_type = random.choice(["est1", "est2", "est3", "est4", "hourly"])
    min_sal = random.randint(60, 200) # In thousands
    max_sal = min_sal + random.randint(20, 70)
    
    if est_type == "est1":
        return f"${min_sal}k-${max_sal}k"
    elif est_type == "est2":
        return f"${min_sal},000 - ${max_sal},000 (Glassdoor est.)"
    elif est_type == "est3":
        return f"Employer Est. ${min_sal}k - ${max_sal}k"
    elif est_type == "est4":
        return f"${min_sal}k - ${max_sal}k /yr"
    else:
        h_min = random.randint(30, 95)
        h_max = h_min + random.randint(10, 30)
        return f"${h_min} - ${h_max} Per Hour"

def generate_data(n_records=1100):
    headers = [
        "Job Title", "Salary Estimate", "Job Description", "Company Name", "Location", 
        "Industry", "Rating", "Size", "Revenue", "Type of ownership", 
        "Seniority Level", "Employment Type"
    ]
    
    rows = []
    for i in range(n_records):
        title = random.choice(roles)
        company = random.choice(companies)
        location = random.choice(locations)
        industry = random.choice(industries)
        ownership = random.choice(ownership_types)
        size = random.choice(sizes)
        revenue = random.choice(revenues)
        emp_type = random.choice(employment_types)
        
        # Decide seniority
        seniority = "N/A"
        if "Senior" in title or "Lead" in title or "Principal" in title or "Director" in title:
            seniority = "Senior"
        elif "Junior" in title or "Intern" in title:
            seniority = "Junior"
        elif random.random() < 0.3:
            seniority = "Mid-level"
            
        # Select random skills to inject (between 3 and 10 skills per description)
        num_skills = random.randint(3, 10)
        weight_skills = list(skill_keywords.keys())
        if "Analyst" in title:
            weight_skills += ["SQL", "Excel", "Tableau", "Power BI", "Communication"] * 3
        elif "Engineer" in title:
            weight_skills += ["Python", "Docker", "Kubernetes", "AWS", "Spark", "Git"] * 3
        else:
            weight_skills += ["Python", "Machine Learning", "Statistics", "PyTorch", "TensorFlow", "SQL"] * 3
            
        selected_skills = random.sample(list(set(weight_skills)), min(num_skills, len(set(weight_skills))))
        
        description = generate_description(title, selected_skills)
        salary = generate_salary_estimate()
        
        # Rating 1.0 to 5.0, or -1 (representing missing/null)
        if random.random() < 0.15:
            rating = ""
        else:
            rating = str(round(random.uniform(3.0, 4.9), 1))
            
        # Introduce occasional null values to make cleaning robust
        if random.random() < 0.05:
            industry = ""
        if random.random() < 0.05:
            size = ""
        if random.random() < 0.05:
            revenue = ""
        if random.random() < 0.05:
            ownership = ""
            
        company_name_final = company
        if rating != "":
            company_name_final = f"{company}\n{rating}"
            
        rows.append([
            title, salary, description, company_name_final, location,
            industry, rating, size, revenue, ownership,
            seniority, emp_type
        ])
        
    return headers, rows

if __name__ == "__main__":
    os.makedirs("C:/Users/ASUS/.gemini/antigravity/scratch/data_science_job_market_eda/data", exist_ok=True)
    headers, rows = generate_data()
    output_path = "C:/Users/ASUS/.gemini/antigravity/scratch/data_science_job_market_eda/data/sample_jobs.csv"
    
    with open(output_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
        
    print(f"Generated mock dataset with {len(rows)} rows at: {output_path}")
