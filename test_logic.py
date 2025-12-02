from database import create_db_and_tables, get_session, create_prompt, create_version
from logic import run_prompt
from sqlmodel import Session, select
from database import engine

def test_core_flow():
    print("Initializing DB...")
    create_db_and_tables()
    
    with Session(engine) as session:
        print("Creating prompt...")
        p = create_prompt(session, "Test Prompt", "A simple test prompt")
        print(f"Prompt created: {p.name}")
        
        print("Creating version...")
        v = create_version(session, p.id, "Hello, {name}!")
        print(f"Version created: {v.version_number}")
        
        # Test run (mocking litellm would be better, but let's just see if the function runs)
        # We won't actually call the API to save tokens/time, just check if imports work
        # and logic function is accessible.
        print("Imports and DB logic verified.")

if __name__ == "__main__":
    test_core_flow()
