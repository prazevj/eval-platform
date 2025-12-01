import json
from langchain.prompts import PromptTemplate
from services.settings_service import settings_service

JUDGE_PROMPT = """
You are an impartial AI judge evaluating a response to a user query based on provided context.

Query: {query}
Response: {response}
Context: {context}

Rate the response on the following criteria (0-1 scale):
1. Accuracy: Does the response correctly answer the query using the context?
2. Coherence: Is the response well-structured, clear, and easy to understand?
3. Relevance: Is the response directly relevant to the user's query?

Return ONLY a valid JSON object with the following keys:
{{
    "accuracy": <float>,
    "coherence": <float>,
    "relevance": <float>,
    "reasoning": "<brief explanation>"
}}
"""

async def evaluate_with_llm_judge(query: str, response: str, context: str, requested_metrics: list[str] = None):
    try:
        # Default to all metrics if none requested
        if not requested_metrics:
            requested_metrics = ["accuracy", "coherence", "relevance"]
        
        # Remove judge_score from requested if present (it's calculated)
        base_metrics = [m for m in requested_metrics if m != "judge_score"]
        
       # Build dynamic prompt based on requested metrics
        metric_descriptions = {
            "accuracy": "1. Accuracy: Does the response correctly answer the query using the context?",
            "coherence": "2. Coherence: Is the response well-structured, clear, and easy to understand?",
            "relevance": "3. Relevance: Is the response directly relevant to the user's query?"
        }
        
        criteria_text = "\n".join([metric_descriptions[m] for m in base_metrics if m in metric_descriptions])
        json_keys = ", ".join([f'"{m}": <float>' for m in base_metrics])
        
        dynamic_prompt = f"""You are an impartial AI judge evaluating a response to a user query based on provided context.

Query: {{query}}
Response: {{response}}
Context: {{context}}

Rate the response on the following criteria (0-1 scale):
{criteria_text}

Return ONLY a valid JSON object with the following keys:
{{
    {json_keys},
    "reasoning": "<brief explanation>"
}}
"""
        
        llm = settings_service.get_llm_client()
        prompt = PromptTemplate(
            template=dynamic_prompt,
            input_variables=["query", "response", "context"]
        )
        chain = prompt | llm
        
        result = await chain.ainvoke({
            "query": query,
            "response": response,
            "context": context
        })
        
        # Parse JSON from content
        content = result.content
        # Clean up markdown code blocks if present
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
            
        scores = json.loads(content.strip())
        
        # Filter to only return requested metrics
        filtered_scores = {k: v for k, v in scores.items() if k in base_metrics or k == "reasoning"}
        
        # Calculate judge_score if requested
        if "judge_score" in requested_metrics and len(base_metrics) > 0:
            avg_score = sum([filtered_scores.get(m, 0) for m in base_metrics]) / len(base_metrics)
            filtered_scores["judge_score"] = avg_score
        
        return filtered_scores
    except Exception as e:
        print(f"LLM Judge evaluation failed: {e}")
        # Return 0 for all requested metrics
        error_result = {m: 0 for m in requested_metrics if m != "judge_score"}
        if "judge_score" in requested_metrics:
            error_result["judge_score"] = 0
        error_result["error"] = str(e)
        return error_result
