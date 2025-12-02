# Prompt Ops Platform

A Streamlit-based platform for managing, versioning, and evaluating LLM prompts.

## Features
- **Prompt Versioning**: Track changes to your prompt templates.
- **Model Comparison**: Run prompts against multiple models (GPT-4, Claude, etc.) side-by-side.
- **Persona Fit**: Score prompts based on their fit for specific Agent personas.
- **API Access**: Fetch prompts programmatically via a FastAPI endpoint.

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Set API Keys**:
    Ensure you have your LLM provider keys set in your environment (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`).

## Running the Application

### 1. Start the Streamlit UI
This is the main interface for managing prompts.
```bash
streamlit run app.py
```

### 2. Start the API Server
To expose your prompts to other applications.
```bash
uvicorn api:app --reload
```

### 3. Run with Docker
You can run the entire stack using Docker Compose.

1.  (Optional) Create a `.env` file from the example:
    ```bash
    cp .env.example .env
    # Edit .env and add your keys
    ```
2.  Run Docker Compose:
    ```bash
    docker-compose up --build
    ```
The app will be available at `http://localhost:8501` and the API at `http://localhost:8000`.

**Note**: If you see warnings about missing `OPENAI_API_KEY`, you can ignore them and set the keys inside the application's **Settings** page instead.

## Usage

1.  Go to **Prompt Manager** to create a new prompt.
2.  Add a new version with a template like `Summarize this: {text}`.
3.  Go to **Model Comparison** to test it.
4.  Go to **Agent Evaluation** to see if it fits your Agent's goal.
