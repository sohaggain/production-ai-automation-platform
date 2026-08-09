# LinkedIn Project Description

🚀 Just shipped my capstone project: a Production AI Automation Platform.

**The problem**: businesses juggling leads, CRM updates, and reporting across
disconnected tools lose time to manual work — and when AI agents enter the
picture, there's often no audit trail or approval step before the AI writes
to a live CRM or sends a customer message.

**What I built**: a multi-agent orchestration platform (FastAPI + Celery,
LangGraph-compatible state design) that runs Research → CRM → Reporting
agents, but stages every external write and requires explicit human approval
before it executes — combined with a RAG knowledge base (PostgreSQL/pgvector)
for citation-grounded answers, and an MCP client/server layer for
interoperability with other AI tools.

Stack: Python, FastAPI, Anthropic Claude, PostgreSQL + pgvector, Redis,
Celery, Docker, GitHub Actions, MCP.

Full write-up, architecture diagrams, and code: [YOUR_GITHUB_URL]
Live demo: not yet publicly deployed — deployment write-up coming soon.

#AIAutomation #AIAgents #MCP #RAG #FastAPI #SoftwareEngineering
