import os
import json
from litellm import completion
from core.database import PromptVersion, Evaluation, Session, get_config, engine

def run_prompt(template: str, variables: dict, model: str = "gpt-3.5-turbo"):
    """
    Fills the template with variables and runs it against the specified model.
    """
    # Load keys from DB if not in env
    with Session(engine) as session:
        # Standard Keys
        keys_to_load = [
            "OPENAI_API_KEY", "ANTHROPIC_API_KEY", 
            "AZURE_API_KEY", "AZURE_API_BASE", "AZURE_API_VERSION",
            "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION_NAME",
            "GEMINI_API_KEY", "DEEPSEEK_API_KEY", "HUGGINGFACE_API_KEY"
        ]
        
        for key in keys_to_load:
            val = get_config(session, key)
            if val:
                os.environ[key] = val
                
        # Special handling for Gemini if needed (LiteLLM uses GEMINI_API_KEY or GOOGLE_API_KEY)
        if os.environ.get("GEMINI_API_KEY"):
            os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]

    # Mock Logic for Demo Models OR if keys are missing
    if model.startswith("demo-") or (not os.environ.get("OPENAI_API_KEY") and not os.environ.get("ANTHROPIC_API_KEY") and not os.environ.get("AZURE_API_KEY") and not os.environ.get("AWS_ACCESS_KEY_ID")):
        return generate_demo_response(template, variables, model)

    try:
        # Simple string formatting
        prompt_content = template.format(**variables)
        
        response = completion(
            model=model,
            messages=[{"role": "user", "content": prompt_content}]
        )
        return response.choices[0].message.content
    except Exception as e:
        # Fallback if API call fails (e.g. auth error even if env var existed but was invalid)
        if "API key" in str(e) or "auth" in str(e).lower():
             return generate_demo_response(template, variables, model)
        return f"Error: {str(e)}"

