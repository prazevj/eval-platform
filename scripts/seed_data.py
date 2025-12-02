def seed_data():
    import sys
    import os
    
    # Add root to sys.path to allow imports
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    
    # Import everything we need
    from sqlmodel import Session, select
    from core.database import engine, create_db_and_tables, create_prompt, create_version, create_application, set_production_version, Prompt, Application
    
    # Remove existing DB to ensure fresh start
    db_path = "/tmp/database.db"
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("Removed old database.")
        except Exception as e:
            print(f"Could not remove old database: {e}")
    
    # Create all tables using the existing engine
    create_db_and_tables()
    
    with Session(engine) as session:
        print("Seeding sample data...")
        
        # --- App 1: Enterprise RAG ---
        app1 = create_application(session, "Enterprise RAG", "Financial analysis system")
        
        p1 = create_prompt(session, "Financial Analyst", "Analyzes financial reports.", app1.id)
        
        v1_text = """You are a senior financial analyst at a top-tier investment bank. 
Your task is to analyze the provided quarterly earnings call transcript excerpt and summarize the key financial metrics, strategic initiatives, and potential risks.

Context:
{context}

User Question: {question}

Format your response as a professional memo. Use bullet points for key metrics and provide clear recommendations."""
        create_version(session, p1.id, v1_text)
        
        v2_text = """Role: Financial Risk Assessor
Objective: Identify red flags and opportunities in the following financial text.

Context:
{context}

Query: {question}

Output Format (JSON):
{{
  "risk_level": "LOW|MEDIUM|HIGH",
  "key_concerns": ["concern 1", "concern 2"],
  "opportunities": ["opportunity 1", "opportunity 2"],
  "mitigation_strategies": ["strategy 1", "strategy 2"],
  "recommendation": "BUY|HOLD|SELL"
}}"""
        v2 = create_version(session, p1.id, v2_text)
        
        # Set v2 as production
        set_production_version(session, p1.id, v2.id)
        print("Added Enterprise RAG App")

        # --- App 2: Healthcare System ---
        app2 = create_application(session, "Healthcare System", "Clinical documentation assistant")
        
        p2 = create_prompt(session, "Clinical Note Summarizer", "Summarizes doctor's notes.", app2.id)
        
        v1_text = """You are a medical scribe assistant. Convert the following raw transcript of a doctor-patient encounter into a structured SOAP (Subjective, Objective, Assessment, Plan) note.

Raw Transcript:
{transcript}

Guidelines:
- Use proper medical terminology
- Be concise and accurate
- Do not hallucinate information
- Include relevant vitals and observations

Output in standard SOAP format."""
        v1 = create_version(session, p2.id, v1_text)
        set_production_version(session, p2.id, v1.id)
        print("Added Healthcare App")
        
        # --- App 3: Marketing Suite ---
        app3 = create_application(session, "Marketing Suite", "Content generation tools")
        
        p3 = create_prompt(session, "SaaS Copy Generator", "Generates landing page copy.", app3.id)
        
        v1_text = """You are a senior copywriter specializing in B2B SaaS products.

Product Details:
- Name: {product_name}
- Target Audience: {audience}
- Key Benefit: {benefit}

Task: Write a compelling hero section for the landing page.

Requirements:
1. Headline: 8-12 words, punchy and innovative
2. Subheadline: 15-25 words, clarify the value proposition
3. Call to Action: Action-oriented button text
4. Tone: Professional yet approachable, emphasize transformation

Output Format:
HEADLINE: [your headline]
SUBHEADLINE: [your subheadline]
CTA: [button text]"""
        v1 = create_version(session, p3.id, v1_text)
        set_production_version(session, p3.id, v1.id)
        print("Added Marketing App")
        
        print("Seed complete!")

if __name__ == "__main__":
    seed_data()
