from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy import Column,Integer,String,Text,Float,DateTime,ForeignKey,Boolean

class Base(DeclarativeBase): pass
class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True); email=Column(String(255),unique=True,index=True); password_hash=Column(String(255)); role=Column(String(30),default="owner"); active=Column(Boolean,default=True); created_at=Column(DateTime,default=datetime.utcnow)
class Lead(Base):
    __tablename__="leads"
    id=Column(Integer,primary_key=True); company_name=Column(String(255),nullable=False); domain=Column(String(500)); niche=Column(String(150)); country=Column(String(100)); city=Column(String(100)); email=Column(String(255)); notes=Column(Text); lead_score=Column(Integer,default=0); audit_json=Column(Text); status=Column(String(50),default="New"); created_at=Column(DateTime,default=datetime.utcnow)
class Client(Base):
    __tablename__="clients"
    id=Column(Integer,primary_key=True); company_name=Column(String(255),nullable=False); website=Column(String(500)); email=Column(String(255)); country=Column(String(100)); plan_tier=Column(String(100),default="Starter"); monthly_price=Column(Float,default=0); status=Column(String(50),default="Onboarding"); stripe_customer_id=Column(String(255)); stripe_subscription_id=Column(String(255)); created_at=Column(DateTime,default=datetime.utcnow)
class Plan(Base):
    __tablename__="plans"
    id=Column(Integer,primary_key=True); name=Column(String(100),unique=True); monthly_price=Column(Float,default=0); currency=Column(String(8),default="EUR"); article_quota=Column(Integer,default=0); backlink_quota=Column(Integer,default=0); description=Column(Text)
class AgentTask(Base):
    __tablename__="agent_tasks"
    id=Column(Integer,primary_key=True); agent_id=Column(String(20)); agent_name=Column(String(150)); task_type=Column(String(200)); subject=Column(String(255)); input_payload=Column(Text); output_summary=Column(Text); error_message=Column(Text); status=Column(String(40),default="Queued"); created_at=Column(DateTime,default=datetime.utcnow); completed_at=Column(DateTime)
class AgentLog(Base):
    __tablename__="agent_logs"
    id=Column(Integer,primary_key=True); task_id=Column(Integer,ForeignKey("agent_tasks.id")); agent_id=Column(String(20)); agent_name=Column(String(150)); action=Column(String(255)); status=Column(String(40)); api_cost=Column(Float,default=0); details=Column(Text); created_at=Column(DateTime,default=datetime.utcnow)
class Deliverable(Base):
    __tablename__="deliverables"
    id=Column(Integer,primary_key=True); client_id=Column(Integer,ForeignKey("clients.id")); billing_month=Column(String(7)); kind=Column(String(80)); title=Column(String(500)); live_url=Column(String(1000)); metric_value=Column(String(255)); status=Column(String(50),default="Planned"); created_at=Column(DateTime,default=datetime.utcnow); client=relationship("Client")
class Invoice(Base):
    __tablename__="invoices"
    id=Column(Integer,primary_key=True); client_id=Column(Integer,ForeignKey("clients.id")); amount=Column(Float,default=0); currency=Column(String(8),default="EUR"); due_date=Column(String(20)); status=Column(String(40),default="Draft"); stripe_invoice_id=Column(String(255)); pdf_url=Column(String(1000)); created_at=Column(DateTime,default=datetime.utcnow); client=relationship("Client")
