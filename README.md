# AI SEO Agency Pro

A new owner-controlled SEO agency operations platform scaffold built with Streamlit, Python and SQLAlchemy. It includes a working owner dashboard, lead/client records, proposal drafts, plan catalogue, deliverables, manual invoice records, an eight-agent registry, a task queue, action logs and a client-portal preview.

## Important scope and truthfulness
This repository is a deployable foundation, not a finished hands-off autonomous agency. External data acquisition, live website edits, publishing, email outreach, e-signatures, Stripe subscriptions/webhooks, GSC/GA4 OAuth, client-isolated login and production orchestration require provider credentials, implementation and end-to-end testing. The UI labels these as integration points; it does not pretend they are active.

## Run locally
1. Install Python 3.11+.
2. Create and activate a virtual environment.
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`; set a strong `OWNER_PASSWORD` and optional `GEMINI_API_KEY`.
5. `streamlit run streamlit_app.py`

First run creates the database and default plan catalogue. The owner user is created on first startup only when `OWNER_PASSWORD` is configured. If no owner exists, set it and restart.

## Deploy to Streamlit Community Cloud
1. Upload/extract this project into a new GitHub repository.
2. In Streamlit Community Cloud, create an app from that repository and set the main file to `streamlit_app.py`.
3. Add secrets in App → Settings → Secrets. Use `.streamlit/secrets.toml.example` as a template. Never commit actual secrets.
4. For persistent multi-user production data, configure a managed PostgreSQL database and set `DATABASE_URL` to its SQLAlchemy URL. Streamlit local filesystem SQLite may not be durable across redeploys/restarts.
5. Restart the app after changing secrets.

## Included modules
- Stage 1: manual lead capture and queued AI SEO opportunity assessment
- Stage 2: editable proposal draft generator
- Stage 3: client workspace records and onboarding status
- Stage 4: eight role-based agents and agency ops placeholders
- Central task queue and immutable-style activity records
- Owner dashboard, deliverables, plan catalogue, invoice records and client portal preview

## Integrations to implement and test before production
- Maps/SERP: choose a provider such as SerpApi/Outscraper and comply with terms, rate limits and privacy laws.
- Email: Gmail API or transactional email provider; implement opt-in, unsubscribe and deliverability safeguards.
- E-sign: DocuSign/PandaDoc or another provider; confirm jurisdictional requirements.
- Payments: Stripe Checkout, Billing Portal, webhook signature verification, retries, cancellation and tax configuration.
- Analytics: GSC and GA4 OAuth per client; token encryption and tenant separation.
- CMS: WordPress/Shopify/Webflow adapters with least-privilege tokens, backups and preview/approval.
- Orchestration: current queue is database-backed and manually triggered. Add n8n/LangGraph/Temporal workers only after defining retries, idempotency, rate limits and observability.
- Vector database: not required for this first deployable foundation; add only for a defined retrieval use case.

## Security checklist before inviting clients
- Replace default credentials; use a unique long password.
- Use managed PostgreSQL, TLS and backups.
- Encrypt OAuth/API credentials at rest and restrict access.
- Add tenant-scoped client authentication and authorization (portal preview is owner-only).
- Add CSRF/session hardening, audit retention and privacy/consent processes.
- Require owner approval for publishing, technical changes, outreach, pricing and payments.
- Configure logging without storing secrets or unnecessary personal data.
