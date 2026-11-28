# Product Requirements Document (PRD) v10.0
## BrandSynapse: Autonomous Ecosystem Matrix, Neuromorphic Intelligence & 3D Spatial Command Center

---

## 1. Document Control & Metadata

| Attribute | Specification |
| :--- | :--- |
| **Product Title** | BrandSynapse: Autonomous Brand Intelligence, Multi-Agent Swarm & Neuromorphic Platform |
| **Document Version** | 10.0.0-FLAGSHIP (Updated & Synchronized with Codebase) |
| **Document Status** | Implemented & Verified |
| **API Service** | `BrandSynapse Autonomous Ecosystem Matrix, Neuromorphic Intelligence & Planetary Dynamics API` (`backend/api/main.py`) |
| **Frontend** | **3D WebGL Spatial Command Center** (`frontend-3d/`, React 18 + TypeScript + Vite + Three.js) |
| **Target Runtime** | Hybrid-Cloud EKS (`k8s/`), Terraform (`terraform/`), FastAPI Microservices, Redis Streams / In-Memory Broker, ClickHouse Columnar DB, Prometheus & Grafana (`monitoring/`) |
| **Target Audience** | Product Leadership, AI/ML Engineers, Enterprise Architects, SRE/Platform Teams, Chief Customer Officers & C-Suite |

---

## 2. Executive Overview & Evolution

BrandSynapse transforms raw, multi-channel consumer feedback, spatial telemetry, and biometric signals into real-time, autonomous, and financially attributed business intelligence. Across ten architectural milestones, the platform evolved from batch NLP analytics into a full-stack **v10.0 Flagship Autonomous Ecosystem**:

