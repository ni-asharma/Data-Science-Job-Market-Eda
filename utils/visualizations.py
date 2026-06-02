import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from io import BytesIO
from PIL import Image

# Global color theme config matching custom.css
THEME_COLORS = {
    'primary': '#4F46E5',  # Indigo
    'secondary': '#818CF8', # Light Indigo
    'accent': '#EC4899',    # Pink
    'dark_bg': '#0E1117',
    'card_bg': '#1E1E1E',
    'text': '#FAFAFA',
    'muted': '#9CA3AF',
    'grid': '#374151',
    'gradient_seq': ['#4F46E5', '#6366F1', '#818CF8', '#A5B4FC', '#C7D2FE', '#E0E7FF']
}

def apply_chart_layout(fig):
    """
    Applies unified premium dark theme styling to Plotly figures.
    """
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=THEME_COLORS['text'], family="Outfit, Inter, sans-serif"),
        title_font=dict(size=18, color=THEME_COLORS['text'], weight='bold'),
        legend=dict(
            bgcolor='rgba(30, 30, 30, 0.6)',
            bordercolor=THEME_COLORS['grid'],
            borderwidth=1,
            font=dict(color=THEME_COLORS['text'])
        ),
        margin=dict(l=40, r=40, t=50, b=40)
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=THEME_COLORS['grid'],
        zeroline=False,
        linecolor=THEME_COLORS['grid'],
        tickfont=dict(color=THEME_COLORS['muted'])
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=THEME_COLORS['grid'],
        zeroline=False,
        linecolor=THEME_COLORS['grid'],
        tickfont=dict(color=THEME_COLORS['muted'])
    )
    return fig

def plot_salary_distribution(df):
    """
    Plots an interactive histogram of average salary with a boxplot on top.
    """
    fig = px.histogram(
        df, 
        x="Avg_Salary", 
        nbins=30,
        title="Salary Distribution (Annual USD)",
        labels={"Avg_Salary": "Average Salary ($)"},
        color_discrete_sequence=[THEME_COLORS['primary']],
        marginal="box" # Adds a box plot on top
    )
    fig.update_traces(marker_line_color='rgba(255,255,255,0.2)', marker_line_width=1)
    return apply_chart_layout(fig)

def plot_salary_by_role(df):
    """
    Plots a box/violin plot comparing salaries across roles.
    """
    fig = px.box(
        df,
        x="Normalized_Role",
        y="Avg_Salary",
        color="Normalized_Role",
        title="Salary Ranges by Job Role",
        labels={"Normalized_Role": "Role", "Avg_Salary": "Average Salary ($)"},
        color_discrete_sequence=THEME_COLORS['gradient_seq']
    )
    fig.update_layout(showlegend=False)
    return apply_chart_layout(fig)

def plot_salary_by_location(df):
    """
    Plots top states by salary.
    """
    # Group by state, get average salary and count
    state_stats = df.groupby('State').agg(
        Avg_Sal=('Avg_Salary', 'mean'),
        Count=('Avg_Salary', 'count')
    ).reset_index()
    # Filter states with at least 5 jobs for statistical relevance
    state_stats = state_stats[state_stats['Count'] >= 3].sort_values(by='Avg_Sal', ascending=False).head(10)
    
    fig = px.bar(
        state_stats,
        x="Avg_Sal",
        y="State",
        orientation="h",
        title="Top 10 Highest Paying States (Min. 3 listings)",
        labels={"Avg_Sal": "Average Salary ($)", "State": "State"},
        color="Avg_Sal",
        color_continuous_scale=px.colors.sequential.Indigo
    )
    fig.update_layout(coloraxis_showscale=False)
    return apply_chart_layout(fig)

def plot_salary_by_experience(df):
    """
    Plots salary vs experience required.
    """
    # Group by experience to get means and ranges
    exp_stats = df.groupby('Exp_Required')['Avg_Salary'].agg(['mean', 'count']).reset_index()
    
    fig = px.scatter(
        df,
        x="Exp_Required",
        y="Avg_Salary",
        color="Normalized_Role",
        opacity=0.6,
        title="Experience Required vs Salary",
        labels={"Exp_Required": "Required Experience (Years)", "Avg_Salary": "Average Salary ($)", "Normalized_Role": "Role"},
        color_discrete_sequence=THEME_COLORS['gradient_seq'],
        trendline="ols", # Add trend line
        trendline_scope="overall"
    )
    return apply_chart_layout(fig)

