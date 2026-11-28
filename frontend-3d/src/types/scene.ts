export type SceneMode = 'swarm' | 'globe' | 'causal' | 'neuromorphic';

export interface NodeTooltipInfo {
  id: string;
  title: string;
  subtitle: string;
  metricLabel?: string;
  metricValue?: string;
  color: string;
  x: number;
  y: number;
}

export const SWARM_AGENTS = [
  {
    id: 'Agent-Ingest',
    title: 'Agent-Ingest',
    subtitle: 'Schema Validation & Sub-1.5ms PII Masking',
    color: '#22d3ee',
    metricLabel: 'PII Latency',
    metricValue: '1.1 ms',
  },
  {
    id: 'Agent-NLP',
    title: 'Agent-NLP',
    subtitle: 'Hybrid Sentiment, ABSA & Topic Velocity',
    color: '#818cf8',
    metricLabel: 'Inference',
    metricValue: '38 ms',
  },
  {
    id: 'Agent-Finance',
    title: 'Agent-Finance',
    subtitle: 'CRM LTV & Revenue-at-Risk (RaR)',
    color: '#34d399',
    metricLabel: 'RaR Model',
    metricValue: 'ARR × P(Churn)',
  },
  {
    id: 'Agent-CX',
    title: 'Agent-CX',
    subtitle: 'Episodic Memory & HITL Safety Bounds',
    color: '#fbbf24',
    metricLabel: 'Cosine Gate',
    metricValue: '≥ 0.88',
  },
  {
    id: 'Agent-Radar',
    title: 'Agent-Radar',
    subtitle: 'Competitor Vulnerability & Conquest Ads',
    color: '#a855f7',
    metricLabel: 'Scan Cadence',
    metricValue: 'Real-Time',
  },
  {
    id: 'Agent-Crisis',
    title: 'Agent-Crisis',
    subtitle: 'Contagion R0 Modeling & C-Suite Briefs',
    color: '#fb7185',
    metricLabel: 'Contagion R0',
    metricValue: 'Active Guard',
  },
];
