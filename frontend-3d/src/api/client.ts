// BrandSynapse v10.0 Flagship API Client

export interface SwarmExecuteRequest {
  event_id?: string;
  tenant_id?: string;
  customer_id?: string;
  order_id?: string;
  raw_text: string;
}

export interface AgentLogEntry {
  agent?: string;
  action?: string;
  detail?: string;
  latency_ms?: number;
  [key: string]: unknown;
}

export interface AgentStateResponse {
  event_id: string;
  tenant_id: string;
  customer_id: string;
  order_id: string;
  raw_text: string;
  cleaned_text: string;
  pii_redacted: boolean;
  sentiment_label: string;
  sentiment_score: number;
  sentiment_confidence: number;
  urgency_level: string;
  absa_tags: string[];
  topic_velocity: number;
  customer_ltv_usd: number;
  revenue_at_risk_usd: number;
  churn_probability: number;
  recommended_action: string;
  remediation_amount_usd: number;
  action_type: string;
  action_status: string;
  hitl_required: boolean;
  agent_logs: AgentLogEntry[];
  timestamp: string;
}

export interface HITLApprovalItem {
  approval_id: string;
  event_id: string;
  tenant_id: string;
  customer_id: string;
  order_id: string;
  complaint_type: string;
  action_type: string;
  amount_usd: number;
  urgency_level: string;
  confidence: number;
  status: string;
  slack_channel: string;
  created_at: string;
}

export interface SwarmStatusResponse {
  orchestrator_version: string;
  active_agents: string[];
  memory_stats: Record<string, unknown>;
  hitl_pending_count: number;
  total_events_processed: number;
}

export interface LiveMetricsResponse {
  total_events?: number;
  negative_percent?: number;
  complaint_percent?: number;
  critical_alerts?: number;
  [key: string]: unknown;
}

export interface CausalNode {
  id: string;
  label: string;
  type: string;
  impact_score: number;
}

export interface CausalEdge {
  source: string;
  target: string;
  weight: number;
  label: string;
}

export interface CausalGraphDAG {
  nodes: CausalNode[];
  edges: CausalEdge[];
  root_cause_summary?: string;
}

export interface NeuromorphicInferResponse {
  event_id: string;
  sentiment_label: string;
  polarity_score: number;
  confidence: number;
  neuromorphic_latency_ms: number;
  total_spikes_emitted: number;
  firing_rate_hz: number;
  membrane_trajectory: number[];
}

export interface SyntheticSwarmResponse {
  simulation_id: string;
  proposal_concept: string;
  total_agents_simulated: number;
  overall_sentiment_score: number;
  overall_purchase_intent_pct: number;
  real_world_correlation_confidence_pct: number;
  cohort_results: Array<Record<string, unknown>>;
  strategic_verdict: string;
  simulation_duration_ms: number;
}

export interface PlanetaryMacroResponse {
  tenant_id: string;
  mcci_index: number;
  macro_risk_level: string;
  correlation_breakdown: Record<string, number>;
  planetary_snapshot: Record<string, unknown>;
  product_sensitivities: Array<Record<string, unknown>>;
  recommended_hedging_action: string;
}

export interface RevenueAtRiskBreakdown {
  tenant_id: string;
  total_arr_at_risk: number;
  impacted_accounts_total: number;
  categories: Array<{
    complaint_category: string;
    impacted_accounts: number;
    total_arr_exposed: number;
    avg_churn_probability: number;
    net_revenue_at_risk: number;
  }>;
}

export interface SaaSWorkspace {
  tenant_id: string;
  name: string;
  tier: string;
  role: string;
  owner_email: string;
  events_used_month: number;
  active_seats: number;
}

export interface SaaSUsage {
  tenant_id: string;
  workspace_name: string;
  tier: string;
  plan_name: string;
  price_monthly_usd: number;
  events_used_month: number;
  monthly_event_quota: number;
  quota_utilization_pct: number;
  rpm_limit: number;
  active_seats: number;
  max_seats: number;
  features: string[];
}

export interface SaaSAPIKey {
  key_id: string;
  tenant_id: string;
  label: string;
  prefix: string;
  scopes: string[];
  created_at: number;
  revoked: boolean;
}

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...(options?.headers || {}),
    },
    ...options,
  });
  if (!res.ok) {
    const errText = await res.text().catch(() => res.statusText);
    throw new Error(`API ${res.status}: ${errText}`);
  }
  return res.json();
}

