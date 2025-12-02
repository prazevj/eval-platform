"""
LangGraph workflow implementations with Langfuse tracing.
"""

from typing import TypedDict, Annotated, Sequence
from langgraph.graph import Graph, StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
import operator
import logging

from ..config.settings import get_settings
from ..config.llm_providers import get_llm_manager
from ..integrations.langfuse_client import trace_operation

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """State for the agent graph."""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    next: str
    output: str


class LangGraphWorkflows:
    """LangGraph workflow definitions."""
    
    def __init__(self):
        self.settings = get_settings()
        self.llm_manager = get_llm_manager()
    
    @trace_operation(name="langgraph_research_workflow")
    async def research_workflow(self, topic: str) -> dict:
        """
        Research workflow that gathers and synthesizes information.
        
        Args:
            topic: Research topic
        
        Returns:
            Research results
        """
        logger.info(f"Starting research workflow for topic: {topic}")
        
        # Define workflow steps
        async def plan_research(state: dict) -> dict:
            """Plan the research approach."""
            prompt = f"Create a research plan for the topic: {topic}. List 3-5 key areas to investigate."
            response = await self._call_llm(prompt)
            state["plan"] = response
            logger.info("Research plan created")
            return state
        
        async def gather_info(state: dict) -> dict:
            """Gather information (simulated)."""
            prompt = f"Given the research plan:\n{state['plan']}\n\nProvide key findings for the topic: {topic}"
            response = await self._call_llm(prompt)
            state["findings"] = response
            logger.info("Information gathered")
            return state
        
        async def synthesize(state: dict) -> dict:
            """Synthesize the research."""
            prompt = f"Synthesize the following findings into a coherent summary:\n{state['findings']}"
            response = await self._call_llm(prompt)
            state["output"] = response
            logger.info("Research synthesized")
            return state
        
        # Execute workflow steps
        state = {"topic": topic}
        state = await plan_research(state)
        state = await gather_info(state)
        state = await synthesize(state)
        
        return {
            "topic": topic,
            "plan": state.get("plan", ""),
            "findings": state.get("findings", ""),
            "output": state.get("output", ""),
            "success": True
        }
    
    @trace_operation(name="langgraph_analysis_workflow")
    async def analysis_workflow(self, data: str, analysis_type: str = "general") -> dict:
        """
        Analysis workflow for data/text analysis.
        
        Args:
            data: Data to analyze
            analysis_type: Type of analysis to perform
        
        Returns:
            Analysis results
        """
        logger.info(f"Starting {analysis_type} analysis workflow")
        
        async def analyze_data(state: dict) -> dict:
            """Analyze the data."""
            prompt = f"Perform a {analysis_type} analysis on the following:\n\n{data}\n\nProvide detailed insights."
            response = await self._call_llm(prompt)
            state["analysis"] = response
            logger.info("Data analyzed")
            return state
        
        async def generate_insights(state: dict) -> dict:
            """Generate actionable insights."""
            prompt = f"Based on this analysis:\n{state['analysis']}\n\nGenerate 3-5 actionable insights."
            response = await self._call_llm(prompt)
            state["insights"] = response
            logger.info("Insights generated")
            return state
        
        async def create_summary(state: dict) -> dict:
            """Create executive summary."""
            prompt = f"Create a brief executive summary of:\n{state['insights']}"
            response = await self._call_llm(prompt)
            state["output"] = response
            logger.info("Summary created")
            return state
        
        # Execute workflow
        state = {"data": data, "type": analysis_type}
        state = await analyze_data(state)
        state = await generate_insights(state)
        state = await create_summary(state)
        
        return {
            "analysis_type": analysis_type,
            "analysis": state.get("analysis", ""),
            "insights": state.get("insights", ""),
            "output": state.get("output", ""),
            "success": True
        }
    
    async def _call_llm(self, prompt: str, provider: str = None) -> str:
        """Call the configured LLM."""
        provider = provider or self.settings.default_llm_provider
        
        try:
            if provider == 'azure':
                client = self.llm_manager.azure_client
                if not client:
                    return "Azure OpenAI not configured"
                
                response = client.chat.completions.create(
                    model=self.settings.azure_openai_chat_deployment,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.7,
                    max_tokens=800
                )
                return response.choices[0].message.content
            
            elif provider == 'gemini':
                client = self.llm_manager.gemini_client
                if not client:
                    return "Google Gemini not configured"
                
                response = client.generate_content(prompt)
                return response.text
            
            elif provider == 'cohere':
                client = self.llm_manager.cohere_client
                if not client:
                    return "Cohere not configured"
                
                response = client.chat(
                    message=prompt,
                    max_tokens=800,
                    temperature=0.7
                )
                return response.text
            
        except Exception as e:
            logger.error(f"Error calling LLM: {e}")
            return f"Error: {str(e)}"


def get_langgraph_workflows() -> LangGraphWorkflows:
    """Get LangGraph workflows instance."""
    return LangGraphWorkflows()
