import streamlit as st
import os
import pandas as pd
from utils.regex_skills import get_skill_frequencies
from utils.filters import render_sidebar_filters
from utils.insights import generate_market_insights

# Set page config
st.set_page_config(page_title="Export Reports & Data", page_icon="📋", layout="wide")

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
        <h1 class="header-title">Report & Data Export Center</h1>
        <p class="header-subtitle">Download filtered datasets, export market summaries in Markdown format, or generate printable HTML reports</p>
    </div>
    """,
    unsafe_allow_html=True
)

if filtered_df.empty:
    st.warning("⚠️ No records match the current filter selection. Adjust the filters in the sidebar.")
    st.stop()

# Helper to generate Markdown Report
def generate_markdown_report(f_df):
    total = len(f_df)
    avg_sal = f_df["Avg_Salary"].mean()
    min_sal = f_df["Min_Salary"].min()
    max_sal = f_df["Max_Salary"].max()
    
    # Skills
    f_skills = get_skill_frequencies(f_df).head(10)
    skills_str = "\n".join([f"- **{index}**: {row['Count']} listings ({row['Percentage']}%)" for index, row in f_skills.iterrows()])
    
    # Top companies
    comps = f_df["Clean_Company"].value_counts().head(5)
    comps_str = "\n".join([f"- **{index}**: {count} listings" for index, count in comps.items()])
    
    # Top locations
    locs = f_df["State"].value_counts().head(5)
    locs_str = "\n".join([f"- **{index}**: {count} listings" for index, count in locs.items()])
    
    report = f"""# Data Science Job Market Summary Report

Generated on: 2026-05-27 (Dashboard Export)

## 📊 High-Level Metrics
- **Total Listings Evaluated**: {total}
- **Average Market Salary**: ${avg_sal:,.2f}
- **Salary Bounds**: ${min_sal:,.2f} to ${max_sal:,.2f}

## 🧠 Top 10 Most Demanded Skills
{skills_str}

## 🏢 Top 5 Hiring Companies
{comps_str}

## 📍 Top 5 Locations (States)
{locs_str}

---
*Report generated via Data Science Job Market EDA Web App.*
"""
    return report

# Helper to generate HTML Printable Report
def generate_html_report(f_df):
    total = len(f_df)
    avg_sal = f_df["Avg_Salary"].mean()
    min_sal = f_df["Min_Salary"].min()
    max_sal = f_df["Max_Salary"].max()
    
    # Skills
    f_skills = get_skill_frequencies(f_df).head(10)
    skills_rows = "".join([
        f"<tr style='border-bottom:1px solid #ddd;'><td style='padding:8px;'><b>{index}</b></td><td style='padding:8px; text-align:right;'>{row['Count']}</td><td style='padding:8px; text-align:right;'>{row['Percentage']}%</td></tr>" 
        for index, row in f_skills.iterrows()
    ])
    
    # Companies
    comps = f_df["Clean_Company"].value_counts().head(5)
    comps_rows = "".join([
        f"<tr style='border-bottom:1px solid #ddd;'><td style='padding:8px;'><b>{index}</b></td><td style='padding:8px; text-align:right;'>{count}</td></tr>" 
        for index, count in comps.items()
    ])
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Data Science Job Market Report</title>
        <style>
            body {{
                font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
                color: #333;
                line-height: 1.6;
                padding: 40px;
                max-width: 800px;
                margin: 0 auto;
            }}
            .header {{
                background: linear-gradient(135deg, #4F46E5 0%, #EC4899 100%);
                color: white;
                padding: 30px;
                border-radius: 8px;
                margin-bottom: 30px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            .header h1 {{ margin: 0; font-size: 28px; }}
            .header p {{ margin: 5px 0 0 0; opacity: 0.9; }}
            .section {{
                background: #f9f9f9;
                border: 1px solid #e1e1e1;
                border-radius: 8px;
                padding: 20px;
                margin-bottom: 20px;
            }}
            .section h3 {{ margin-top: 0; color: #4F46E5; border-bottom: 2px solid #4F46E5; padding-bottom: 5px; }}
            .metric-box {{
                display: flex;
                justify-content: space-between;
                margin-bottom: 20px;
            }}
            .metric-card {{
                background: white;
                border: 1px solid #e1e1e1;
                border-radius: 6px;
                padding: 15px;
                flex: 1;
                text-align: center;
                margin: 0 10px;
            }}
            .metric-value {{ font-size: 24px; font-weight: bold; color: #4F46E5; }}
            .metric-label {{ font-size: 12px; color: #777; text-transform: uppercase; }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 10px;
            }}
            th {{ background-color: #f1f1f1; text-align: left; padding: 8px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Data Science Job Market Summary Report</h1>
            <p>Generated dynamically via EDA Dashboard</p>
        </div>
        
        <div class="section">
            <h3>📊 High-Level Metrics</h3>
            <div class="metric-box">
                <div class="metric-card" style="margin-left:0;">
                    <div class="metric-value">{total}</div>
                    <div class="metric-label">Jobs Evaluated</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">${avg_sal:,.0f}</div>
                    <div class="metric-label">Average Salary</div>
                </div>
                <div class="metric-card" style="margin-right:0;">
                    <div class="metric-value">${min_sal:,.0f}-${max_sal:,.0f}</div>
                    <div class="metric-label">Salary Range</div>
                </div>
            </div>
        </div>
        
        <div style="display:flex; justify-content:space-between;">
            <div class="section" style="flex:1; margin-right:10px;">
                <h3>🧠 Skill Demand (Top 10)</h3>
                <table>
                    <thead>
                        <tr><th>Skill</th><th style='text-align:right;'>Count</th><th style='text-align:right;'>Demand</th></tr>
                    </thead>
                    <tbody>
                        {skills_rows}
                    </tbody>
                </table>
            </div>
            
            <div class="section" style="flex:1; margin-left:10px;">
                <h3>🏢 Top Hiring Companies</h3>
                <table>
                    <thead>
                        <tr><th>Company</th><th style='text-align:right;'>Jobs Count</th></tr>
                    </thead>
                    <tbody>
                        {comps_rows}
                    </tbody>
                </table>
            </div>
        </div>
        
        <div style="text-align:center; margin-top:40px; font-size:12px; color:#999; border-top:1px solid #eee; padding-top:20px;">
            Report compiled by Data Science Job Market EDA Web App. Open in browser and select "Print -> Save as PDF" to export.
        </div>
    </body>
    </html>
    """
    return html

