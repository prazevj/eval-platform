import streamlit as st
from sqlmodel import Session, select
from core.database import engine, Prompt, PromptVersion, get_config
from core.logic import run_prompt, count_tokens
import pandas as pd
import json

st.set_page_config(page_title="Model Comparison", page_icon="⚖️", layout="wide")

from ui.ui import render_top_nav
render_top_nav()

st.title("⚖️ Model Comparison")

with Session(engine) as session:
    prompts = session.exec(select(Prompt)).all()
    
    if not prompts:
        st.warning("No prompts found. Go to Prompt Manager to create one.")
        st.stop()
        
    col1, col2 = st.columns([1, 2])
    
    with col1:
        mode = st.radio("Mode", ["Saved Prompts", "Draft Mode"], horizontal=True)
        
        if mode == "Saved Prompts":
            selected_prompt_name = st.selectbox("Select Prompt", [p.name for p in prompts])
            selected_prompt = next(p for p in prompts if p.name == selected_prompt_name)
            
            versions = session.exec(select(PromptVersion).where(PromptVersion.prompt_id == selected_prompt.id).order_by(PromptVersion.version_number.desc())).all()
            
            if not versions:
                st.warning("No versions found for this prompt.")
                st.stop()
            
            # Comparison Type
            comp_type = st.radio("Comparison Type", ["Single Version vs Models", "Version vs Version"], horizontal=True)
            
            if comp_type == "Single Version vs Models":
                selected_version_num = st.selectbox("Select Version", [v.version_number for v in versions])
                selected_version = next(v for v in versions if v.version_number == selected_version_num)
                template_to_run = selected_version.template
                vars_list = selected_version.variable_list
                st.info(f"Using Version {selected_version.version_number}")
                
            else: # Version vs Version
                v1_num = st.selectbox("Version A", [v.version_number for v in versions], index=0)
                v2_num = st.selectbox("Version B", [v.version_number for v in versions], index=min(1, len(versions)-1))
                
                v1 = next(v for v in versions if v.version_number == v1_num)
                v2 = next(v for v in versions if v.version_number == v2_num)
                
                # We need to handle variables. Assuming both versions have similar variables or we ask for union.
                # For simplicity, let's just use variables from Version A for now, or merge.
                vars_list = list(set(v1.variable_list + v2.variable_list))
                st.info(f"Comparing Version {v1_num} vs Version {v2_num}")

        else: # Draft Mode
            st.subheader("Draft Mode")
            app_name = st.text_input("Application Name", placeholder="e.g. My Chatbot")
            template_to_run = st.text_area("Prompt Template", height=200, placeholder="Enter your prompt here...")
            
            # Extract variables regex
            import re
            vars_list = list(set(re.findall(r'\{(\w+)\}', template_to_run)))
            if vars_list:
                st.info(f"Detected variables: {vars_list}")
        
        # Input variables (Common for all modes)
        input_vars = {}
        if vars_list:
            st.subheader("Variables")
            for var in vars_list:
                input_vars[var] = st.text_input(f"Value for {var}", key=f"var_{var}")
            
        # Get models from config
        default_models = ["gpt-3.5-turbo", "gpt-4", "claude-3-opus-20240229", "claude-3-sonnet-20240229"]
        stored_models_str = get_config(session, "available_models")
        if stored_models_str:
            try:
                available_models = json.loads(stored_models_str)
            except:
                available_models = default_models
        else:
            available_models = default_models
            
        models = st.multiselect("Select Models", available_models, default=[available_models[0]] if available_models else [])
        
        run_btn = st.button("Run Comparison", type="primary")

    with col2:
        st.markdown("### Preview")
        if mode == "Saved Prompts" and comp_type == "Version vs Version":
             col_a, col_b = st.columns(2)
             with col_a:
                 st.markdown(f"**Version {v1_num}**")
                 st.code(v1.template)
             with col_b:
                 st.markdown(f"**Version {v2_num}**")
                 st.code(v2.template)
        elif mode == "Saved Prompts":
            st.code(template_to_run)
        else:
            st.code(template_to_run if template_to_run else "Enter a template...")
        
        if run_btn:
            if not models:
                st.error("Select at least one model.")
            else:
                st.markdown("### Results")
                
                if mode == "Saved Prompts" and comp_type == "Version vs Version":
                     # Compare two versions against ONE model (or multiple, but UI gets complex. Let's restrict to 1 model for V vs V or just run both against all)
                     # User asked "select one or more models (upto 3 at a time) to compare the outputs."
                     # If comparing versions, usually you want to see V1 vs V2 for Model X.
                     
                     for model in models:
                         st.markdown(f"#### Model: {model}")
                         r_col1, r_col2 = st.columns(2)
                         
                         with r_col1:
                             with st.spinner(f"Running V{v1_num}..."):
                                 out1 = run_prompt(v1.template, input_vars, model)
                                 tokens1 = count_tokens(out1, model)
                                 st.text_area(f"V{v1_num} Output", value=out1, height=200, key=f"out_v1_{model}")
                                 st.caption(f"Tokens: {tokens1}")
                         
                         with r_col2:
                             with st.spinner(f"Running V{v2_num}..."):
                                 out2 = run_prompt(v2.template, input_vars, model)
                                 tokens2 = count_tokens(out2, model)
                                 st.text_area(f"V{v2_num} Output", value=out2, height=200, key=f"out_v2_{model}")
                                 st.caption(f"Tokens: {tokens2}")
                         st.divider()

                else: # Single template (Draft or Saved) vs Multiple Models
                    results_cols = st.columns(len(models))
                    for i, model in enumerate(models):
                        with results_cols[i]:
                            st.markdown(f"**{model}**")
                            with st.spinner(f"Running..."):
                                output = run_prompt(template_to_run, input_vars, model)
                                tokens = count_tokens(output, model)
                                st.success("Done")
                                st.text_area("Output", value=output, height=300, key=f"out_{model}")
                                st.caption(f"Tokens: {tokens}")
