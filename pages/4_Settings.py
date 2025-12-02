import streamlit as st
from sqlmodel import Session, select
from core.database import engine, get_config, set_config
import json
from scripts.seed_data import seed_data

st.set_page_config(page_title="Settings", page_icon="⚙️")

from ui.ui import render_top_nav
render_top_nav()

st.title("⚙️ Settings")

def get_session():
    return Session(engine)

with get_session() as session:
    st.header("Model Configuration")
    
    # Default models
    default_models = [
        "demo-azure-oai",
        "demo-aws-br",
        "demo-goog-gemini",
        "gpt-3.5-turbo", 
        "gpt-4", 
        "claude-3-opus-20240229", 
        "claude-3-sonnet-20240229",
        "azure/gpt-4",
        "bedrock/anthropic.claude-3-sonnet-20240229-v1:0",
        "gemini/gemini-pro",
        "deepseek/deepseek-chat",
        "huggingface/meta-llama/Llama-2-7b-chat-hf"
    ]
    stored_models_str = get_config(session, "available_models")
    
    if stored_models_str:
        try:
            current_models = json.loads(stored_models_str)
        except:
            current_models = default_models
    else:
        current_models = default_models

    # --- Add New Model UI ---
    st.subheader("Add New Model")
    c1, c2, c3 = st.columns([2, 3, 1])
    with c1:
        provider = st.selectbox("Provider", ["OpenAI", "Azure OpenAI", "AWS Bedrock", "Google Gemini", "DeepSeek", "HuggingFace", "Other"])
    with c2:
        model_name = st.text_input("Model / Deployment Name", placeholder="e.g. gpt-4-turbo or my-deployment-name")
    with c3:
        st.write("") # Spacer
        st.write("")
        if st.button("Add"):
            if model_name:
                final_name = model_name
                if provider == "Azure OpenAI" and not model_name.startswith("azure/"):
                    final_name = f"azure/{model_name}"
                elif provider == "AWS Bedrock" and not model_name.startswith("bedrock/"):
                    final_name = f"bedrock/{model_name}"
                elif provider == "Google Gemini" and not model_name.startswith("gemini/"):
                    final_name = f"gemini/{model_name}"
                elif provider == "DeepSeek" and not model_name.startswith("deepseek/"):
                    final_name = f"deepseek/{model_name}"
                elif provider == "HuggingFace" and not model_name.startswith("huggingface/"):
                    final_name = f"huggingface/{model_name}"
                
                if final_name not in current_models:
                    current_models.append(final_name)
                    set_config(session, "available_models", json.dumps(current_models))
                    st.success(f"Added {final_name}")
                    st.rerun()
                else:
                    st.warning("Model already exists.")
            else:
                st.error("Enter a model name.")

    # Text area to edit models list (JSON)
    with st.expander("Edit Raw JSON List", expanded=False):
        st.markdown("Manage available models (JSON list of strings):")
        models_input = st.text_area("Available Models", value=json.dumps(current_models, indent=2), height=200)
        
        if st.button("Save JSON List"):
            try:
                new_models = json.loads(models_input)
                if not isinstance(new_models, list):
                    st.error("Models must be a list of strings.")
                else:
                    set_config(session, "available_models", json.dumps(new_models))
                    st.success("Models updated!")
                    st.rerun()
            except json.JSONDecodeError:
                st.error("Invalid JSON format.")
    
    st.info(f"Currently available models: {', '.join(current_models)}")
    st.divider()

    st.header("Data Management")
    if st.button("Load Sample Data"):
        from seed_data import seed_data
        seed_data()
        st.success("Sample data loaded! Go to 'Manager' to see it.")

    st.divider()
    
    st.header("Provider API Keys")
    st.markdown("Set your API keys here. They will be stored locally in the database.")
    
    # OpenAI
    with st.expander("OpenAI"):
        openai_key = st.text_input("OPENAI_API_KEY", value=get_config(session, "OPENAI_API_KEY", ""), type="password")
        if st.button("Save OpenAI"):
            set_config(session, "OPENAI_API_KEY", openai_key)
            st.success("Saved!")

    # Anthropic
    with st.expander("Anthropic"):
        anthropic_key = st.text_input("ANTHROPIC_API_KEY", value=get_config(session, "ANTHROPIC_API_KEY", ""), type="password")
        if st.button("Save Anthropic"):
            set_config(session, "ANTHROPIC_API_KEY", anthropic_key)
            st.success("Saved!")

    # Azure OpenAI
    with st.expander("Azure OpenAI"):
        azure_key = st.text_input("AZURE_API_KEY", value=get_config(session, "AZURE_API_KEY", ""), type="password")
        azure_base = st.text_input("AZURE_API_BASE", value=get_config(session, "AZURE_API_BASE", ""), placeholder="https://your-resource.openai.azure.com/")
        azure_version = st.text_input("AZURE_API_VERSION", value=get_config(session, "AZURE_API_VERSION", ""), placeholder="2023-05-15")
        if st.button("Save Azure"):
            set_config(session, "AZURE_API_KEY", azure_key)
            set_config(session, "AZURE_API_BASE", azure_base)
            set_config(session, "AZURE_API_VERSION", azure_version)
            st.success("Saved!")

    # AWS Bedrock
    with st.expander("AWS Bedrock"):
        aws_access = st.text_input("AWS_ACCESS_KEY_ID", value=get_config(session, "AWS_ACCESS_KEY_ID", ""), type="password")
        aws_secret = st.text_input("AWS_SECRET_ACCESS_KEY", value=get_config(session, "AWS_SECRET_ACCESS_KEY", ""), type="password")
        aws_region = st.text_input("AWS_REGION_NAME", value=get_config(session, "AWS_REGION_NAME", ""), placeholder="us-east-1")
        if st.button("Save AWS"):
            set_config(session, "AWS_ACCESS_KEY_ID", aws_access)
            set_config(session, "AWS_SECRET_ACCESS_KEY", aws_secret)
            set_config(session, "AWS_REGION_NAME", aws_region)
            st.success("Saved!")

    # Google Gemini
    with st.expander("Google Gemini"):
        gemini_key = st.text_input("GEMINI_API_KEY", value=get_config(session, "GEMINI_API_KEY", ""), type="password")
        if st.button("Save Gemini"):
            set_config(session, "GEMINI_API_KEY", gemini_key)
            st.success("Saved!")

    # DeepSeek
    with st.expander("DeepSeek"):
        deepseek_key = st.text_input("DEEPSEEK_API_KEY", value=get_config(session, "DEEPSEEK_API_KEY", ""), type="password")
        if st.button("Save DeepSeek"):
            set_config(session, "DEEPSEEK_API_KEY", deepseek_key)
            st.success("Saved!")

    # HuggingFace
    with st.expander("HuggingFace"):
        hf_key = st.text_input("HUGGINGFACE_API_KEY", value=get_config(session, "HUGGINGFACE_API_KEY", ""), type="password")
        if st.button("Save HuggingFace"):
            set_config(session, "HUGGINGFACE_API_KEY", hf_key)
            st.success("Saved!")
