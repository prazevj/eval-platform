"""
UI logging component for Streamlit.
Provides real-time logging display in the UI.
"""

import streamlit as st
from typing import List, Dict
from datetime import datetime
import logging


class UILogger:
    """Logger that displays messages in Streamlit UI."""
    
    def __init__(self, container=None):
        """
        Initialize UI logger.
        
        Args:
            container: Streamlit container to display logs
        """
        self.container = container or st.container()
        if 'ui_logs' not in st.session_state:
            st.session_state.ui_logs = []
    
    def log(self, level: str, message: str):
        """
        Add a log message.
        
        Args:
            level: Log level (INFO, WARNING, ERROR, DEBUG)
            message: Log message
        """
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = {
            'timestamp': timestamp,
            'level': level,
            'message': message
        }
        st.session_state.ui_logs.append(log_entry)
        
        # Keep only last 100 logs
        if len(st.session_state.ui_logs) > 100:
            st.session_state.ui_logs = st.session_state.ui_logs[-100:]
    
    def info(self, message: str):
        """Log info message."""
        self.log('INFO', message)
    
    def warning(self, message: str):
        """Log warning message."""
        self.log('WARNING', message)
    
    def error(self, message: str):
        """Log error message."""
        self.log('ERROR', message)
    
    def debug(self, message: str):
        """Log debug message."""
        self.log('DEBUG', message)
    
    def display(self, max_logs: int = 50):
        """
        Display logs in the UI.
        
        Args:
            max_logs: Maximum number of logs to display
        """
        with self.container:
            st.subheader("📋 Logs")
            
            if not st.session_state.ui_logs:
                st.info("No logs yet")
                return
            
            # Display recent logs
            recent_logs = st.session_state.ui_logs[-max_logs:]
            
            for log in reversed(recent_logs):
                # Color code by level
                if log['level'] == 'ERROR':
                    st.error(f"{log['timestamp']} - {log['message']}")
                elif log['level'] == 'WARNING':
                    st.warning(f"{log['timestamp']} - {log['message']}")
                elif log['level'] == 'DEBUG':
                    st.text(f"{log['timestamp']} - [DEBUG] {log['message']}")
                else:
                    st.info(f"{log['timestamp']} - {log['message']}")
    
    def clear(self):
        """Clear all logs."""
        st.session_state.ui_logs = []


def get_ui_logger(container=None) -> UILogger:
    """Get or create UI logger instance."""
    return UILogger(container)
