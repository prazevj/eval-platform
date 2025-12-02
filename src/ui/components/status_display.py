"""
Status display component for Streamlit.
Shows execution status and progress.
"""

import streamlit as st
from typing import Optional, Dict, Any
from datetime import datetime


class StatusDisplay:
    """Display execution status and metrics."""
    
    def __init__(self, container=None):
        """
        Initialize status display.
        
        Args:
            container: Streamlit container to display status
        """
        self.container = container or st.container()
        if 'workflow_status' not in st.session_state:
            st.session_state.workflow_status = {
                'running': False,
                'current_step': '',
                'progress': 0.0,
                'start_time': None,
                'metrics': {}
            }
    
    def start_workflow(self, workflow_name: str):
        """Mark workflow as started."""
        st.session_state.workflow_status = {
            'running': True,
            'workflow_name': workflow_name,
            'current_step': 'Initializing...',
            'progress': 0.0,
            'start_time': datetime.now(),
            'metrics': {}
        }
    
    def update_step(self, step_name: str, progress: float = None):
        """
        Update current step.
        
        Args:
            step_name: Name of current step
            progress: Progress value (0.0 to 1.0)
        """
        st.session_state.workflow_status['current_step'] = step_name
        if progress is not None:
            st.session_state.workflow_status['progress'] = progress
    
    def add_metric(self, key: str, value: Any):
        """Add or update a metric."""
        st.session_state.workflow_status['metrics'][key] = value
    
    def complete_workflow(self):
        """Mark workflow as complete."""
        st.session_state.workflow_status['running'] = False
        st.session_state.workflow_status['progress'] = 1.0
        st.session_state.workflow_status['current_step'] = 'Completed'
    
    def display(self):
        """Display current status."""
        with self.container:
            status = st.session_state.workflow_status
            
            if not status['running'] and status['progress'] == 0.0:
                st.info("No workflow running")
                return
            
            # Status header
            if status['running']:
                st.subheader(f"⚙️ Running: {status.get('workflow_name', 'Workflow')}")
            else:
                st.subheader(f"✅ Completed: {status.get('workflow_name', 'Workflow')}")
            
            # Progress bar
            st.progress(status['progress'])
            
            # Current step
            st.write(f"**Current Step:** {status['current_step']}")
            
            # Elapsed time
            if status.get('start_time'):
                elapsed = (datetime.now() - status['start_time']).seconds
                st.write(f"**Elapsed Time:** {elapsed}s")
            
            # Metrics
            if status['metrics']:
                st.write("**Metrics:**")
                cols = st.columns(len(status['metrics']))
                for i, (key, value) in enumerate(status['metrics'].items()):
                    with cols[i]:
                        st.metric(key, value)


def get_status_display(container=None) -> StatusDisplay:
    """Get or create status display instance."""
    return StatusDisplay(container)
