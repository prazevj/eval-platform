from typing import Optional, List
from datetime import datetime
from sqlmodel import Field, SQLModel, create_engine, Session, select

# Database setup
import os

# Use /tmp which is always writable in containers
sqlite_file_name = "/tmp/database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=False)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

# Models

class Application(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Prompt(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    application_id: Optional[int] = Field(default=None, foreign_key="application.id")
    name: str = Field(index=True)
    description: Optional[str] = None
    production_version_id: Optional[int] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PromptVersion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    prompt_id: int = Field(foreign_key="prompt.id")
    version_number: int
    template: str
    variables: Optional[str] = None # JSON string of variable names
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Helper to get variables as list
    @property
    def variable_list(self):
        import json
        if self.variables:
            return json.loads(self.variables)
        return []

class Evaluation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    version_id: int = Field(foreign_key="promptversion.id")
    model_name: str
    input_variables: str # JSON string of inputs used
    output: str
    score: Optional[float] = None
    feedback: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    agent_goal: Optional[str] = None # For agent fit eval
    agent_backstory: Optional[str] = None # For agent fit eval

class AppConfig(SQLModel, table=True):
    key: str = Field(primary_key=True)
    value: str

# CRUD Utils

def get_config(session: Session, key: str, default: str = None) -> str:
    config = session.get(AppConfig, key)
    return config.value if config else default

def set_config(session: Session, key: str, value: str):
    config = session.get(AppConfig, key)
    if not config:
        config = AppConfig(key=key, value=value)
        session.add(config)
    else:
        config.value = value
        session.add(config)
    session.commit()
    session.refresh(config)

def save_evaluation(
    session: Session,
    version_id: int,
    model_name: str,
    input_variables: dict,
    output: str,
    score: float = None,
    feedback: str = None,
    agent_goal: str = None,
    agent_backstory: str = None
):
    import json
    eval_entry = Evaluation(
        version_id=version_id,
        model_name=model_name,
        input_variables=json.dumps(input_variables),
        output=output,
        score=score,
        feedback=feedback,
        agent_goal=agent_goal,
        agent_backstory=agent_backstory
    )
    session.add(eval_entry)
    session.commit()
    session.refresh(eval_entry)
    return eval_entry

def create_prompt(session: Session, name: str, description: str = None, application_id: int = None) -> Prompt:
    # Check if prompt exists within the app (or globally if we want to enforce unique names)
    # For now, let's allow same name in different apps
    statement = select(Prompt).where(Prompt.name == name)
    if application_id:
        statement = statement.where(Prompt.application_id == application_id)
    
    prompt = session.exec(statement).first()
    
    if not prompt:
        prompt = Prompt(name=name, description=description, application_id=application_id)
        session.add(prompt)
        session.commit()
        session.refresh(prompt)
    return prompt

def create_application(session: Session, name: str, description: str = None) -> Application:
    app = session.exec(select(Application).where(Application.name == name)).first()
    if not app:
        app = Application(name=name, description=description)
        session.add(app)
        session.commit()
        session.refresh(app)
    return app

def set_production_version(session: Session, prompt_id: int, version_id: int):
    prompt = session.get(Prompt, prompt_id)
    if prompt:
        prompt.production_version_id = version_id
        session.add(prompt)
        session.commit()
        session.refresh(prompt)
    return prompt

def create_version(session: Session, prompt_id: int, template: str) -> PromptVersion:
    # Find next version number
    versions = session.exec(select(PromptVersion).where(PromptVersion.prompt_id == prompt_id)).all()
    next_ver = len(versions) + 1
    
    # Extract variables from template (simple regex for {{var}})
    import re
    import json
    vars = list(set(re.findall(r'\{(\w+)\}', template)))
    
    version = PromptVersion(
        prompt_id=prompt_id,
        version_number=next_ver,
        template=template,
        variables=json.dumps(vars)
    )
    session.add(version)
    session.commit()
    session.refresh(version)
    return version

def get_latest_version(session: Session, prompt_name: str) -> Optional[PromptVersion]:
    prompt = session.exec(select(Prompt).where(Prompt.name == prompt_name)).first()
    if not prompt:
        return None
    
    # Get latest version
    statement = select(PromptVersion).where(PromptVersion.prompt_id == prompt.id).order_by(PromptVersion.version_number.desc())
    version = session.exec(statement).first()
    return version
