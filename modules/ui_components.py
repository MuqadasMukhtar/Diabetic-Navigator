"""
UI Styling, Custom Layout Components, and Plotly Visualization Charts.
"""

import streamlit as st
import plotly.graph_objects as go

def inject_custom_css():
    """Inject custom modern CSS styles into Streamlit app."""
    css = """
    <style>
    /* Main container styling */
    .stApp {
        background-color: #F8FAFC;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    /* Header & Title styling */
    .main-header {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #2563EB 100%);
        padding: 1.8rem 2rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(37, 99, 235, 0.25);
    }
    
    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin: 0;
        color: #FFFFFF;
    }
    
    .main-subtitle {
        font-size: 1.05rem;
        color: #93C5FD;
        margin-top: 0.4rem;
        margin-bottom: 0;
    }
    
    /* Card Containers */
    .nav-card {
        background-color: #FFFFFF;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        margin-bottom: 1.2rem;
    }
    
    /* Step Indicator Bar */
    .step-bar {
        display: flex;
        justify-content: space-between;
        background: #FFFFFF;
        padding: 1rem;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        margin-bottom: 1.5rem;
    }
    
    .step-item {
        flex: 1;
        text-align: center;
        padding: 0.5rem;
        font-size: 0.9rem;
        font-weight: 600;
        color: #64748B;
        border-bottom: 3px solid #CBD5E1;
    }
    
    .step-item.active {
        color: #2563EB;
        border-bottom: 3px solid #2563EB;
    }
    
    .step-item.completed {
        color: #10B981;
        border-bottom: 3px solid #10B981;
    }

    /* Risk Badges */
    .badge-high {
        background-color: #FEE2E2;
        color: #991B1B;
        padding: 0.4rem 0.8rem;
        border-radius: 8px;
        font-weight: 700;
        border: 1px solid #FCA5A5;
    }
    
    .badge-moderate {
        background-color: #FEF3C7;
        color: #92400E;
        padding: 0.4rem 0.8rem;
        border-radius: 8px;
        font-weight: 700;
        border: 1px solid #FCD34D;
    }
    
    .badge-low {
        background-color: #D1FAE5;
        color: #065F46;
        padding: 0.4rem 0.8rem;
        border-radius: 8px;
        font-weight: 700;
        border: 1px solid #6EE7B7;
    }
    
    /* Button Styling */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_header():
    """Render application header banner."""
    st.markdown("""
        <div class="main-header">
            <div style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 2.5rem;">🩺</span>
                <div>
                    <h1 class="main-title">Diabetic Navigator Platform</h1>
                    <p class="main-subtitle">AI-Powered Diabetes Screening, Risk Prediction & Personalized Nutrition Care</p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_step_progress(current_step: int):
    """Render interactive step indicator bar."""
    steps = [
        "1. Personal Details",
        "2. Symptoms Check",
        "3. Glucose Levels",
        "4. Risk Prediction",
        "5. AI Diet Plan",
        "6. Summary & PDF"
    ]
    
    cols = st.columns(len(steps))
    for i, name in enumerate(steps, 1):
        with cols[i-1]:
            if i < current_step:
                st.markdown(f"<div class='step-item completed'>✓ {name}</div>", unsafe_allow_html=True)
            elif i == current_step:
                st.markdown(f"<div class='step-item active'>▶ {name}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='step-item'>{name}</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)


def create_risk_gauge_chart(score: float, risk_level: str):
    """Create a Plotly gauge chart for visual risk display."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"Diabetic Risk Score ({risk_level})", 'font': {'size': 18, 'color': '#0F172A', 'family': 'Inter'}},
        number={'suffix': "/100", 'font': {'size': 28, 'color': '#1E293B'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#475569"},
            'bar': {'color': "#0F172A", 'thickness': 0.25},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "#E2E8F0",
            'steps': [
                {'range': [0, 30], 'color': '#86EFAC'},     # Green - Low
                {'range': [30, 55], 'color': '#FDE047'},    # Yellow - Moderate
                {'range': [55, 100], 'color': '#FCA5A5'}    # Red - High
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': score
            }
        }
    ))
    
    fig.update_layout(
        height=260,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        font={'color': "#0F172A", 'family': "Inter"}
    )
    return fig