```text
+---------------------------------------------------------------------------------------------------+
|                         BRANDSYNAPSE v10.0 FLAGSHIP PLATFORM EVOLUTION                            |
+---------------------------------------------------------------------------------------------------+
|  v1–v5 Core   | Real-Time Streaming, Hybrid Sentiment, ABSA, Topic Velocity, PII/GDPR, K8s/SRE    |
|  v6.0 Suite   | Digital Twin ("What-If"), Self-Healing CX, Revenue-at-Risk, Multimodal, Causal DAG|
|  v7.0 Swarm   | Synapse-Core + 6 Specialized Agents, Vector Episodic Memory, HITL Safety Gateway    |
|  v9.0 Frontier| Spatial XR Telemetry, Biometric Fusion, Post-Quantum Crypto, EU AI Act, GraphRAG  |
|  v10.0 Matrix | Neuromorphic SNN (<1ms), Self-Evolver, zk-SNARK Data Mesh, Planetary MCCI, 100k Swarm|
|  3D UI/UX     | Interactive Three.js WebGL 3D Matrix (Swarm, Globe, Causal DAG, SNN Lattice)        |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Core Platform Capabilities by Version

### 3.1 Foundation & Real-Time Streaming Core (v1.0 – v5.0)
* **Ingestion & Connectors (`backend/ingestion/`):** FastAPI ingestion gateway (`gateway.py`), token-bucket multi-tenant rate limiter (`rate_limiter.py`), and channel connectors (`twitter_stream.py`, `reddit_poller.py`, `webhook_handler.py`).
* **Streaming & Resilience (`backend/stream/`):** Asynchronous stream broker (`broker.py`) with automatic in-memory fallback when Redis is disabled, background `StreamConsumerWorker` (`consumer_worker.py`), and Dead Letter Queue (`dlq.py`) with CLI replay (`scripts/replay_dlq.py`).
* **NLP Intelligence Layer (`backend/nlp/`):**
  - Hybrid Sentiment Analysis (`hybrid_sentiment.py`, `sentiment.py` using VADER & TextBlob).
  - Multi-Industry Aspect-Based Sentiment Analysis (`absa.py`, `aspect_complaint.py`) supporting Retail, SaaS, and FinTech taxonomies.
  - Topic Modeling & Velocity (`topic_model.py`, `streaming_topics.py`, `topic_velocity.py` with $Z > 3.0\sigma$ spike detection).
  - Complaint Detection, Intent Classification, TF-IDF Keywords, Closed-Loop & GenAI Copilot (`genai_copilot.py`), and Competitor Benchmarking (`competitor_benchmarking.py`).
* **Privacy, Storage & SRE (`backend/storage/`, `backend/metrics/`):**
  - Sub-1.5ms PII Masking (`backend/nlp/pii_masking.py`), GDPR Article 17 hard-purge (`DELETE /purge-user`), and immutable SHA-256 audit log (`audit_log.py`, `GET /audit-trail`).
  - ClickHouse columnar storage (`clickhouse_client.py`, `scripts/init_clickhouse.sql`) and Redis sliding-window metrics cache (`redis_client.py`).
  - Prometheus exporter (`GET /metrics`), Kubernetes probes (`GET /healthz`), Grafana dashboards (`monitoring/grafana-dashboard.json`), and alert rules (`monitoring/prometheus-alerts.yaml`).

---

### 3.2 Disruptive Innovation Suite (v6.0)
Implemented in `backend/api/routes/v6_innovation.py` (prefixed `/api/v1`):
1. **Brand Digital Twin & "What-If" Simulation (`backend/simulation/digital_twin.py`):**
   - `POST /api/v1/simulation/what-if` — Simulates strategic, pricing, or operational changes across customer cohorts, returning `projected_metrics` (`sentiment_shift`, `projected_churn_rate_delta`, `risk_level`) and synthetic feedback samples.
2. **Autonomous "Self-Healing CX" Agents (`backend/resolution/autonomous_agent.py`):**
   - `POST /api/v1/resolution/evaluate` & `POST /api/v1/resolution/execute` — Evaluates operational complaints and executes tiered remediation with audit tracking.
3. **Revenue-at-Risk Financial Attribution (`backend/analytics/revenue_at_risk.py`):**
   - `GET /api/v1/analytics/revenue-at-risk` — Quantifies endangered recurring revenue:
     $$\text{Revenue at Risk (\$)} = \sum_{i \in C_{\text{neg}}} \text{ARR}_i \times P(\text{Churn} \mid S_i, U_i)$$
4. **Multimodal Emotion & Vision Intelligence (`backend/multimodal/pipeline.py`):**
   - `POST /api/v1/multimodal/analyze` — Fuses acoustic prosody (pitch variance, RMS dB, speech rate, distress score) and vision defect/OCR analysis with text sentiment.
5. **Competitive Vulnerability Radar (`backend/competitive/vulnerability_radar.py`):**
   - `GET /api/v1/competitive/radar` & `POST /api/v1/competitive/conquest-trigger` — Tracks sentiment divergence gaps ($\Delta S$) and triggers conquest playbooks when rivals stumble.
6. **Causal Root-Cause DAG & PR Crisis Simulator (`backend/causal/root_cause_graph.py`):**
   - `GET /api/v1/causal/dag` & `POST /api/v1/causal/crisis-brief` — Models cause-to-effect incident graphs and compiles executive PR crisis briefings.
7. **Geo-Spatial Heatmapping (`backend/geospatial/heatmapping.py`):**
   - `GET /api/v1/geospatial/heatmap` — Maps regional sentiment clusters and environmental/logistics correlations.

---

### 3.3 Autonomous Multi-Agent Swarm Framework (v7.0)
Implemented in `backend/agents/` and `backend/api/routes/v7_agents.py`:
* **Orchestrator (`orchestrator.py`) — Synapse-Core:** Coordinates 6 specialized operational agents:
  1. **Agent-Ingest:** Schema validation and sub-1.5ms PII masking.
  2. **Agent-NLP:** Hybrid sentiment, ABSA tagging, and topic velocity ($d\text{Topic}/dt$).
  3. **Agent-Finance:** CRM LTV lookup and Revenue-at-Risk computation.
  4. **Agent-CX:** Queries Vector Episodic Memory ($\ge 0.88$ cosine similarity) and enforces remediation policies.
  5. **Agent-Radar:** Competitor vulnerability sensing and conquest triggers.
  6. **Agent-Crisis:** Contagion ($R_0$) modeling and C-suite crisis brief drafting.
* **Deterministic HITL Safety Gateway (`hitl.py`):**
  $$\text{Action Execution} = \begin{cases} \text{Autonomous Execute}, & \text{if } \text{Amount} \le \$25.00 \text{ AND } \text{Confidence} \ge 0.90 \\ \text{HITL Approval Required}, & \text{if } \$25.00 < \text{Amount} \le \$250.00 \\ \text{Mandatory Human Escalation}, & \text{if } \text{Amount} > \$250.00 \text{ OR } \text{Urgency} = \text{"Critical"} \end{cases}$$
* **Vector Episodic Memory (`memory.py`) & Tool Registry (`tools.py`):**
  - Endpoints: `POST /api/v1/agents/swarm/execute`, `GET /api/v1/agents/swarm/status`, `GET /api/v1/agents/tools/list`, `POST /api/v1/agents/tools/call`, `GET /api/v1/agents/hitl/pending`, `POST /api/v1/agents/hitl/decision`, `POST /api/v1/agents/memory/query`.

---

### 3.4 Frontier Intelligence Layer (v9.0)
Implemented in `backend/core/v9_orchestrator.py` and `backend/api/routes/v9_frontier.py`:
* **Spatial XR Telemetry (`backend/spatial/telemetry_engine.py`):** `POST /api/v1/spatial/telemetry`, `GET /api/v1/spatial/heatmap` — Tracks 3D gaze, spatial audio, and object interactions (e.g., Apple Vision Pro showrooms).
* **Biometric Sensor Fusion (`backend/biometrics/sensor_fusion.py`):** `POST /api/v1/biometrics/process` — Fuses GSR, HRV, and thermal readings into cognitive load and emotional arousal signals.
* **Post-Quantum Cryptography (`backend/security/pqc.py`):** `POST /api/v1/security/pqc/tokenize`, `POST /api/v1/security/pqc/encrypt` — Kyber KEM & Dilithium-based quantum-resistant tokenization and vault encryption.
* **EU AI Act Governance (`backend/governance/eu_ai_act.py`):** `GET /api/v1/governance/compliance-status`, `GET /api/v1/governance/lineage/{model_id}`, `POST /api/v1/governance/audit/disparate-impact`, `GET /api/v1/governance/audit/ledger`.
* **GraphRAG Causal Reasoner (`backend/graph/causal_reasoner.py`):** `POST /api/v1/graph/causal-reasoning` & unified `POST /api/v1/v9/orchestrate`.

---

### 3.5 Autonomous Ecosystem & Neuromorphic Matrix (v10.0 Flagship)
Implemented in `backend/core/v10_orchestrator.py` and `backend/api/routes/v10_frontier.py`:
* **Neuromorphic SNN Inference (`backend/neuromorphic/snn_engine.py`):** `POST /api/v1/neuromorphic/infer` — Leaky Integrate-and-Fire (LIF) spiking neuron inference delivering sub-millisecond latency, spike counts, firing rate (Hz), and membrane potential trajectories.
* **Autonomous Self-Evolving Core (`backend/evolution/self_evolver.py`):** `POST /api/v1/evolution/evaluate-drift` — Detects F1 drift and autonomously evolves prompt templates with measurable F1 recovery.
* **Zero-Knowledge Data Mesh (`backend/zkp/zk_mesh.py`):** `POST /api/v1/zkp/prove`, `POST /api/v1/zkp/verify` — Groth16 zk-SNARK proof generation and verification confirming aggregate sentiment thresholds with zero raw data leakage.
* **Planetary Macroeconomic Correlator (`backend/planetary/macro_correlator.py`):** `GET /api/v1/planetary/macro-index`, `POST /api/v1/planetary/correlate` — Computes the Macro-Economic Consumer Correlation Index (MCCI), product sensitivities, and automated hedging recommendations.
* **100k Synthetic Consumer Swarms (`backend/synthetic_swarms/focus_group.py`):** `POST /api/v1/swarms/simulate-focus-group` — Simulates 100,000 synthetic consumer agents to forecast purchase intent, cohort sentiment, and strategic verdicts.
* **Unified v10 Orchestration:** `POST /api/v1/v10/orchestrate`.

---

## 4. 3D Spatial UI/UX Architecture (`frontend-3d/`)
* **Stack:** React 18, TypeScript, Vite (`vite.config.ts` proxying `/api`, `/healthz`, `/metrics` to FastAPI `:8000`), Three.js (`three` + `OrbitControls`), Lucide icons, and Obsidian Glassmorphism CSS (`src/index.css`).
* **Interactive 3D Stage (`src/components/ThreeCanvas.tsx`):**
  1. **Neural Swarm Core (`swarm`):** Central glowing Synapse-Core icosahedron, orbital gyro rings, 6 orbiting 3D agent nodes with curved data conduits, traveling pulse packets, and event-triggered particle bursts.
  2. **Planetary Pulse Globe (`globe`):** Wireframe Earth with atmospheric glow, orbital macro rings, and 3D geospatial sentiment beacons plotted from `/api/v1/geospatial/heatmap`.
  3. **Causal 3D Knowledge Graph (`causal`):** 3D layered root-cause DAG from `/api/v1/causal/dag` with impact-scaled nodes and directional particle flows.
  4. **Neuromorphic SNN Matrix (`neuromorphic`):** 4×4×3 3D LIF neuron lattice animated by live membrane trajectories from `/api/v1/neuromorphic/infer`.
* **HUD & UX Features:**
  - **Raycasting Tooltips:** Hovering or clicking any 3D node displays a floating glassmorphic telemetry card and allows camera/node focus.
  - **TopBar (`TopBar.tsx`):** Live API/WebSocket status indicators, 4-mode 3D scene dock, Orbit auto-rotate toggle, camera reset, and **Zen 3D** HUD hide/show toggle.
  - **CommandDrawer (`CommandDrawer.tsx`):** Mode-contextual controls for Swarm Live Dispatch (with scenario presets), Planetary MCCI hedging, Causal Revenue-at-Risk, SNN inference, and 100k Synthetic Focus Group simulation.
  - **TelemetryPanel (`TelemetryPanel.tsx`):** Live stream KPIs, clickable 3D agent roster, and 1-click HITL Approve/Reject safety gateway.

* **Executive PDF Reporting (`backend/reporting/pdf_report.py`):** Generates executive Brand Intelligence PDF briefings (`generate_pdf_report`) with ABSA summaries, macro metrics, and PII compliance audits.

---

## 5. System Architecture Topology

```text
+--------------------------------------------------------------------------------------+
|                        BRANDSYNAPSE v10.0 ENTERPRISE TOPOLOGY                        |
+--------------------------------------------------------------------------------------+
|  [3D UI]      frontend-3d (React + TypeScript + Three.js WebGL + Glass HUD :5173)    |
+--------------------------------------------------------------------------------------+
|  [API GW]     FastAPI (:8000) | REST (/api/v1/*) | WS (/api/v1/ws/live-feed)         |
|               Prometheus (/metrics) | K8s Probes (/healthz) | GDPR (/purge-user)     |
+--------------------------------------------------------------------------------------+
|  [V10 MATRIX] Neuromorphic SNN | Auto-Evolver | Groth16 ZKP | Planetary MCCI | 100k  |
|  [V9 FRONTIER]Spatial XR | Biometric Fusion | Kyber/Dilithium PQC | EU AI Act | Graph |
|  [V7 SWARM]   Synapse-Core | Ingest | NLP | Finance | CX | Radar | Crisis | HITL     |
|  [V6 SUITE]   Digital Twin | Self-Healing CX | RaR | Multimodal | Causal DAG | GIS   |
+--------------------------------------------------------------------------------------+
|  [INFRA]      Redis Streams / In-Memory Broker | ClickHouse | K8s | Terraform | CI/CD|
+--------------------------------------------------------------------------------------+
```

---

## 6. Verification & Automated Test Suites

All platform capabilities are covered by 9 automated verification suites in `tests/`:

| Test Suite | Coverage Scope |
| :--- | :--- |
| `tests/test_v10_frontier_matrix.py` | Neuromorphic SNN, Self-Evolver, zk-SNARK Data Mesh, Planetary MCCI, 100k Synthetic Swarm, v10 API |
| `tests/test_v9_frontier_intelligence.py` | Spatial XR telemetry, Biometric fusion, PQC Kyber/Dilithium, EU AI Act governance, GraphRAG, v9 API |
| `tests/test_v7_multi_agent_swarm.py` | Synapse-Core, 6 specialized agents, tool contracts, vector memory, HITL safety bounds, v7 API |
| `tests/test_v6_disruptive_innovation.py` | Digital Twin, Autonomous CX, Revenue-at-Risk, Multimodal, Competitive Radar, Causal DAG, Geo |
| `tests/test_v5_infra_observability.py` | Prometheus `/metrics`, `/healthz`, DLQ replay, Terraform & Kubernetes manifests |
| `tests/test_v4_ga_platform.py` | Rate limiting, multi-industry ABSA, topic velocity $Z > 3.0\sigma$, GenAI copilot, GDPR purge |
| `tests/test_streaming_architecture.py` | Async streaming pipeline, broker, and sliding-window cache |
| `tests/test_enterprise_pipeline.py` | Batch ingestion pipeline and PII redaction |
| `tests/test_pdf_report.py` | Executive PDF report generation |

---
*BrandSynapse v10.0-FLAGSHIP: Synchronized with codebase architecture, 3D WebGL frontend, and full API surface.*
