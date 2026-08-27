# 🎧 IT Helpdesk & Triage Agent

An autonomous, multi-team IT Helpdesk & Triage Agent built with **Google Agent Development Kit (ADK)**, **Vertex AI Agent Platform**, **Vertex AI Memory Bank**, **A2UI**, and the **A2A (Agent-to-Agent) protocol**.

---

## 🚀 Key Features

* **🏢 Multi-Team Automated Ticket Routing**:
  Automatically categorizes and routes tickets to specialized groups:
  * **Network Team**: Wi-Fi, VPN, Routers, DNS, IP allocation, Subnets.
  * **Application Team**: SSO, Email, SaaS tools, Databases, Access control.
  * **Electronics Team**: VoIP Desk Phones, CCTV IP Cameras, Monitors, Docking Stations.
* **📚 Dynamic Knowledge Base Resolution**:
  Queries a structured seed database (`app/knowledge_base_seed.json`) to instantly provide step-by-step self-service guides before escalating to human teams.
* **🧠 Persistent Memory Bank**:
  Uses **Vertex AI Memory Bank** (`8978260108697927680`) to store user preferences and ticket history across sessions.
* **🎛️ Interactive Web Triage Dashboard**:
  Features a responsive dark-mode dashboard with 4 interactive category cards, modal item views, and a right slide-out AI Assistant chat section.
* **🌍 Public Cloud Run Deployment**:
  FastAPI proxy deployed to Google Cloud Run, communicating securely with Agent Runtime over the A2A protocol.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│              Client Browser (Chat UI & Dashboard)        │
└────────────────────────────┬────────────────────────────┘
                             │  HTTPS / REST (/chat)
┌────────────────────────────▼────────────────────────────┐
│      FastAPI Cloud Run Proxy (frontend/main.py)         │
│     * ADC Authentication & Context Management           │
└────────────────────────────┬────────────────────────────┘
                             │  A2A Protocol (JSON-RPC)
┌────────────────────────────▼────────────────────────────┐
│     Vertex AI Agent Runtime (projects/206599893177)     │
│                     it-helpdesk-agent                   │
└──────┬──────────────────────┬──────────────────────┬────┘
       │                      │                      │
┌──────▼──────┐       ┌───────▼───────┐      ┌───────▼───────┐
│ Gemini 2.5  │       │ Knowledge Base│      │  Vertex AI    │
│   Model     │       │     Seed      │      │ Memory Bank   │
└─────────────┘       └───────────────┘      └───────────────┘
```

---

## 🔗 Live Deployments & Endpoints

| Resource | Link |
| --- | --- |
| 🌐 **Public Web Application** | [it-helpdesk-frontend.run.app](https://it-helpdesk-frontend-206599893177.us-east1.run.app) |
| 🪪 **Agent Card Endpoint (A2A)** | [Agent Card JSON](https://us-east1-aiplatform.googleapis.com/reasoningEngines/v1/projects/206599893177/locations/us-east1/reasoningEngines/9183173891743285248/api/a2a/app/.well-known/agent-card.json) |
| 📊 **Vertex AI Console** | [Agent Engine Console](https://console.cloud.google.com/vertex-ai/agents/agent-engines/locations/us-east1/agent-engines/9183173891743285248?project=qwiklabs-gcp-03-0a68f58b1b3a) |
| 📦 **GitHub Repository** | [NaweedAhmadi/buildwithgemini-it-helpdesk-agent](https://github.com/NaweedAhmadi/buildwithgemini-it-helpdesk-agent) |

---

## 📂 Project Structure

```
it-helpdesk-agent/
├── app/
│   ├── agent.py               # Core ADK agent, tools (KB search, ticket assignment), & memory callbacks
│   └── knowledge_base_seed.json # Structured seed data for Network, App, and Electronics categories
├── frontend/
│   ├── main.py                # FastAPI proxy server (A2A client + ADC authentication)
│   ├── requirements.txt       # Frontend dependencies (a2a-sdk, fastapi, uvicorn)
│   └── static/
│       └── index.html         # Interactive Triage Dashboard & A2UI card renderer
├── project_brief.md           # Project architecture & brief document
├── agents-cli-manifest.yaml   # Agent manifest configuration
└── pyproject.toml             # Python package dependencies & ADK version
```

---

## 🛠️ Local Development & Running

### 1. Launch Agent Playground
```bash
agents-cli playground
```
Opens the local ADK developer UI on port `8080`.

### 2. Run Local Frontend Proxy & Dashboard
```bash
cd frontend
pip install -r requirements.txt
export AGENT_ENGINE_RESOURCE_NAME="projects/206599893177/locations/us-east1/reasoningEngines/9183173891743285248"
export AGENT_DIRECTORY="app"
export PORT="8085"
python main.py
```
Open [http://127.0.0.1:8085](http://127.0.0.1:8085) in your browser.

---

## 🚀 Deployment Commands

### Deploy Agent to Vertex AI Agent Platform
```bash
agents-cli deploy --no-confirm-project
```

### Deploy Web UI to Google Cloud Run
```bash
gcloud run deploy it-helpdesk-frontend \
  --source=frontend \
  --region=us-east1 \
  --allow-unauthenticated \
  --set-env-vars AGENT_ENGINE_RESOURCE_NAME="projects/206599893177/locations/us-east1/reasoningEngines/9183173891743285248",AGENT_DIRECTORY="app"
```

---

## 📄 License & Attribution

Built with **Google ADK (Agent Development Kit)** for the *Build with Gemini* project track.
