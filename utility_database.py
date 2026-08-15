from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
engine = create_engine(f"mysql+pymysql://admin:admin123@db:3306/billingdb",
pool_size=10,  
max_overflow=200,   
pool_timeout=600,  
pool_recycle=1800)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
