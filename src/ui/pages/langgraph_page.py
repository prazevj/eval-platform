"""LangGraph workflows page."""

import streamlit as st
import asyncio

from ...agents.langgraph_workflows import get_langgraph_workflows
from ..components.logger import get_ui_logger
from ..components.status_display import get_status_display


def render_langgraph_page():
    """Render LangGraph workflows page."""
    st.title("🔄 LangGraph Workflows")
    st.write("Execute multi-step agent workflows using LangGraph")
    
    workflows = get_langgraph_workflows()
    ui_logger = get_ui_logger()
    status_display = get_status_display()
    
    # Workflow selection
    workflow_type = st.selectbox(
        "Select Workflow",
        options=['Research Workflow', 'Analysis Workflow'],
        help="Choose the type of workflow to execute"
    )
    
    st.divider()
    
    # Workflow-specific inputs
    if workflow_type == 'Research Workflow':
        st.subheader("🔍 Research Workflow")
        st.write("Multi-step research workflow: Plan → Gather → Synthesize")
        
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g., 'Impact of AI on healthcare'",
            help="What topic would you like to research?"
        )
        
        if st.button("Start Research", type="primary", disabled=not topic):
            with st.spinner("Executing research workflow..."):
                status_display.start_workflow("Research Workflow")
                ui_logger.info(f"Starting research on: {topic}")
                
                # Execute workflow
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                try:
                    result = loop.run_until_complete(workflows.research_workflow(topic))
                    loop.close()
                    
                    status_display.complete_workflow()
                    ui_logger.info("Research workflow completed")
                    
                    if result.get('success'):
                        st.success("✅ Research completed successfully!")
                        
                        # Display results in tabs
                        tabs = st.tabs(["📋 Plan", "🔎 Findings", "📊 Summary"])
                        
                        with tabs[0]:
                            st.markdown("### Research Plan")
                            st.write(result.get('plan', 'No plan available'))
                        
                        with tabs[1]:
                            st.markdown("### Findings")
                            st.write(result.get('findings', 'No findings available'))
                        
                        with tabs[2]:
                            st.markdown("### Final Summary")
                            st.write(result.get('output', 'No output available'))
                    else:
                        st.error("Research workflow failed")
                        ui_logger.error("Workflow failed")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    ui_logger.error(f"Error: {str(e)}")
                    status_display.complete_workflow()
    
    elif workflow_type == 'Analysis Workflow':
        st.subheader("📊 Analysis Workflow")
        st.write("Multi-step analysis workflow: Analyze → Extract Insights → Summarize")
        
        data = st.text_area(
            "Data to Analyze",
            height=150,
            placeholder="Paste your data or text to analyze...",
            help="Enter the data you want to analyze"
        )
        
        analysis_type = st.selectbox(
            "Analysis Type",
            options=['general', 'technical', 'business', 'sentiment'],
            help="Type of analysis to perform"
        )
        
        if st.button("Start Analysis", type="primary", disabled=not data):
            with st.spinner("Executing analysis workflow..."):
                status_display.start_workflow("Analysis Workflow")
                ui_logger.info(f"Starting {analysis_type} analysis")
                
                # Execute workflow
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                try:
                    result = loop.run_until_complete(
                        workflows.analysis_workflow(data, analysis_type)
                    )
                    loop.close()
                    
                    status_display.complete_workflow()
                    ui_logger.info("Analysis workflow completed")
                    
                    if result.get('success'):
                        st.success("✅ Analysis completed successfully!")
                        
                        # Display results in tabs
                        tabs = st.tabs(["🔬 Analysis", "💡 Insights", "📝 Summary"])
                        
                        with tabs[0]:
                            st.markdown("### Detailed Analysis")
                            st.write(result.get('analysis', 'No analysis available'))
                        
                        with tabs[1]:
                            st.markdown("### Key Insights")
                            st.write(result.get('insights', 'No insights available'))
                        
                        with tabs[2]:
                            st.markdown("### Executive Summary")
                            st.write(result.get('output', 'No output available'))
                    else:
                        st.error("Analysis workflow failed")
                        ui_logger.error("Workflow failed")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    ui_logger.error(f"Error: {str(e)}")
                    status_display.complete_workflow()
    
    # Status display
    st.divider()
    with st.expander("📊 Workflow Status", expanded=True):
        status_display.display()
    
    # Logs
    if st.checkbox("Show Logs", value=False):
        ui_logger.display()