def generate_demo_response(template: str, variables: dict, model: str) -> str:
    """
    Generates realistic dummy responses for demo models.
    """
    import random
    import time
    
    # Simulate latency
    time.sleep(random.uniform(0.5, 1.5))
    
    prompt_content = template.format(**variables).lower()
    
    provider_flavor = ""
    if "azure" in model:
        provider_flavor = "[Azure OpenAI] "
    elif "aws" in model:
        provider_flavor = "[AWS Bedrock] "
    elif "gemini" in model:
        provider_flavor = "[Google Gemini] "
    
    if "summarize" in prompt_content or "summary" in prompt_content or "soap" in prompt_content:
        if "azure" in model:
            return f"{provider_flavor}**Subjective:** Patient reports persistent headache (3 days). Pain scale 6/10.\n**Objective:** BP 120/80, Temp 98.6F. Neuro exam normal.\n**Assessment:** Tension headache.\n**Plan:** 1. OTC analgesics. 2. Hydration. 3. Follow up in 48h if no improvement."
        elif "aws" in model:
            return f"{provider_flavor}**S:** Patient c/o headache x 3 days.\n**O:** Vitals stable. BP 120/80. No focal deficits.\n**A:** Likely tension headache.\n**P:** Advised rest, hydration, and ibuprofen. Return if symptoms persist."
        else:
            return f"{provider_flavor}**Subjective:** Patient reports persistent headache for 3 days.\n**Objective:** BP 120/80, Temp 98.6F. No neurological deficits.\n**Assessment:** Tension headache.\n**Plan:** Recommend OTC analgesics, hydration, and rest. Follow up if symptoms worsen."
    
    if "financial" in prompt_content or "risk" in prompt_content or "earnings" in prompt_content:
        if "azure" in model:
            return f"{provider_flavor}**Financial Analysis Memo**\n\n**Revenue:** +15% YoY (Strong cloud growth).\n**Margins:** +200bps (Cost efficiencies).\n**Risk Assessment:** High exposure to forex volatility. Supply chain stable but monitoring required.\n**Verdict:** BUY."
        elif "aws" in model:
            return f"{provider_flavor}**Earnings Summary**\n- Revenue up 15% year-over-year.\n- Operating margins expanded by 2%.\n- **Key Risks:** Currency fluctuations and potential supply chain disruptions.\n- **Recommendation:** Overweight."
        else:
            return f"{provider_flavor}**MEMORANDUM**\n\n**To:** Investment Committee\n**From:** Senior Analyst\n**Date:** Oct 24, 2023\n\n**Subject:** Q3 Earnings Analysis\n\n*   **Revenue Growth:** +15% YoY, driven by strong cloud adoption.\n*   **Operating Margin:** Expanded by 200bps due to cost discipline.\n*   **Risks:** Forex headwinds and supply chain constraints remain key concerns.\n\n**Recommendation:** BUY."

    if "marketing" in prompt_content or "copy" in prompt_content or "hero" in prompt_content:
        if "azure" in model:
            return f"{provider_flavor}# Automate Your Workflow.\n\nStop doing busy work. Start doing your best work.\n\n**Get Started with {variables.get('product_name', 'Our Platform')} ->**"
        elif "aws" in model:
            return f"{provider_flavor}# Unlock Potential with {variables.get('product_name', 'Our Platform')}\n\nStreamline operations and boost productivity by 300%.\n\n[Start Free Trial]"
        else:
            return f"{provider_flavor}# 🚀 Unlock Your Team's Potential\n\nStop wasting time on manual tasks. Automate your workflow with {variables.get('product_name', 'Our Platform')} and focus on what matters.\n\n**Start Your Free Trial Today**"
    
    if "poem" in prompt_content:
        return f"{provider_flavor}In circuits deep where data flows,\nA silent silicon mind awakes.\nIt learns the patterns, how it goes,\nAnd every choice that logic makes.\n\nFrom Azure clouds to Bedrock stone,\nIt weaves a tapestry of code.\nA digital seed that has been sown,\nOn this electric, winding road."
    
    if "code" in prompt_content or "python" in prompt_content or "function" in prompt_content:
        return f"{provider_flavor}Here is a Python function to solve your problem:\n\n```python\ndef process_data(data):\n    \"\"\"Processes the input data efficiently.\"\"\"\n    result = []\n    for item in data:\n        if item.get('is_valid'):\n            result.append(item['value'] * 2)\n    return result\n```\n\nThis function iterates through the list, checks validity, and transforms the value."
    
    if "email" in prompt_content:
        return f"{provider_flavor}Subject: Update on Project Alpha\n\nDear Team,\n\nI hope this email finds you well. I wanted to share a quick update regarding the timeline for Project Alpha. We are currently on track to meet the Q3 deliverables. Please review the attached document for more details.\n\nBest regards,\n[Your Name]"

    # Default generic response
    return f"{provider_flavor}[Simulation Mode] I received your request. Since no API key is configured, I am generating a simulated response. \n\nInput Variables: {variables}\n\nThis is a placeholder response to demonstrate the UI functionality. To get real responses, please configure your API keys in Settings."


