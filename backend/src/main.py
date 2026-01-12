from fastapi import FastAPI
from dotenv import load_dotenv
import os
from sqlalchemy import create_engine
from sqlalchemy_utils import create_database, database_exists

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL is None:
    raise RuntimeError("Environment variables not found! Try again later")

app = FastAPI()

engine = create_engine(url=DATABASE_URL)
if not database_exists(engine.url):
    create_database(engine.url)
conn = engine.connect()