def plot_top_roles(df):
    """
    Plots horizontal bar of top job roles.
    """
    role_counts = df['Normalized_Role'].value_counts().reset_index()
    role_counts.columns = ['Role', 'Count']
    
    fig = px.bar(
        role_counts,
        x="Count",
        y="Role",
        orientation="h",
        title="Job Count by Normalized Role",
        color="Count",
        color_continuous_scale=px.colors.sequential.Plasma
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.gca().invert_yaxis() if hasattr(fig, 'gca') else None # Sort descending
    return apply_chart_layout(fig)

def plot_remote_onsite(df):
    """
    Plots donut chart of remote vs hybrid vs onsite.
    """
    type_counts = df['Work_Type'].value_counts().reset_index()
    type_counts.columns = ['Work Type', 'Count']
    
    fig = px.pie(
        type_counts,
        values="Count",
        names="Work Type",
        hole=0.5,
        title="Job Structure (Remote vs Onsite vs Hybrid)",
        color_discrete_sequence=[THEME_COLORS['primary'], THEME_COLORS['secondary'], THEME_COLORS['accent']]
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return apply_chart_layout(fig)

def plot_top_companies(df):
    """
    Plots top hiring companies.
    """
    comp_counts = df['Clean_Company'].value_counts().head(10).reset_index()
    comp_counts.columns = ['Company', 'Count']
    
    fig = px.bar(
        comp_counts,
        x="Count",
        y="Company",
        orientation="h",
        title="Top 10 Hiring Companies",
        color="Count",
        color_continuous_scale=px.colors.sequential.Viridis
    )
    fig.update_layout(coloraxis_showscale=False)
    return apply_chart_layout(fig)

def plot_skill_demand(freq_df):
    """
    Plots a gradient horizontal bar chart of skill demand frequency.
    """
    top_skills = freq_df.head(15).reset_index()
    top_skills.columns = ['Skill', 'Count', 'Percentage']
    
    fig = px.bar(
        top_skills,
        x="Percentage",
        y="Skill",
        orientation="h",
        title="Top 15 Most Demanded Skills (%)",
        labels={"Percentage": "% of Jobs Requiring Skill", "Skill": "Skill"},
        color="Percentage",
        color_continuous_scale=px.colors.sequential.Plotly3
    )
    fig.update_layout(coloraxis_showscale=False)
    return apply_chart_layout(fig)

def plot_skill_heatmap(co_df):
    """
    Plots a heatmap showing skill co-occurrence.
    """
    # Select top 12 skills for cleaner visualization
    top_12_skills = co_df.sum().sort_values(ascending=False).head(12).index
    sub_co_df = co_df.loc[top_12_skills, top_12_skills]
    
    fig = px.imshow(
        sub_co_df,
        text_auto=True,
        title="Skill Co-occurrence Matrix",
        labels=dict(x="Skill A", y="Skill B", color="Co-occurrence Count"),
        color_continuous_scale="Purples"
    )
    return apply_chart_layout(fig)

def generate_wordcloud(df, text_type="description", bg_theme="dark"):
    """
    Generates wordcloud from descriptions, titles, or company requirements.
    Returns a PIL Image object.
    """
    if text_type == "description":
        text = " ".join(df["Job Description"].dropna().astype(str))
    elif text_type == "skills":
        # Extract skills for each row and join
        from utils.regex_skills import SKILL_PATTERNS
        skills_cols = [s for s in SKILL_PATTERNS if s in df.columns]
        words_list = []
        for col in skills_cols:
            count = int(df[col].sum())
            words_list.extend([col] * count)
        text = " ".join(words_list)
    else:
        text = " ".join(df["Job Title"].dropna().astype(str))
        
    bg_color = THEME_COLORS['dark_bg'] if bg_theme == "dark" else "#FFFFFF"
    text_color = THEME_COLORS['text'] if bg_theme == "dark" else "#1E1E1E"
    colormap = "cool" if bg_theme == "dark" else "plasma"
    
    # Generate wordcloud
    wc = WordCloud(
        width=800,
        height=400,
        background_color=bg_color,
        colormap=colormap,
        max_words=100,
        font_path=None, # Use default
        stopwords=None  # Default stopwords
    ).generate(text)
    
    # Convert matplotlib figure to PIL image
    fig, ax = plt.subplots(figsize=(8, 4), facecolor=bg_color)
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    plt.tight_layout(pad=0)
    
    buf = BytesIO()
    plt.savefig(buf, format="png", dpi=150, facecolor=bg_color)
    buf.seek(0)
    plt.close(fig)
    
    return Image.open(buf)
