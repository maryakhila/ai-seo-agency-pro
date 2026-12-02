import streamlit as st
from dotenv import load_dotenv
from database import init_db, get_session
from auth import ensure_owner, login_form, logout
from models import Lead, Client, AgentTask, Deliverable, Invoice, AgentLog, User, Plan
from agents.registry import AGENTS
from orchestrator import create_task, run_task
from services.ai import gemini_available
from services.analytics import agency_metrics
from services.proposals import build_proposal_text

load_dotenv()
st.set_page_config(page_title="AI SEO Agency Pro", page_icon="🚀", layout="wide")
init_db()
ensure_owner()

if not st.session_state.get("authenticated"):
    login_form()
    st.stop()

user = st.session_state.get("user", {})
with st.sidebar:
    st.title("🚀 AI SEO Agency Pro")
    st.caption(f"Signed in: {user.get('email','Owner')}")
    page = st.radio("Navigation", [
        "Owner Dashboard", "Lead Acquisition", "Sales & Proposals",
        "Clients & Onboarding", "AI Agent Workforce", "Task Queue & Logs",
        "Deliverables & Reports", "Billing & Plans", "Client Portal Preview",
        "Settings & Integrations"
    ])
    st.divider()
    st.caption("Owner control center")
    if st.button("Log out", use_container_width=True):
        logout()
        st.rerun()

