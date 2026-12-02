import json
from datetime import datetime
from models import AgentTask,AgentLog,Lead
from agents.registry import AGENTS
from services.ai import generate_agent_output

def create_task(session,agent_id,task_type,subject,payload):
    agent=AGENTS[agent_id]
    task=AgentTask(agent_id=agent_id,agent_name=agent["name"],task_type=task_type,subject=subject,input_payload=json.dumps(payload,ensure_ascii=False),status="Queued")
    session.add(task);session.commit();return task

def run_task(session,task_id):
    task=session.get(AgentTask,task_id)
    if not task or task.status!="Queued": return "Task not found or is not queued."
    task.status="Running";session.commit()
    try:
        payload=json.loads(task.input_payload or "{}")
        output=generate_agent_output(task.agent_id,task.task_type,payload)
        task.output_summary=output;task.status="Completed";task.completed_at=datetime.utcnow()
        session.add(AgentLog(task_id=task.id,agent_id=task.agent_id,agent_name=task.agent_name,action=task.task_type,status="Completed",api_cost=0.0,details="Task output generated. Cost is an estimate placeholder unless provider usage is connected."))
        if task.agent_id=="AGT-01":
            lead=session.query(Lead).filter(Lead.company_name==task.subject).order_by(Lead.created_at.desc()).first()
            if lead:
                lead.audit_json=output
                # A score is not fabricated from a crawl; AI output must provide a parsed score separately.
        session.commit();return output
    except Exception as e:
        task.status="Failed";task.error_message=str(e)
        session.add(AgentLog(task_id=task.id,agent_id=task.agent_id,agent_name=task.agent_name,action=task.task_type,status="Failed",details=str(e)))
        session.commit();return f"Task failed: {e}"
