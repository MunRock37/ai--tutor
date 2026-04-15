import os
from sqlmodel import create_engine, SQLModel, Session
from dotenv import load_dotenv

load_dotenv()

database_url = os.environ.get("DATABASE_URL", "sqlite:///./tutor.db")

connect_args = {"check_same_thread": False}
engine = create_engine(database_url, echo=False, connect_args=connect_args)

def create_db_and_tables():
    from db.models import TutorSession, EvaluationRecord, HILDecision
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