# Page Layout
col_csv, col_md, col_html = st.columns(3)

with col_csv:
    st.markdown(
        """
        <div class="glass-card animated-item" style="text-align: center; height: 350px;">
            <div style="font-size:3.5rem; margin-bottom: 10px;">📊</div>
            <h4>Clean Dataset (CSV)</h4>
            <p style="font-size:0.9rem; color:#9CA3AF; min-height: 100px;">
                Download the fully structured, cleaned, and skill-extracted dataset. Perfect for running offline custom notebooks or training ML models in Jupyter.
            </p>
        """,
        unsafe_allow_html=True
    )
    # Convert cleaned filtered df to csv
    csv_bytes = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Clean CSV Data",
        data=csv_bytes,
        file_name="cleaned_job_market_data.csv",
        mime="text/csv",
        use_container_width=True
    )
    st.markdown("</div>", unsafe_allow_html=True)

with col_md:
    st.markdown(
        """
        <div class="glass-card animated-item" style="text-align: center; height: 350px;">
            <div style="font-size:3.5rem; margin-bottom: 10px;">📝</div>
            <h4>Markdown Summary Report</h4>
            <p style="font-size:0.9rem; color:#9CA3AF; min-height: 100px;">
                Download a clean Markdown-formatted file containing aggregate metrics, skill demand frequencies, and top hiring firms. Perfect for GitHub portfolios or README logs.
            </p>
        """,
        unsafe_allow_html=True
    )
    md_content = generate_markdown_report(filtered_df)
    st.download_button(
        label="📥 Download Markdown Summary",
        data=md_content,
        file_name="job_market_report.md",
        mime="text/markdown",
        use_container_width=True
    )
    st.markdown("</div>", unsafe_allow_html=True)

with col_html:
    st.markdown(
        """
        <div class="glass-card animated-item" style="text-align: center; height: 350px;">
            <div style="font-size:3.5rem; margin-bottom: 10px;">📄</div>
            <h4>Printable HTML Report</h4>
            <p style="font-size:0.9rem; color:#9CA3AF; min-height: 100px;">
                Download a professionally styled, responsive HTML report containing charts, summaries, and key figures. Double click to open in browser and use print to save as PDF.
            </p>
        """,
        unsafe_allow_html=True
    )
    html_content = generate_html_report(filtered_df)
    st.download_button(
        label="📥 Download HTML Report",
        data=html_content,
        file_name="job_market_report.html",
        mime="text/html",
        use_container_width=True
    )
    st.markdown("</div>", unsafe_allow_html=True)

# Preview panel
st.markdown("<h3 class='section-heading'>📄 Previewing Report Markdown</h3>", unsafe_allow_html=True)
st.markdown(
    f"""
    <div class="glass-card animated-item" style="max-height: 400px; overflow-y: scroll;">
        <pre style="color: #FAFAFA; font-family: Courier, monospace; font-size: 0.85rem; white-space: pre-wrap;">{generate_markdown_report(filtered_df)}</pre>
    </div>
    """,
    unsafe_allow_html=True
)
