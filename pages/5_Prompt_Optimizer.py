import streamlit as st
from core.logic import optimize_prompt

st.set_page_config(page_title="Prompt Optimizer", page_icon="✨", layout="wide")

from ui.ui import render_top_nav
render_top_nav()

st.title("✨ Prompt Optimizer")

st.markdown("Refine your prompts using AI. Provide your current draft and instructions on how to improve it.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Input")
    current_prompt = st.text_area("Current Prompt / Draft", height=300, placeholder="e.g. Write a blog post about AI.")
    instructions = st.text_area("Instructions for Improvement", height=150, placeholder="e.g. Make it more engaging, use a professional tone, and add sections.")
    
    if st.button("Optimize Prompt", type="primary"):
        if not current_prompt:
            st.error("Please enter a prompt to optimize.")
        else:
            with st.spinner("Optimizing..."):
                result = optimize_prompt(current_prompt, instructions if instructions else "Improve clarity and effectiveness.")
                
                if "error" in result:
                    st.error(result["error"])
                else:
                    st.session_state["optimization_result"] = result
                    st.success("Optimization complete!")

with col2:
    st.subheader("Optimized Result")
    if "optimization_result" in st.session_state:
        res = st.session_state["optimization_result"]
        
        # Display Metrics
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Original Tokens", res["original_tokens"])
        m2.metric("Optimized Tokens", res["optimized_tokens"], delta=f"{res['reduction_pct']}%", delta_color="inverse")
        m3.metric("Reduction", f"{res['reduction_pct']}%")
        m4.metric("Quality Score", f"{res['quality_score']}/100")
        
        st.text_area("Optimized Prompt", value=res["optimized_text"], height=400)
    else:
        st.info("The optimized prompt will appear here.")