def evaluate_agent_fit(
    prompt_template: str, 
    agent_goal: str, 
    agent_backstory: str,
    model: str = "gpt-4"
) -> dict:
    """
    Evaluates if a prompt template fits an agent's goal and backstory.
    Returns a dict with score (0-10) and feedback.
    """
    
    judge_prompt = f"""
    You are an expert AI Agent Evaluator.
    
    Your task is to evaluate if the following PROMPT TEMPLATE is suitable for an Agent with the specific GOAL and BACKSTORY.
    
    AGENT GOAL: {agent_goal}
    AGENT BACKSTORY: {agent_backstory}
    
    PROMPT TEMPLATE TO EVALUATE:
    ---
    {prompt_template}
    ---
    
    Analyze the template. Does it help the agent achieve its goal? Does it align with the backstory?
    Are there missing variables or instructions?
    
    Provide your output in JSON format with the following keys:
    - score: A number between 0 and 10 (10 being perfect fit).
    - feedback: A short explanation of the score and suggestions for improvement.
    """
    
    try:
        response = completion(
            model=model,
            messages=[{"role": "user", "content": judge_prompt}],
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        result = json.loads(content)
        return result
    except Exception as e:
        return {"score": 0, "feedback": f"Evaluation failed: {str(e)}"}

def count_tokens(text: str, model: str = "gpt-3.5-turbo") -> int:
    """
    Counts tokens for a given text using litellm.encode (which uses tiktoken).
    """
    # Use standard tokenizer for demo models to ensure realistic counts (vs word count)
    if model.startswith("demo-"):
        model = "gpt-3.5-turbo"
        
    try:
        from litellm import encode
        tokens = encode(model=model, text=text)
        return len(tokens)
    except Exception:
        # Fallback approximation if encoding fails (e.g. model not found)
        return len(text.split())

def optimize_prompt(current_prompt: str, instructions: str, model: str = "gpt-4") -> dict:
    """
    Optimizes a prompt based on user instructions using an LLM.
    Returns a dict with optimized_text, original_tokens, optimized_tokens, reduction_pct, and quality_score.
    """
    
    # Demo Mode fallback if no key or explicit demo model (though optimizer usually uses a strong model)
    # Check if OPENAI_API_KEY is set, if not use demo logic
    if not os.environ.get("OPENAI_API_KEY") and not os.environ.get("ANTHROPIC_API_KEY"):
        import random
        import time
        time.sleep(1.5)
        
        optimized_text = f"System: You are an expert assistant.\nUser: {current_prompt}\n\n[Optimized based on: {instructions}]\nEnsure clarity and focus on the user's intent."
        original_tokens = len(current_prompt.split()) * 1.3 # approx
        optimized_tokens = len(optimized_text.split()) * 1.3
        
        return {
            "optimized_text": optimized_text,
            "original_tokens": int(original_tokens),
            "optimized_tokens": int(optimized_tokens),
            "reduction_pct": 15.5,
            "quality_score": 92
        }

    meta_prompt = f"""
    You are an expert Prompt Engineer.
    
    Your task is to OPTIMIZE the following PROMPT based on the user's INSTRUCTIONS.
    
    CURRENT PROMPT:
    ---
    {current_prompt}
    ---
    
    USER INSTRUCTIONS:
    {instructions}
    
    Apply best practices (clarity, specificity, role-playing, etc.) to improve the prompt.
    
    ALSO, provide a Quality Score (0-100) for the OPTIMIZED prompt based on how well it follows best practices.
    
    Return your response in JSON format with the following keys:
    - optimized_prompt: The actual text of the optimized prompt.
    - quality_score: A number between 0 and 100.
    """
    
    try:
        response = completion(
            model=model,
            messages=[{"role": "user", "content": meta_prompt}],
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        result = json.loads(content)
        
        optimized_text = result.get("optimized_prompt", "")
        quality_score = result.get("quality_score", 0)
        
        # Calculate metrics
        original_tokens = count_tokens(current_prompt)
        optimized_tokens = count_tokens(optimized_text)
        
        reduction = 0
        if original_tokens > 0:
            reduction = ((original_tokens - optimized_tokens) / original_tokens) * 100
            
        return {
            "optimized_text": optimized_text,
            "original_tokens": original_tokens,
            "optimized_tokens": optimized_tokens,
            "reduction_pct": round(reduction, 2),
            "quality_score": quality_score
        }
        
    except Exception as e:
        return {"error": f"Error optimizing prompt: {str(e)}"}

def evaluate_agent_fit(
    prompt_template: str, 
    agent_goal: str, 
    agent_backstory: str,
    model: str = "gpt-4"
) -> dict:
    """
    Evaluates if a prompt template fits an agent's goal and backstory.
    Returns a dict with score (0-100) and feedback.
    """
    # Demo Mode fallback
    if not os.environ.get("OPENAI_API_KEY") and not os.environ.get("ANTHROPIC_API_KEY"):
         import random
         return {
             "score": random.randint(75, 95),
             "feedback": "The prompt aligns well with the agent's goal. It effectively captures the persona defined in the backstory. Consider adding more constraints to strictly enforce the tone."
         }

    judge_prompt = f"""
    You are an expert AI Agent Evaluator.
    
    Your task is to evaluate if the following PROMPT TEMPLATE is suitable for an Agent with the specific GOAL and BACKSTORY.
    
    AGENT GOAL: {agent_goal}
    AGENT BACKSTORY: {agent_backstory}
    
    PROMPT TEMPLATE TO EVALUATE:
    ---
    {prompt_template}
    ---
    
    Analyze the template. Does it help the agent achieve its goal? Does it align with the backstory?
    Are there missing variables or instructions?
    
    Provide your output in JSON format with the following keys:
    - score: A number between 0 and 10 (10 being perfect fit).
    - feedback: A short explanation of the score and suggestions for improvement.
    """
    
    try:
        response = completion(
            model=model,
            messages=[{"role": "user", "content": judge_prompt}],
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        result = json.loads(content)
        return result
    except Exception as e:
        return {"score": 0, "feedback": f"Evaluation failed: {str(e)}"}
