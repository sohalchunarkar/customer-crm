# database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# pool_pre_ping=True handles stale connections, which is highly recommended for MySQL
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Create a session factory for database transactions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that our database models will inherit from
Base = declarative_base()

# Context manager dependency to yield a database session per API request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()