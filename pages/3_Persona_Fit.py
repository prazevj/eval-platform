import streamlit as st
from sqlmodel import Session, select
from core.database import engine, Prompt, PromptVersion, Evaluation, save_evaluation
from core.logic import evaluate_agent_fit
import json

st.set_page_config(page_title="Persona Fit", page_icon="🧩", layout="wide")

from ui.ui import render_top_nav
render_top_nav()

st.title("🧩 Persona Fit")

st.markdown("""
Evaluate if a prompt template is suitable for a specific **Agent Persona**. 
This uses an LLM (Judge) to score the prompt based on the Agent's Goal and Backstory.
""")

with Session(engine) as session:
    prompts = session.exec(select(Prompt)).all()
    
    if not prompts:
        st.warning("No prompts found.")
        st.stop()
        
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("1. Select Prompt")
        selected_prompt_name = st.selectbox("Select Prompt", [p.name for p in prompts])
        selected_prompt = next(p for p in prompts if p.name == selected_prompt_name)
        
        versions = session.exec(select(PromptVersion).where(PromptVersion.prompt_id == selected_prompt.id).order_by(PromptVersion.version_number.desc())).all()
        
        if not versions:
            st.warning("No versions found.")
            st.stop()
            
        selected_version_num = st.selectbox("Select Version", [v.version_number for v in versions])
        selected_version = next(v for v in versions if v.version_number == selected_version_num)
        
        st.code(selected_version.template, language="text")

    with col2:
        st.subheader("2. Define Agent Context")
        agent_goal = st.text_area("Agent Goal", placeholder="e.g. Summarize news articles into concise bullet points.")
        agent_backstory = st.text_area("Agent Backstory", placeholder="e.g. You are a veteran journalist with 20 years of experience. You value brevity and facts.")
        
        if st.button("Evaluate Fit", type="primary"):
            if not agent_goal or not agent_backstory:
                st.error("Please provide both Goal and Backstory.")
            else:
                with st.spinner("Evaluating..."):
                    result = evaluate_agent_fit(selected_version.template, agent_goal, agent_backstory)
                    
                    score = result.get("score", 0)
                    feedback = result.get("feedback", "No feedback provided.")
                    
                    st.metric("Fit Score", f"{score}/10")
                    st.info(feedback)
                    
                    # Save evaluation
                    save_evaluation(
                        session, 
                        selected_version.id, 
                        "gpt-4-judge", 
                        {}, 
                        json.dumps(result), 
                        score, 
                        feedback,
                        agent_goal,
                        agent_backstory
                    )
                    st.success("Evaluation saved!")
