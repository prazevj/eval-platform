import streamlit as st
from sqlmodel import Session, select, func
from core.database import create_db_and_tables, engine, Prompt, PromptVersion, Evaluation

st.set_page_config(
    page_title="LLMOps-PromptOps",
    page_icon="🚀",
    layout="wide"
)

# Don't render nav bar on home page - feature cards provide navigation

import pandas as pd
import plotly.express as px
from core.database import Application

# Initialize DB on first run
if "db_initialized" not in st.session_state:
    create_db_and_tables()
    # Run seed data if DB is empty or just always run check
    from scripts.seed_data import seed_data
    seed_data()
    st.session_state["db_initialized"] = True

st.title("🚀 Prompt Ops Platform")
st.markdown("### The complete lifecycle management for your LLM Prompts.")
st.divider()

# --- Feature Cards ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    with st.container(border=True):
        st.subheader("📝 Manager")
        st.caption("Create, version, and organize prompts by application.")
        st.page_link("pages/1_Prompt_Manager.py", label="Go to Manager", icon="📝")

with col2:
    with st.container(border=True):
        st.subheader("⚖️ Compare")
        st.caption("Test prompts against multiple models side-by-side.")
        st.page_link("pages/2_Model_Comparison.py", label="Go to Comparison", icon="⚖️")

with col3:
    with st.container(border=True):
        st.subheader("🧩 Persona")
        st.caption("Evaluate if prompts fit specific agent personas.")
        st.page_link("pages/3_Persona_Fit.py", label="Go to Persona Fit", icon="🧩")

with col4:
    with st.container(border=True):
        st.subheader("✨ Optimize")
        st.caption("Refine and improve your prompts using AI.")
        st.page_link("pages/5_Prompt_Optimizer.py", label="Go to Optimizer", icon="✨")

st.divider()

with Session(engine) as session:
    # --- Stats Row ---
    total_apps = session.exec(select(func.count(Application.id))).one()
    total_prompts = session.exec(select(func.count(Prompt.id))).one()
    total_versions = session.exec(select(func.count(PromptVersion.id))).one()
    total_evals = session.exec(select(func.count(Evaluation.id))).one()
    
    st.subheader("📊 Platform Statistics")
    s_col1, s_col2, s_col3, s_col4 = st.columns(4)
    s_col1.metric("Applications", total_apps)
    s_col2.metric("Total Prompts", total_prompts)
    s_col3.metric("Total Versions", total_versions)
    s_col4.metric("Evaluations Run", total_evals)
    
    st.divider()
    
    # --- Visualizations ---
    v_col1, v_col2 = st.columns(2)
    
    with v_col1:
        st.subheader("Prompts by Application")
        # Get prompt counts per app
        query = select(Application.name, func.count(Prompt.id)).join(Prompt).group_by(Application.name)
        results = session.exec(query).all()
        
        if results:
            df_apps = pd.DataFrame(results, columns=["Application", "Count"])
            fig_apps = px.pie(df_apps, values='Count', names='Application', hole=0.4)
            st.plotly_chart(fig_apps, use_container_width=True)
        else:
            st.info("No data available.")

    with v_col2:
        st.subheader("Top Active Prompts (Versions)")
        # Get version counts per prompt (Top 5)
        query = select(Prompt.name, func.count(PromptVersion.id)).join(PromptVersion).group_by(Prompt.name).order_by(func.count(PromptVersion.id).desc()).limit(5)
        results = session.exec(query).all()
        
        if results:
            df_prompts = pd.DataFrame(results, columns=["Prompt", "Versions"])
            fig_prompts = px.bar(df_prompts, x='Versions', y='Prompt', orientation='h', text='Versions')
            st.plotly_chart(fig_prompts, use_container_width=True)
        else:
            st.info("No data available.")

    # --- Recent Activity ---
    st.divider()
    st.subheader("🕒 Recent Evaluations")
    recent_evals = session.exec(select(Evaluation).order_by(Evaluation.created_at.desc()).limit(5)).all()
    
    if recent_evals:
        # Create a clean table for recent activity
        eval_data = []
        for e in recent_evals:
            # Get prompt name for context if possible (requires join, but let's keep it simple or do a quick lookup)
            # For speed, just showing model and score
            eval_data.append({
                "Model": e.model_name,
                "Score": e.score,
                "Time": e.created_at.strftime('%Y-%m-%d %H:%M'),
                "Feedback": e.feedback[:50] + "..." if e.feedback else ""
            })
        st.dataframe(pd.DataFrame(eval_data), use_container_width=True, hide_index=True)
    else:
        st.info("No evaluations yet.")
