"""CrewAI workflows page."""

import streamlit as st
import asyncio

from ...agents.crew_workflows import get_crew_workflows
from ..components.logger import get_ui_logger
from ..components.status_display import get_status_display


def render_crew_page():
    """Render CrewAI workflows page."""
    st.title("👥 CrewAI Workflows")
    st.write("Execute multi-agent collaborative workflows using CrewAI")
    
    crew_workflows = get_crew_workflows()
    ui_logger = get_ui_logger()
    status_display = get_status_display()
    
    # Crew selection
    crew_type = st.selectbox(
        "Select Crew",
        options=['Research Team', 'Analysis Team'],
        help="Choose which crew to execute"
    )
    
    st.divider()
    
    # Crew-specific inputs
    if crew_type == 'Research Team':
        st.subheader("🔬 Research Team")
        st.write("**Agents**: Senior Researcher → Data Analyst → Technical Writer")
        st.info("This crew collaborates to conduct comprehensive research and produce a final report")
        
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g., 'Future of autonomous vehicles'",
            help="What topic should the research team investigate?"
        )
        
        if st.button("Deploy Research Team", type="primary", disabled=not topic):
            with st.spinner("Research team is working..."):
                status_display.start_workflow("Research Team")
                ui_logger.info(f"Deploying research team for: {topic}")
                
                # Execute crew
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                try:
                    result = loop.run_until_complete(
                        crew_workflows.research_team(topic)
                    )
                    loop.close()
                    
                    status_display.complete_workflow()
                    ui_logger.info("Research team completed")
                    
                    if result.get('success'):
                        st.success(f"✅ Research team completed! ({result.get('agents_used', 0)} agents)")
                        
                        # Display result
                        st.markdown("### 📖 Final Report")
                        st.write(result.get('output', 'No output available'))
                        
                        # Show collaboration details
                        with st.expander("👥 Team Collaboration Details"):
                            st.write("**Agents Involved:**")
                            st.write("1. 🔍 Senior Researcher - Gathered information")
                            st.write("2. 📊 Data Analyst - Analyzed findings")
                            st.write("3. ✍️ Technical Writer - Created report")
                    else:
                        st.error("Research team failed")
                        st.write(result.get('output', 'Unknown error'))
                        ui_logger.error("Crew execution failed")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    ui_logger.error(f"Error: {str(e)}")
                    status_display.complete_workflow()
    
    elif crew_type == 'Analysis Team':
        st.subheader("📈 Analysis Team")
        st.write("**Agents**: Data Analyst → Business Analyst")
        st.info("This crew analyzes data and provides business recommendations")
        
        data = st.text_area(
            "Data to Analyze",
            height=150,
            placeholder="Paste your data, metrics, or text...",
            help="What data should the analysis team work on?"
        )
        
        if st.button("Deploy Analysis Team", type="primary", disabled=not data):
            with st.spinner("Analysis team is working..."):
                status_display.start_workflow("Analysis Team")
                ui_logger.info("Deploying analysis team")
                
                # Execute crew
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                try:
                    result = loop.run_until_complete(
                        crew_workflows.analysis_team(data)
                    )
                    loop.close()
                    
                    status_display.complete_workflow()
                    ui_logger.info("Analysis team completed")
                    
                    if result.get('success'):
                        st.success(f"✅ Analysis team completed! ({result.get('agents_used', 0)} agents)")
                        
                        # Display result
                        st.markdown("### 💼 Business Recommendations")
                        st.write(result.get('output', 'No output available'))
                        
                        # Show collaboration details
                        with st.expander("👥 Team Collaboration Details"):
                            st.write("**Agents Involved:**")
                            st.write("1. 📊 Data Analyst - Technical analysis")
                            st.write("2. 💼 Business Analyst - Business insights")
                    else:
                        st.error("Analysis team failed")
                        st.write(result.get('output', 'Unknown error'))
                        ui_logger.error("Crew execution failed")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    ui_logger.error(f"Error: {str(e)}")
                    status_display.complete_workflow()
    
    # Status display
    st.divider()
    with st.expander("📊 Crew Status", expanded=True):
        status_display.display()
    
    # Logs
    if st.checkbox("Show Activity Logs", value=False):
        ui_logger.display()
