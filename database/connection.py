
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text

# Load environment variables from .env
load_dotenv()

# Create MySQL connection URL
connection_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)

# Create database engine
engine = create_engine(
    connection_url,
    pool_pre_ping=True
)

# Test database connection
if __name__ == "__main__":
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("MySQL connected successfully!")
        print("Test result:", result.scalar())
