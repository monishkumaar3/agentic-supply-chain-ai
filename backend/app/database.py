from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base # Updated import for newer SQLAlchemy versions
from sqlalchemy.orm import sessionmaker

# Database URL (SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///./agentic_system.db"

# Create the Engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Create the SessionLocal class (This is what was missing!)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

# Dependency for FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()