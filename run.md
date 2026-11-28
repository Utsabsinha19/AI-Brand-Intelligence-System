# How to Launch and Test BrandSynapse (v7.0 Autonomous Swarm Edition)

BrandSynapse v7.0 is an enterprise-grade AI consumer intelligence platform featuring an **Autonomous Multi-Agent Swarm** directed by **Synapse-Core**:
1. **Synapse-Core Master Orchestrator:** Coordinates 6 specialized operational agents through an event-driven state graph.
2. **Agent-Ingest:** Streams feedback, validates schemas, and executes sub-1.5ms regex/NER PII masking.
3. **Agent-NLP:** Executes sub-50ms hybrid sentiment analysis, ABSA extraction, and topic velocity ($d\text{Topic}/dt$).
4. **Agent-Finance:** Evaluates CRM LTV and computes Direct Revenue-at-Risk ($RaR = \text{ARR} \times P(\text{Churn})$).
5. **Agent-CX:** Queries Vector Episodic Memory ($\ge 0.88$ Cosine Similarity) and enforces deterministic HITL safety boundaries ($\le \$25$ Auto, $\$25–\$250$ HITL, $> \$250$ Escalation).
6. **Agent-Radar:** Senses competitor vulnerabilities and auto-dispatches conquest ad campaigns with Slack battlecards.
7. **Agent-Crisis:** Models contagion trajectories ($R_0$) and drafts C-suite crisis briefs with press releases.

---

### Option A: 3D WebGL Spatial Command Center (React + Three.js)

Launch the interactive 3D frontend (proxies `/api`, `/healthz`, and `/metrics` to FastAPI `:8000`):

```bash
cd frontend-3d
npm install
npm run dev
```

Open `http://localhost:5173/` to explore:
1. **🤖 Neural Swarm Core (v7.0):** 3D Synapse-Core with 6 orbiting agents, live event pulse bursts, and HITL Approval Gateway.
2. **🌍 Planetary Pulse Globe (v6.0 / v10.0):** 3D Earth with geospatial sentiment beacons and MCCI macroeconomic correlations.
3. **🔗 Causal 3D Knowledge Graph (v9.0):** Interactive 3D root-cause DAG and Revenue-at-Risk exposure.
4. **🧠 Neuromorphic SNN Matrix (v10.0):** 3D LIF spiking neural lattice and 100k synthetic consumer swarm simulator.

---

### Option B: Run the FastAPI Microservice Gateway

Start the asynchronous API server:

```bash
.\.venv\Scripts\python.exe -m uvicorn backend.api.main:app --port 8000
```

- **Interactive API Documentation (Swagger)**: `http://localhost:8000/docs`
- **Swarm Event Execution**: `POST /api/v1/agents/swarm/execute`
- **Swarm Tool Call**: `POST /api/v1/agents/tools/call`
- **Swarm Tool List**: `GET /api/v1/agents/tools/list`
- **HITL Pending Approvals**: `GET /api/v1/agents/hitl/pending`
- **HITL Decision Submission**: `POST /api/v1/agents/hitl/decision`
- **Vector Episodic Memory Query**: `POST /api/v1/agents/memory/query`
- **Swarm Status & Roster**: `GET /api/v1/agents/swarm/status`
- **What-If Simulation**: `POST /api/v1/simulation/what-if`
- **Revenue-at-Risk Attribution**: `GET /api/v1/analytics/revenue-at-risk`
- **Multimodal Intelligence**: `POST /api/v1/multimodal/analyze`
- **Competitive Radar Status**: `GET /api/v1/competitive/radar`
- **Causal DAG Structure**: `GET /api/v1/causal/dag`
- **Prometheus Telemetry**: `GET /metrics`
- **Kubernetes Healthz**: `GET /healthz`

---

### Option C: SRE Runbook - Dead Letter Queue (DLQ) Automated Replay

```bash
# Preview quarantined messages in dry-run mode
.\.venv\Scripts\python.exe -m scripts.replay_dlq --stream stream:dlq.clickhouse --dry-run

# Replay quarantined messages back to primary stream and purge buffer
.\.venv\Scripts\python.exe -m scripts.replay_dlq --stream stream:dlq.clickhouse --limit 100
```

---

### Option D: Run Automated Platform Verification Suites

Run the full automated test suite:

```bash
# 1. Run v7.0 Autonomous Multi-Agent Swarm Suite
.\.venv\Scripts\python.exe tests/test_v7_multi_agent_swarm.py

# 2. Run v6.0 Next-Gen Disruptive Innovation Suite
.\.venv\Scripts\python.exe tests/test_v6_disruptive_innovation.py

# 3. Run v5.0 Infrastructure & Observability Suite
.\.venv\Scripts\python.exe tests/test_v5_infra_observability.py

# 4. Run v4.0 GA Commercial Launch Verification Suite
.\.venv\Scripts\python.exe tests/test_v4_ga_platform.py

# 5. Run Real-Time Streaming Architecture & Sub-5ms Latency Suite
.\.venv\Scripts\python.exe tests/test_streaming_architecture.py

# 6. Run Enterprise Batch Ingestion & PII Masking Suite
.\.venv\Scripts\python.exe tests/test_enterprise_pipeline.py

# 7. Run Executive PDF Briefing Generation Test
.\.venv\Scripts\python.exe tests/test_pdf_report.py
```
