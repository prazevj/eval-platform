import streamlit as st

def render_top_nav():
    """
    Renders a top navigation bar using st.page_link.
    """
    st.markdown("""
    <style>
        /* Simple styling to make the nav look a bit better */
        div[data-testid="stHorizontalBlock"] {
            align-items: center;
        }
        /* Hide Sidebar completely */
        [data-testid="stSidebar"] {
            display: none;
        }
        [data-testid="collapsedControl"] {
            display: none;
        }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        st.page_link("app.py", label="Overview", icon="🏠")
    with col2:
        st.page_link("pages/1_Prompt_Manager.py", label="Manager", icon="📝")
    with col3:
        st.page_link("pages/2_Model_Comparison.py", label="Compare", icon="⚖️")
    with col4:
        st.page_link("pages/3_Persona_Fit.py", label="Persona", icon="🧩")
    with col5:
        st.page_link("pages/5_Prompt_Optimizer.py", label="Optimizer", icon="✨")
    with col6:
        st.page_link("pages/4_Settings.py", label="Settings", icon="⚙️")
    
    st.divider()
