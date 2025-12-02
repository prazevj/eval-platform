import streamlit as st
from sqlmodel import Session, select
from core.database import create_db_and_tables, engine, Prompt, PromptVersion, Application, create_prompt, create_version, create_application, set_production_version
from ui.ui import render_top_nav

st.set_page_config(page_title="Prompt Manager", page_icon="📝")

render_top_nav()

st.title("📝 Prompt Manager")

def get_session():
    return Session(engine)

with get_session() as session:
    # --- Sidebar: Application Selection ---
    st.sidebar.header("Applications")
    apps = session.exec(select(Application)).all()
    
    # Create New App
    with st.sidebar.expander("Create New App"):
        new_app_name = st.text_input("App Name")
        new_app_desc = st.text_input("Description")
        if st.button("Create App"):
            if new_app_name:
                create_application(session, new_app_name, new_app_desc)
                st.success(f"Created {new_app_name}")
                st.rerun()
    
    if not apps:
        st.info("Create an Application to get started.")
        st.stop()
        
    selected_app_name = st.sidebar.selectbox("Select Application", [a.name for a in apps])
    selected_app = next(a for a in apps if a.name == selected_app_name)
    
    st.subheader(f"App: {selected_app.name}")
    st.caption(selected_app.description)
    st.divider()

    # --- Prompts in selected App ---
    prompts = session.exec(select(Prompt).where(Prompt.application_id == selected_app.id)).all()
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Prompts")
        # Create New Prompt
        with st.expander("Create New Prompt"):
            new_prompt_name = st.text_input("Prompt Name")
            new_prompt_desc = st.text_input("Description (Optional)")
            if st.button("Create Prompt"):
                if new_prompt_name:
                    create_prompt(session, new_prompt_name, new_prompt_desc, selected_app.id)
                    st.success(f"Created {new_prompt_name}")
                    st.rerun()
        
        if prompts:
            selected_prompt_name = st.radio("Select Prompt", [p.name for p in prompts])
            selected_prompt = next(p for p in prompts if p.name == selected_prompt_name)
        else:
            selected_prompt = None

    with col2:
        if selected_prompt:
            st.subheader(f"Versions: {selected_prompt.name}")
            
            # Show Production Version
            if selected_prompt.production_version_id:
                prod_ver = session.get(PromptVersion, selected_prompt.production_version_id)
                st.success(f"🚀 Production Version: **v{prod_ver.version_number}**")
            else:
                st.warning("⚠️ No Production Version set")

            # New Version Input
            new_template = st.text_area("New Prompt Template", height=150, placeholder="Enter prompt template here... use {variable} for dynamic parts.")
            if st.button("Save New Version"):
                if new_template:
                    create_version(session, selected_prompt.id, new_template)
                    st.success("Saved new version!")
                    st.rerun()
                else:
                    st.error("Template cannot be empty")
            
            st.divider()
            
            # List Versions
            versions = session.exec(select(PromptVersion).where(PromptVersion.prompt_id == selected_prompt.id).order_by(PromptVersion.version_number.desc())).all()
            
            for v in versions:
                with st.expander(f"Version {v.version_number} - {v.created_at.strftime('%Y-%m-%d %H:%M')}"):
                    st.code(v.template)
                    st.caption(f"Variables: {v.variable_list}")
                    
                    # Promote to Production Button
                    if selected_prompt.production_version_id != v.id:
                        if st.button(f"Promote v{v.version_number} to Production", key=f"prod_{v.id}"):
                            set_production_version(session, selected_prompt.id, v.id)
                            st.success(f"v{v.version_number} is now Live!")
                            st.rerun()
                    else:
                        st.button(f"✅ Currently Production", disabled=True, key=f"curr_{v.id}")
