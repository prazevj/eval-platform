"""
CrewAI workflow implementations with Langfuse tracing.
"""

from crewai import Agent, Task, Crew, Process
from typing import List, Dict, Any
import logging

from ..config.settings import get_settings
from ..config.llm_providers import get_llm_manager
from ..integrations.langfuse_client import trace_operation

logger = logging.getLogger(__name__)


class CrewWorkflows:
    """CrewAI workflow definitions."""
    
    def __init__(self):
        self.settings = get_settings()
        self.llm_manager = get_llm_manager()
    
    def _get_llm_config(self, provider: str = None) -> dict:
        """Get LLM configuration for CrewAI."""
        provider = provider or self.settings.default_llm_provider
        
        if provider == 'azure':
            return {
                "model": self.settings.azure_openai_chat_deployment,
                "api_key": self.settings.azure_openai_api_key,
                "azure_endpoint": self.settings.azure_openai_endpoint,
                "api_version": self.settings.azure_openai_api_version
            }
        elif provider == 'gemini':
            return {
                "model": self.settings.gemini_model,
                "api_key": self.settings.google_api_key
            }
        elif provider == 'cohere':
            return {
                "model": self.settings.cohere_model,
                "api_key": self.settings.cohere_api_key
            }
        return {}
    
    @trace_operation(name="crew_research_team")
    async def research_team(self, topic: str) -> Dict[str, Any]:
        """
        Multi-agent research team workflow.
        
        Args:
            topic: Research topic
        
        Returns:
            Research results from team collaboration
        """
        logger.info(f"Starting research team for topic: {topic}")
        
        try:
            # Define agents
            researcher = Agent(
                role='Senior Researcher',
                goal=f'Conduct comprehensive research on {topic}',
                backstory='An experienced researcher with expertise in gathering and analyzing information.',
                verbose=True,
                allow_delegation=True
            )
            
            analyst = Agent(
                role='Data Analyst',
                goal='Analyze research findings and extract key insights',
                backstory='A skilled analyst who can identify patterns and derive meaningful conclusions.',
                verbose=True,
                allow_delegation=False
            )
            
            writer = Agent(
                role='Technical Writer',
                goal='Create clear and concise documentation',
                backstory='A professional writer who excels at synthesizing complex information.',
                verbose=True,
                allow_delegation=False
            )
            
            # Define tasks
            research_task = Task(
                description=f'Research {topic} and gather comprehensive information. Focus on recent developments and key facts.',
                agent=researcher,
                expected_output='Detailed research notes with sources'
            )
            
            analysis_task = Task(
                description=f'Analyze the research findings on {topic} and identify key insights and trends.',
                agent=analyst,
                expected_output='Analysis with key insights'
            )
            
            writing_task = Task(
                description='Create a comprehensive report based on the research and analysis.',
                agent=writer,
                expected_output='Final research report'
            )
            
            # Create crew
            crew = Crew(
                agents=[researcher, analyst, writer],
                tasks=[research_task, analysis_task, writing_task],
                process=Process.sequential,
                verbose=True
            )
            
            # Execute crew
            result = crew.kickoff()
            
            logger.info("Research team completed successfully")
            
            return {
                "topic": topic,
                "output": str(result),
                "success": True,
                "agents_used": 3
            }
            
        except Exception as e:
            logger.error(f"Error in research team: {e}")
            return {
                "topic": topic,
                "output": f"Error: {str(e)}",
                "success": False
            }
    
    @trace_operation(name="crew_analysis_team")
    async def analysis_team(self, data: str) -> Dict[str, Any]:
        """
        Multi-agent analysis team workflow.
        
        Args:
            data: Data to analyze
        
        Returns:
            Analysis results from team collaboration
        """
        logger.info("Starting analysis team")
        
        try:
            # Define agents
            data_analyst = Agent(
                role='Data Analyst',
                goal='Perform detailed data analysis',
                backstory='Expert in statistical analysis and data interpretation.',
                verbose=True
            )
            
            business_analyst = Agent(
                role='Business Analyst',
                goal='Translate technical findings into business insights',
                backstory='Experienced in connecting data insights to business strategy.',
                verbose=True
            )
            
            # Define tasks
            technical_analysis = Task(
                description=f'Perform technical analysis on: {data[:500]}...',
                agent=data_analyst,
                expected_output='Technical analysis findings'
            )
            
            business_insights = Task(
                description='Convert technical analysis into actionable business recommendations.',
                agent=business_analyst,
                expected_output='Business recommendations'
            )
            
            # Create crew
            crew = Crew(
                agents=[data_analyst, business_analyst],
                tasks=[technical_analysis, business_insights],
                process=Process.sequential,
                verbose=True
            )
            
            # Execute crew
            result = crew.kickoff()
            
            logger.info("Analysis team completed successfully")
            
            return {
                "output": str(result),
                "success": True,
                "agents_used": 2
            }
            
        except Exception as e:
            logger.error(f"Error in analysis team: {e}")
            return {
                "output": f"Error: {str(e)}",
                "success": False
            }


def get_crew_workflows() -> CrewWorkflows:
    """Get CrewAI workflows instance."""
    return CrewWorkflows()
