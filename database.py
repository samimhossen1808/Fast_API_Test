from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = 'postgresql://postgres.fjfvsgmeoyhnmayfdkft:samimhossen1808@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres'
#SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:samim1808@127.0.0.1:3306/todoapplicationdatabase"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL
    # Ei 2 line muloto SQLite er jonno
    # , 
    # connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()