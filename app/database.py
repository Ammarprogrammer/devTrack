from sqlmodel import SQLModel, create_engine, Session
from app.config import settings

# Get database URL from settings
DATABASE_URL = settings.database_url

# Fix Railway's URL format (postgres:// → postgresql://)
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(settings.database_url, echo=True)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session #means — give this session to whoever asked for it, then close it when done