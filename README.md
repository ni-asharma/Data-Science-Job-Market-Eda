# Data Science Job Market EDA Dashboard

🚀 **Analyze 7000+ Data Science Job Listings to Discover Industry Trends, Skills, Salaries, and Hiring Insights.**

A professional, portfolio-ready Streamlit web application designed to help job seekers, recruiters, and data enthusiasts analyze the data science job market. It parses messy salaries (hourly to annual equivalents), normalizes locations/job titles, extracts 20+ skills using regular expressions, performs exploratory data analysis using interactive Plotly charts, and features advanced tools like an ML-based Salary Predictor and complementary Skill Advisor.

---

## 🌟 Key Features

1. **Vibrant Landing Page**: Gradient headers, KPI metrics cards, and a side-by-side data cleaning diagnostics panel.
2. **Robust Data Cleaning Pipeline**: Fills null values, drops duplicate entries, parses salary ranges, extracts experience requirements, and normalizes messy locations and roles.
3. **Regex Skill Extractor**: Scans descriptions for 20+ tech stack terms to produce skill counts, market demand frequencies, co-occurrences, and heatmaps.
4. **Interactive Exploratory Analysis (EDA)**: Fully custom Plotly figures including salary violin/box plots, distributions, geographical heatmaps, and experience scatter plots.
5. **Interactive WordClouds**: Customizable word densities from job descriptions, job titles, or skills, supporting a dark/light theme toggle.
6. **ML Salary Estimator**: Trains a Scikit-Learn `RandomForestRegressor` on the full cleaned dataset to predict market rates based on customized user profiles.
7. **Skill Advisor**: A recommendation system suggesting complementary skills based on job market co-occurrences.
8. **Description Sentiment Analysis**: Dictionary-based NLP to classify descriptions into positive/inspiring, demanding/structured, or balanced tones.
9. **Export Center**: Export and download filtered data as CSV, text-based Markdown logs, or printable HTML reports.

---

## 🛠️ Tech Stack

- **Framework**: Streamlit (v1.30.0+)
- **Data Manipulation**: Pandas, NumPy
- **Visualizations**: Plotly Express, WordCloud, Matplotlib, Seaborn
- **Machine Learning**: Scikit-Learn
- **Text Processing**: Regex (re)
- **UI Design**: Vanilla CSS (glassmorphism cards, linear-gradient backgrounds, animations)
- **Assets**: Pillow

---

## 📁 Project Structure

```text
data_science_job_market_eda/
├── .streamlit/
│   └── config.toml          # Custom theme configuration
├── app.py                   # Main Landing & Upload page
├── requirements.txt         # Package dependencies
├── README.md                # Documentation
├── data/
│   ├── generate_mock_data.py # Mock dataset script
│   └── sample_jobs.csv      # Pre-generated job listings CSV
├── styles/
│   └── custom.css           # Styling rules (glassmorphism, banners)
├── utils/
│   ├── cleaning.py          # Data cleaning and field normalization
│   ├── regex_skills.py      # Regex skill extraction patterns
│   ├── visualizations.py    # Common Plotly chart parameters
│   ├── insights.py          # Insights metrics, ML regressor, and NLP sentiment
│   └── filters.py           # Reactive sidebar controller
└── pages/
    ├── 1_📊_Dashboard.py     # Role counts, work structures, top companies
    ├── 2_📈_EDA.py           # Salary violin plots and experience scatters
    ├── 3_🧠_Skill_Analysis.py# Heatmaps, frequencies, and customizable WordClouds
    ├── 4_🤖_Advanced_ML.py    # Salary Predictor form, Skill Advisor, and Tone analysis
    └── 5_📋_Reports.py       # Data CSV, Markdown summary, and HTML-to-PDF printable reports
```

---

## 🚀 Installation & Setup

1. **Clone this repository** to your local machine:
   ```bash
   git clone <your-repository-url>
   cd data_science_job_market_eda
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Generate Sample Data (Optional)**:
   The mock dataset is already pre-generated in `data/sample_jobs.csv`. If you wish to re-generate it:
   ```bash
   python data/generate_mock_data.py
   ```

4. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```
   *The app should automatically load in your default browser at `http://localhost:8501`.*

---

## ☁️ Deployment (Streamlit Community Cloud)

Deploying this app is completely free and takes less than 2 minutes:

1. **Upload your code** to a public GitHub repository. Ensure `requirements.txt` and `.streamlit/config.toml` are in the repository.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
3. Click **New App**, select your repository, branch (`main`/`master`), and main file path (`app.py`).
4. Click **Deploy!** Your app will be live and shareable.
