from sqlalchemy import Column, Integer, String, DateTime,Text
from utility_database import Base
from sqlalchemy import create_engine
class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String(255))
    email = Column(String(245))
    password = Column(String(255))
    otp = Column(String(245))
class RefreshToken(Base):
    __tablename__ = "refresh_token"
    id = Column(Integer, primary_key=True, index=True,  autoincrement=True)
    token = Column(Text)
engine = create_engine(f"mysql+pymysql://admin:admin123@db:3306/billingdb",
pool_size=10,  
max_overflow=200,   
pool_timeout=600,  
pool_recycle=1800)
Base.metadata.create_all(bind=engine)