session = get_session()
try:
    if page == "Owner Dashboard":
        st.title("Owner Super Admin Dashboard")
        m = agency_metrics(session)
        cols = st.columns(5)
        for c, (label, value) in zip(cols, m.items()):
            c.metric(label, value)
        st.subheader("Recent agent activity")
        logs = session.query(AgentLog).order_by(AgentLog.created_at.desc()).limit(12).all()
        if logs:
            st.dataframe([{"Time": x.created_at, "Agent": x.agent_name, "Action": x.action, "Status": x.status, "Cost": x.api_cost} for x in logs], use_container_width=True)
        else:
            st.info("No agent actions yet. Create a lead or run an agent task to begin.")
        st.subheader("Recent tasks")
        tasks = session.query(AgentTask).order_by(AgentTask.created_at.desc()).limit(10).all()
        st.dataframe([{"ID": t.id, "Agent": t.agent_name, "Task": t.task_type, "Status": t.status, "Client/Lead": t.subject or "-"} for t in tasks], use_container_width=True)
        st.caption("Metrics reflect records stored in this installation; connect integrations to populate live external data.")

    elif page == "Lead Acquisition":
        st.title("Stage 1 · Acquisition")
        st.write("Create and qualify prospects. External Maps/SERP providers require their own API credentials and terms-compliant access.")
        with st.form("lead_form"):
            a,b,c = st.columns(3)
            name = a.text_input("Business name *")
            domain = b.text_input("Website")
            niche = c.text_input("Industry / niche")
            d,e,f = st.columns(3)
            country = d.text_input("Country")
            city = e.text_input("City")
            email = f.text_input("Contact email")
            notes = st.text_area("Notes / known SEO issues")
            submitted = st.form_submit_button("Save lead")
        if submitted:
            if not name.strip():
                st.error("Business name is required.")
            else:
                lead = Lead(company_name=name.strip(), domain=domain.strip(), niche=niche.strip(), country=country.strip(), city=city.strip(), email=email.strip(), notes=notes, status="New")
                session.add(lead); session.commit()
                st.success(f"Lead saved (ID {lead.id}).")
        st.subheader("Lead list")
        leads = session.query(Lead).order_by(Lead.created_at.desc()).all()
        if leads:
            st.dataframe([{"ID":x.id,"Business":x.company_name,"Website":x.domain,"Niche":x.niche,"Location":", ".join(filter(None,[x.city,x.country])),"Score":x.lead_score,"Status":x.status} for x in leads], use_container_width=True)
            selected = st.selectbox("Select lead to AI-audit", [x.id for x in leads], format_func=lambda i: next((f"{x.company_name} (#{x.id})" for x in leads if x.id==i), str(i)))
            if st.button("Create AI SEO audit task"):
                lead = session.get(Lead, selected)
                task = create_task(session, "AGT-01", "Lead SEO opportunity audit", lead.company_name, {"company_name":lead.company_name,"website":lead.domain,"niche":lead.niche,"city":lead.city,"country":lead.country,"notes":lead.notes})
                st.success(f"Task #{task.id} queued. Run it from Task Queue & Logs.")
        else: st.info("No leads yet.")

    elif page == "Sales & Proposals":
        st.title("Stage 2 · Sales & Closing")
        leads = session.query(Lead).order_by(Lead.created_at.desc()).all()
        if not leads: st.info("Add a lead first."); st.stop()
        lead_id = st.selectbox("Choose prospect", [x.id for x in leads], format_func=lambda i: next(x.company_name for x in leads if x.id==i))
        lead = session.get(Lead, lead_id)
        plans = session.query(Plan).all()
        with st.form("proposal"):
            plan = st.selectbox("Package", plans, format_func=lambda p:f"{p.name} · {p.currency} {p.monthly_price}/month") if plans else None
            custom_price = st.number_input("Monthly price (override)", min_value=0.0, value=float(plan.monthly_price if plan else 0))
            scope = st.text_area("Proposed scope", "Technical SEO audit, keyword mapping, on-page optimisation, content plan and monthly reporting.")
            timeline = st.text_input("Initial timeline", "30 days")
            make = st.form_submit_button("Generate proposal draft")
        if make:
            proposal = build_proposal_text(lead, plan, custom_price, scope, timeline)
            st.session_state["proposal_text"] = proposal
            st.session_state["proposal_lead_id"] = lead.id
        if st.session_state.get("proposal_text"):
            st.text_area("Proposal draft", st.session_state["proposal_text"], height=360)
            st.download_button("Download proposal (.txt)", st.session_state["proposal_text"], file_name=f"proposal-lead-{st.session_state['proposal_lead_id']}.txt")
            st.warning("Draft only: review scope, claims, pricing, terms and client details before sending. E-signature and email delivery are not activated until configured.")

    elif page == "Clients & Onboarding":
        st.title("Stage 3 · Clients & Onboarding")
        with st.form("client_form"):
            a,b,c = st.columns(3)
            name=a.text_input("Client / company *"); website=b.text_input("Website"); email=c.text_input("Contact email")
            d,e = st.columns(2)
            country=d.text_input("Country"); plan_name=e.selectbox("Plan", ["Starter","Growth","Scale","Enterprise"])
            submitted=st.form_submit_button("Create client workspace")
        if submitted:
            if not name.strip(): st.error("Client name required.")
            else:
                client=Client(company_name=name.strip(),website=website.strip(),email=email.strip(),country=country.strip(),plan_tier=plan_name,status="Onboarding")
                session.add(client); session.commit(); st.success(f"Client workspace created: #{client.id}")
        clients=session.query(Client).order_by(Client.created_at.desc()).all()
        st.subheader("Master client directory")
        if clients: st.dataframe([{"ID":x.id,"Client":x.company_name,"Website":x.website,"Plan":x.plan_tier,"Status":x.status,"MRR":x.monthly_price} for x in clients],use_container_width=True)
        else: st.info("No clients onboarded yet.")
        st.caption("GSC, GA4 and CMS credentials should be connected per client using secure secrets/OAuth. Do not paste credentials into notes.")

    elif page == "AI Agent Workforce":
        st.title("Stage 4 · AI Agent Workforce")
        st.write("Eight role-based agents. Current release supports queued task creation and AI-assisted draft outputs; external publishing, outreach and code changes require integrations and approval.")
        for aid, agent in AGENTS.items():
            with st.expander(f"{aid} · {agent['name']} — {agent['department']}"):
                st.write(agent["description"])
                st.caption("Trigger: "+agent["trigger"])
                st.caption("Guardrail: "+agent["guardrail"])
        st.success("All 8 agent roles are registered.")

    elif page == "Task Queue & Logs":
        st.title("Central AI Orchestrator · Task Queue")
        tasks=session.query(AgentTask).order_by(AgentTask.created_at.desc()).all()
        if tasks:
            st.dataframe([{"ID":t.id,"Agent":t.agent_name,"Type":t.task_type,"Subject":t.subject,"Status":t.status,"Created":t.created_at} for t in tasks],use_container_width=True)
            queued=[t.id for t in tasks if t.status=="Queued"]
            if queued:
                tid=st.selectbox("Queued task",queued)
                if st.button("Run selected task"):
                    result=run_task(session,tid)
                    st.success("Task processed. Review the output below.")
                    st.text_area("Agent output",result,height=260)
            selected=st.selectbox("Inspect task", [t.id for t in tasks])
            t=session.get(AgentTask,selected)
            st.json({"input":t.input_payload,"output":t.output_summary,"error":t.error_message})
        else: st.info("Queue is empty.")
        logs=session.query(AgentLog).order_by(AgentLog.created_at.desc()).limit(100).all()
        st.subheader("Audit trail")
        if logs: st.dataframe([{"Time":x.created_at,"Agent":x.agent_name,"Action":x.action,"Status":x.status,"API cost":x.api_cost} for x in logs],use_container_width=True)
        else: st.info("No logs yet.")

    elif page == "Deliverables & Reports":
        st.title("Verified Deliverables & SEO Reports")
        clients=session.query(Client).all()
        if not clients: st.info("Create a client first.")
        else:
            client_id=st.selectbox("Client", [x.id for x in clients],format_func=lambda i:next(x.company_name for x in clients if x.id==i))
            with st.form("deliverable"):
                kind=st.selectbox("Deliverable type",["SEO Blog Post","Backlink","Technical SEO Fix","On-page Optimisation","Monthly Report","Other"])
                title=st.text_input("Title / referring domain")
                url=st.text_input("Live URL (if published)")
                metric=st.text_input("Metric / notes")
                status=st.selectbox("Status",["Planned","In Review","Approved","Published","Verified","Blocked"])
                save=st.form_submit_button("Add deliverable")
            if save:
                session.add(Deliverable(client_id=client_id,kind=kind,title=title,live_url=url,metric_value=metric,status=status));session.commit();st.success("Deliverable saved.")
            ds=session.query(Deliverable).filter_by(client_id=client_id).all()
            st.dataframe([{"Type":d.kind,"Title":d.title,"URL":d.live_url,"Metric":d.metric_value,"Status":d.status} for d in ds],use_container_width=True)
        st.caption("Live KPI charts populate after GSC/GA4 connectors are configured; manual records are clearly distinguished from verified external metrics.")

    elif page == "Billing & Plans":
        st.title("Billing & Subscription Plans")
        plans=session.query(Plan).all()
        st.subheader("Editable plan catalogue")
        for p in plans:
            with st.expander(f"{p.name} · {p.currency} {p.monthly_price}/month"):
                st.write(p.description)
                st.write(f"Articles: {p.article_quota} · Backlinks: {p.backlink_quota}")
        clients=session.query(Client).all()
        if clients:
            with st.form("billing"):
                cid=st.selectbox("Client", [x.id for x in clients],format_func=lambda i:next(x.company_name for x in clients if x.id==i))
                amount=st.number_input("Invoice amount",min_value=0.0)
                currency=st.selectbox("Currency",["EUR","USD","GBP"])
                due=st.date_input("Due date")
                create=st.form_submit_button("Create manual invoice record")
            if create:
                session.add(Invoice(client_id=cid,amount=amount,currency=currency,due_date=str(due),status="Draft"));session.commit();st.success("Invoice record created.")
            inv=session.query(Invoice).all()
            st.dataframe([{"ID":i.id,"Client":i.client.company_name if i.client else i.client_id,"Amount":f"{i.currency} {i.amount}","Due":i.due_date,"Status":i.status} for i in inv],use_container_width=True)
        st.warning("Stripe checkout, recurring subscriptions, webhooks and tax-compliant invoice issuance need Stripe credentials and business/tax configuration. This build stores manual invoice records; it does not charge cards.")

    elif page == "Client Portal Preview":
        st.title("Client Portal · Preview")
        clients=session.query(Client).all()
        if not clients: st.info("Create a client to preview the portal.")
        else:
            cid=st.selectbox("Preview client", [x.id for x in clients],format_func=lambda i:next(x.company_name for x in clients if x.id==i))
            client=session.get(Client,cid)
            st.subheader(client.company_name)
            st.write(f"Plan: {client.plan_tier} · Status: {client.status}")
            ds=session.query(Deliverable).filter_by(client_id=cid).all()
            done=sum(1 for d in ds if d.status in ["Published","Verified"])
            st.metric("Completed deliverables",done)
            st.dataframe([{"Deliverable":d.title,"Type":d.kind,"Status":d.status,"Link":d.live_url} for d in ds],use_container_width=True)
            st.caption("This is an owner-side preview, not yet a secure client login. Tenant-isolated client authentication must be enabled before exposing it publicly.")

    elif page == "Settings & Integrations":
        st.title("Settings & Integrations")
        st.write("Configure credentials in Streamlit Cloud → App → Settings → Secrets, or local .env. Never commit secrets to GitHub.")
        st.code("GEMINI_API_KEY = \"...\"\nDATABASE_URL = \"postgresql+psycopg://...\"\nSTRIPE_SECRET_KEY = \"sk_...\"\nSTRIPE_WEBHOOK_SECRET = \"whsec_...\"\nGOOGLE_CLIENT_ID = \"...\"\nGOOGLE_CLIENT_SECRET = \"...\"\nSERPAPI_API_KEY = \"...\"\nHUNTER_API_KEY = \"...\"\n")
        st.metric("Gemini configured", "Yes" if gemini_available() else "No")
        st.info("Maps/SERP, email, e-signature, GSC/GA4, CMS, Stripe and external orchestration are integration points. Each must be configured and tested with the provider before live automation.")
finally:
    session.close()
