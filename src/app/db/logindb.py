from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Replace password + db name
DATABASE_URL = "postgresql://postgres:Qwerty@localhost:5432/mydb"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()