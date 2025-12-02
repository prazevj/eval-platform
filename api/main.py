from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import Session, select
from core.database import get_session, create_db_and_tables, Prompt, PromptVersion, get_latest_version, Application
from pydantic import BaseModel
from typing import Dict, Any

app = FastAPI(title="Prompt Ops API")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

class PromptResponse(BaseModel):
    name: str
    version: int
    template: str
    variables: list

class RunRequest(BaseModel):
    prompt_name: str
    variables: Dict[str, Any]
    model: str = "gpt-3.5-turbo"
    version: int = None # Optional, defaults to latest

@app.get("/api/prompt/{name}", response_model=PromptResponse)
def get_prompt(name: str, version: int = None, session: Session = Depends(get_session)):
    """
    Get a specific version of a prompt, or the latest if version is not specified.
    """
    if version:
        # Find specific version
        # This requires a join or two queries. simpler to do two queries for now or better helper
        # Let's find the prompt first
        prompt = session.exec(select(Prompt).where(Prompt.name == name)).first()
        if not prompt:
             raise HTTPException(status_code=404, detail="Prompt not found")
        
        pv = session.exec(select(PromptVersion).where(PromptVersion.prompt_id == prompt.id, PromptVersion.version_number == version)).first()
        if not pv:
            raise HTTPException(status_code=404, detail="Version not found")
    else:
        pv = get_latest_version(session, name)
        if not pv:
             raise HTTPException(status_code=404, detail="Prompt not found")
    
    return PromptResponse(
        name=name,
        version=pv.version_number,
        template=pv.template,
        variables=pv.variable_list
    )

@app.get("/api/apps/{app_name}/prompts/{prompt_name}/production", response_model=PromptResponse)
def get_production_prompt(app_name: str, prompt_name: str, session: Session = Depends(get_session)):
    """
    Get the PRODUCTION version of a prompt for a specific app.
    """
    from database import Application
    
    # 1. Find App
    app_obj = session.exec(select(Application).where(Application.name == app_name)).first()
    if not app_obj:
        raise HTTPException(status_code=404, detail="Application not found")
        
    # 2. Find Prompt
    prompt = session.exec(select(Prompt).where(Prompt.name == prompt_name, Prompt.application_id == app_obj.id)).first()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
        
    # 3. Get Production Version
    if not prompt.production_version_id:
        raise HTTPException(status_code=404, detail="No production version set for this prompt")
        
    pv = session.get(PromptVersion, prompt.production_version_id)
    if not pv:
        raise HTTPException(status_code=404, detail="Production version not found")
        
    return PromptResponse(
        name=prompt.name,
        version=pv.version_number,
        template=pv.template,
        variables=pv.variable_list
    )

@app.get("/api/apps/{app_name}/prompts/{prompt_name}/versions")
def list_prompt_versions(app_name: str, prompt_name: str, session: Session = Depends(get_session)):
    """
    List all versions of a prompt.
    """
    from database import Application
    
    app_obj = session.exec(select(Application).where(Application.name == app_name)).first()
    if not app_obj:
        raise HTTPException(status_code=404, detail="Application not found")
        
    prompt = session.exec(select(Prompt).where(Prompt.name == prompt_name, Prompt.application_id == app_obj.id)).first()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
        
    versions = session.exec(select(PromptVersion).where(PromptVersion.prompt_id == prompt.id).order_by(PromptVersion.version_number.desc())).all()
    
    return [
        {
            "version": v.version_number,
            "created_at": v.created_at,
            "is_production": (v.id == prompt.production_version_id)
        }
        for v in versions
    ]

@app.post("/api/run")
def run_prompt_endpoint(request: RunRequest, session: Session = Depends(get_session)):
    """
    Execute a prompt via API. 
    Note: This imports logic, which imports litellm.
    """
    from core.logic import run_prompt
    
    # Get template
    if request.version:
         prompt = session.exec(select(Prompt).where(Prompt.name == request.prompt_name)).first()
         if not prompt:
             raise HTTPException(status_code=404, detail="Prompt not found")
         pv = session.exec(select(PromptVersion).where(PromptVersion.prompt_id == prompt.id, PromptVersion.version_number == request.version)).first()
    else:
        pv = get_latest_version(session, request.prompt_name)
    
    if not pv:
        raise HTTPException(status_code=404, detail="Prompt or version not found")
        
    result = run_prompt(pv.template, request.variables, request.model)
    return {"result": result, "model": request.model, "version": pv.version_number}
