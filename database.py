import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from models import Base
from pathlib import Path

def _url():
    url=setting("DATABASE_URL","sqlite:///agency.db")
    if url.startswith("postgres://"): url=url.replace("postgres://","postgresql+psycopg://",1)
    if url.startswith("postgresql://"): url=url.replace("postgresql://","postgresql+psycopg://",1)
    return url

URL=_url()
connect_args={"check_same_thread":False} if URL.startswith("sqlite") else {}
engine=create_engine(URL,connect_args=connect_args,pool_pre_ping=True)
SessionLocal=sessionmaker(bind=engine,autoflush=False,autocommit=False)

def init_db():
    Base.metadata.create_all(bind=engine)
    from models import Plan
    s=SessionLocal()
    try:
        if s.query(Plan).count()==0:
            s.add_all([
                Plan(name="Starter",monthly_price=499,currency="EUR",article_quota=2,backlink_quota=1,description="Essential SEO foundations"),
                Plan(name="Growth",monthly_price=950,currency="EUR",article_quota=4,backlink_quota=3,description="Ongoing growth programme"),
                Plan(name="Scale",monthly_price=1800,currency="EUR",article_quota=6,backlink_quota=5,description="Advanced SEO execution"),
                Plan(name="Enterprise",monthly_price=3200,currency="EUR",article_quota=12,backlink_quota=10,description="Custom enterprise programme")])
            s.commit()
    finally:s.close()

def get_session(): return SessionLocal()
