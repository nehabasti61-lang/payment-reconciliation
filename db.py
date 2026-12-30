"""One place that knows how to connect to the database."""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
def get_engine():
    load_dotenv() # reads the .env file
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is missing. Create a .env file.")
    return create_engine(url)