export const api = {
  getHealth: () => fetchJson<{ status: string; version: string }>('/healthz'),
  getLiveMetrics: (tenantId = 'default_tenant') =>
    fetchJson<LiveMetricsResponse>(`/api/v1/metrics/live?tenant_id=${encodeURIComponent(tenantId)}`),
  getRecentFeed: (limit = 15) =>
    fetchJson<Array<Record<string, unknown>>>(`/api/v1/metrics/recent-feed?limit=${limit}`),

  // v7.0 Swarm
  getSwarmStatus: () => fetchJson<SwarmStatusResponse>('/api/v1/agents/swarm/status'),
  executeSwarm: (payload: SwarmExecuteRequest) =>
    fetchJson<AgentStateResponse>('/api/v1/agents/swarm/execute', {
      method: 'POST',
      body: JSON.stringify({
        event_id: payload.event_id || `evt_${Date.now().toString(36)}`,
        tenant_id: payload.tenant_id || 'tenant_enterprise_01',
        customer_id: payload.customer_id || 'cust_vip_9042',
        order_id: payload.order_id || 'ord_88412',
        raw_text: payload.raw_text,
      }),
    }),
  getPendingHITL: () => fetchJson<HITLApprovalItem[]>('/api/v1/agents/hitl/pending'),
  submitHITLDecision: (approvalId: string, decision: 'APPROVE' | 'REJECT' | 'ESCALATE') =>
    fetchJson<{ approval_id: string; status: string; message: string }>('/api/v1/agents/hitl/decision', {
      method: 'POST',
      body: JSON.stringify({
        approval_id: approvalId,
        decision,
        decided_by: '3D_Command_Director',
        notes: `Executed from BrandSynapse 3D Matrix (${decision})`,
      }),
    }),

  // v6.0 Innovation
  getCausalDAG: () => fetchJson<CausalGraphDAG>('/api/v1/causal/dag'),
  getRevenueAtRisk: () => fetchJson<RevenueAtRiskBreakdown>('/api/v1/analytics/revenue-at-risk'),
  getGeoHeatmap: () => fetchJson<Record<string, unknown>>('/api/v1/geospatial/heatmap'),
  getCompetitiveRadar: () => fetchJson<Record<string, unknown>>('/api/v1/competitive/radar'),

  // v10.0 Frontier
  getPlanetaryMacro: () => fetchJson<PlanetaryMacroResponse>('/api/v1/planetary/macro-index'),
  inferNeuromorphic: (rawText: string) =>
    fetchJson<NeuromorphicInferResponse>('/api/v1/neuromorphic/infer', {
      method: 'POST',
      body: JSON.stringify({
        raw_text: rawText,
      }),
    }),
  simulateFocusGroup: (proposalConcept: string, sampleSize = 100000) =>
    fetchJson<SyntheticSwarmResponse>('/api/v1/swarms/simulate-focus-group', {
      method: 'POST',
      body: JSON.stringify({
        proposal_concept: proposalConcept,
        custom_sample_size: sampleSize,
      }),
    }),

  // SaaS Multi-Tenant Control Plane
  listWorkspaces: () => fetchJson<SaaSWorkspace[]>('/api/v1/saas/workspaces'),
  createWorkspace: (name: string, ownerEmail: string, tier = 'pro') =>
    fetchJson<SaaSWorkspace>('/api/v1/saas/workspaces', {
      method: 'POST',
      body: JSON.stringify({ name, owner_email: ownerEmail, tier }),
    }),
  getTenantUsage: (tenantId: string) =>
    fetchJson<SaaSUsage>(`/api/v1/saas/workspaces/${encodeURIComponent(tenantId)}/usage`),
  meterTenantEvent: (tenantId: string, count = 1) =>
    fetchJson<SaaSUsage>(`/api/v1/saas/workspaces/${encodeURIComponent(tenantId)}/meter?count=${count}`, {
      method: 'POST',
    }),
  upgradeTenantTier: (tenantId: string, tier: string) =>
    fetchJson<SaaSUsage>(`/api/v1/saas/workspaces/${encodeURIComponent(tenantId)}/upgrade`, {
      method: 'POST',
      body: JSON.stringify({ tier }),
    }),
  listApiKeys: (tenantId: string) =>
    fetchJson<SaaSAPIKey[]>(`/api/v1/saas/workspaces/${encodeURIComponent(tenantId)}/keys`),
  createApiKey: (tenantId: string, label: string) =>
    fetchJson<{ key: SaaSAPIKey; plaintext_secret: string }>(
      `/api/v1/saas/workspaces/${encodeURIComponent(tenantId)}/keys`,
      {
        method: 'POST',
        body: JSON.stringify({ label }),
      }
    ),
  revokeApiKey: (tenantId: string, keyId: string) =>
    fetchJson<{ status: string }>(
      `/api/v1/saas/workspaces/${encodeURIComponent(tenantId)}/keys/${encodeURIComponent(keyId)}`,
      { method: 'DELETE' }
    ),
};
