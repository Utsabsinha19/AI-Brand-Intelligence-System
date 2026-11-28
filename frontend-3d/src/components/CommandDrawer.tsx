import React, { useState } from 'react';
import {
  AlertTriangle,
  BrainCircuit,
  CheckCircle2,
  Cpu,
  DollarSign,
  Globe2,
  Send,
  ShieldCheck,
  Sparkles,
  Users,
  Zap,
} from 'lucide-react';
import {
  AgentStateResponse,
  CausalGraphDAG,
  NeuromorphicInferResponse,
  PlanetaryMacroResponse,
  RevenueAtRiskBreakdown,
  SyntheticSwarmResponse,
} from '../api/client';
import { SceneMode } from '../types/scene';

interface CommandDrawerProps {
  mode: SceneMode;
  swarmResult: AgentStateResponse | null;
  swarmLoading: boolean;
  onDispatchSwarm: (text: string) => void;
  macroData: PlanetaryMacroResponse | null;
  causalData: CausalGraphDAG | null;
  rarData: RevenueAtRiskBreakdown | null;
  snnData: NeuromorphicInferResponse | null;
  snnLoading: boolean;
  onRunSNN: (text: string) => void;
  focusGroupData: SyntheticSwarmResponse | null;
  focusLoading: boolean;
  onRunFocusGroup: (concept: string) => void;
}

const PRESETS = [
  {
    label: 'VIP Damaged Order',
    text: 'VIP Enterprise Order #88412 arrived completely shattered and support disconnected my call. Canceling $4,200/yr contract unless fixed today!',
  },
  {
    label: 'Competitor Outage',
    text: 'Competitor X checkout is down 40% across Europe right now — customers are flooding social asking for instant migration!',
  },
  {
    label: 'Spatial UX Praise',
    text: 'The new 3D spatial showroom experience is phenomenal! Checkout took 8 seconds and delivery arrived early.',
  },
];

export const CommandDrawer: React.FC<CommandDrawerProps> = ({
  mode,
  swarmResult,
  swarmLoading,
  onDispatchSwarm,
  macroData,
  causalData,
  rarData,
  snnData,
  snnLoading,
  onRunSNN,
  focusGroupData,
  focusLoading,
  onRunFocusGroup,
}) => {
  const [inputText, setInputText] = useState(PRESETS[0].text);
  const [snnText, setSnnText] = useState(
    'Port congestion in Long Beach causing 72h fulfillment delays for flagship SKU.'
  );
  const [proposalText, setProposalText] = useState(
    'Launch $15/mo AI Spatial Concierge with guaranteed 24h replacement SLA.'
  );

  return (
    <aside
      className="glass-panel-strong hud-interactive"
      style={{
        width: 370,
        maxHeight: 'calc(100vh - 150px)',
        overflowY: 'auto',
        borderRadius: 16,
        padding: 16,
        display: 'flex',
        flexDirection: 'column',
        gap: 14,
      }}
    >
      {/* SWARM MODE */}
      {mode === 'swarm' && (
        <>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <Zap size={16} color="#22d3ee" />
              <span className="font-display" style={{ fontWeight: 600, fontSize: 14 }}>
                Swarm Live Dispatcher
              </span>
            </div>
            <span className="pill-badge" style={{ background: 'rgba(34,211,238,0.12)', color: '#22d3ee' }}>
              Synapse-Core
            </span>
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {PRESETS.map((p) => (
              <button
                key={p.label}
                className="btn-ghost"
                style={{ fontSize: 11, padding: '4px 9px' }}
                onClick={() => setInputText(p.text)}
              >
                {p.label}
              </button>
            ))}
          </div>

          <textarea
            className="input-glass"
            rows={3}
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="Enter live customer signal, review, or crisis event..."
            style={{ resize: 'vertical' }}
          />

          <button
            className="btn-primary"
            disabled={swarmLoading || !inputText.trim()}
            onClick={() => onDispatchSwarm(inputText)}
          >
            <Send size={14} />
            {swarmLoading ? 'Orchestrating 6 Agents...' : 'Dispatch to 3D Swarm'}
          </button>

          {swarmResult && (
            <div
              style={{
                borderTop: '1px solid rgba(148,163,184,0.14)',
                paddingTop: 12,
                display: 'flex',
                flexDirection: 'column',
                gap: 10,
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <span style={{ fontSize: 11.5, color: '#94a3b8' }}>Swarm Verdict</span>
                <span
                  className="pill-badge"
                  style={{
                    background:
                      swarmResult.sentiment_label === 'Negative'
                        ? 'rgba(251,113,133,0.16)'
                        : swarmResult.sentiment_label === 'Positive'
                        ? 'rgba(52,211,153,0.16)'
                        : 'rgba(34,211,238,0.16)',
                    color:
                      swarmResult.sentiment_label === 'Negative'
                        ? '#fb7185'
                        : swarmResult.sentiment_label === 'Positive'
                        ? '#34d399'
                        : '#22d3ee',
                  }}
                >
                  {swarmResult.sentiment_label} ({swarmResult.sentiment_score.toFixed(2)})
                </span>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
                <div
                  style={{
                    background: 'rgba(255,255,255,0.03)',
                    borderRadius: 10,
                    padding: '9px 10px',
                    border: '1px solid rgba(255,255,255,0.06)',
                  }}
                >
                  <div style={{ fontSize: 10.5, color: '#64748b' }}>Revenue at Risk</div>
                  <div className="font-mono" style={{ fontSize: 15, fontWeight: 700, color: '#fbbf24', marginTop: 2 }}>
                    ${swarmResult.revenue_at_risk_usd.toFixed(2)}
                  </div>
                </div>
                <div
                  style={{
                    background: 'rgba(255,255,255,0.03)',
                    borderRadius: 10,
                    padding: '9px 10px',
                    border: '1px solid rgba(255,255,255,0.06)',
                  }}
                >
                  <div style={{ fontSize: 10.5, color: '#64748b' }}>Churn Prob.</div>
                  <div className="font-mono" style={{ fontSize: 15, fontWeight: 700, color: '#fb7185', marginTop: 2 }}>
                    {(swarmResult.churn_probability * 100).toFixed(1)}%
                  </div>
                </div>
              </div>

              <div
                style={{
                  background: 'rgba(34,211,238,0.06)',
                  border: '1px solid rgba(34,211,238,0.2)',
                  borderRadius: 10,
                  padding: 10,
                  fontSize: 12,
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: '#22d3ee', fontWeight: 600, marginBottom: 4 }}>
                  <ShieldCheck size={13} />
                  {swarmResult.action_status} • {swarmResult.action_type}
                </div>
                <div style={{ color: '#cbd5e1', lineHeight: 1.45 }}>
                  {swarmResult.recommended_action || 'Autonomous triage complete.'}
                </div>
              </div>

              {swarmResult.agent_logs?.length > 0 && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 5 }}>
                  <div style={{ fontSize: 11, color: '#64748b', fontWeight: 600 }}>EXECUTION TRACE</div>
                  {swarmResult.agent_logs.slice(0, 5).map((log, i) => (
                    <div
                      key={i}
                      className="font-mono"
                      style={{
                        fontSize: 10.5,
                        color: '#94a3b8',
                        background: 'rgba(0,0,0,0.3)',
                        padding: '5px 8px',
                        borderRadius: 6,
                        display: 'flex',
                        justifyContent: 'space-between',
                        gap: 8,
                      }}
                    >
                      <span style={{ color: '#818cf8' }}>{String(log.agent || `Step ${i + 1}`)}</span>
                      <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {String(log.action || log.detail || 'Executed')}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </>
      )}

      {/* PLANETARY GLOBE MODE */}
      {mode === 'globe' && (
        <>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <Globe2 size={16} color="#22d3ee" />
              <span className="font-display" style={{ fontWeight: 600, fontSize: 14 }}>
                Planetary Macro Pulse
              </span>
            </div>
            <span className="pill-badge" style={{ background: 'rgba(168,85,247,0.16)', color: '#c084fc' }}>
              MCCI Live
            </span>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
            <div style={{ background: 'rgba(255,255,255,0.03)', borderRadius: 10, padding: 10 }}>
              <div style={{ fontSize: 10.5, color: '#64748b' }}>MCCI Index</div>
              <div className="font-mono" style={{ fontSize: 18, fontWeight: 700, color: '#22d3ee', marginTop: 2 }}>
                {macroData ? macroData.mcci_index.toFixed(2) : '0.74'}
              </div>
            </div>
            <div style={{ background: 'rgba(255,255,255,0.03)', borderRadius: 10, padding: 10 }}>
              <div style={{ fontSize: 10.5, color: '#64748b' }}>Macro Risk</div>
              <div className="font-mono" style={{ fontSize: 14, fontWeight: 700, color: '#fbbf24', marginTop: 4 }}>
                {macroData?.macro_risk_level || 'MODERATE'}
              </div>
            </div>
          </div>

          {macroData?.correlation_breakdown && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
              <div style={{ fontSize: 11, color: '#64748b', fontWeight: 600 }}>MACRO CORRELATIONS</div>
              {Object.entries(macroData.correlation_breakdown).map(([k, v]) => (
                <div key={k} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12 }}>
                  <span style={{ color: '#94a3b8' }}>{k.replace(/_/g, ' ')}</span>
                  <span className="font-mono" style={{ color: '#e2e8f0' }}>
                    {(Number(v) * 100).toFixed(1)}%
                  </span>
                </div>
              ))}
            </div>
          )}

          <div
            style={{
              background: 'rgba(168,85,247,0.08)',
              border: '1px solid rgba(168,85,247,0.25)',
              borderRadius: 10,
              padding: 10,
              fontSize: 12,
              color: '#e2e8f0',
              lineHeight: 1.45,
            }}
          >
            <div style={{ fontWeight: 600, color: '#c084fc', marginBottom: 4 }}>Hedging Strategy</div>
            {macroData?.recommended_hedging_action ||
              'Rotate inventory buffers toward APAC/EMEA hubs; hover 3D globe beacons to inspect regional sentiment.'}
          </div>
        </>
      )}

      {/* CAUSAL 3D DAG MODE */}
      {mode === 'causal' && (
        <>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <DollarSign size={16} color="#fbbf24" />
              <span className="font-display" style={{ fontWeight: 600, fontSize: 14 }}>
                Causal Revenue-at-Risk
              </span>
            </div>
            <span className="pill-badge" style={{ background: 'rgba(251,113,133,0.16)', color: '#fb7185' }}>
              Root-Cause DAG
            </span>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
            <div style={{ background: 'rgba(255,255,255,0.03)', borderRadius: 10, padding: 10 }}>
              <div style={{ fontSize: 10.5, color: '#64748b' }}>Total Exposure</div>
              <div className="font-mono" style={{ fontSize: 17, fontWeight: 700, color: '#fb7185', marginTop: 2 }}>
                ${rarData ? rarData.total_arr_at_risk.toLocaleString() : '142,800'}
              </div>
            </div>
            <div style={{ background: 'rgba(255,255,255,0.03)', borderRadius: 10, padding: 10 }}>
              <div style={{ fontSize: 10.5, color: '#64748b' }}>At-Risk Accounts</div>
              <div className="font-mono" style={{ fontSize: 17, fontWeight: 700, color: '#fbbf24', marginTop: 2 }}>
                {rarData?.impacted_accounts_total ?? 18}
              </div>
            </div>
          </div>

          <div
            style={{
              background: 'rgba(251,191,36,0.07)',
              border: '1px solid rgba(251,191,36,0.22)',
              borderRadius: 10,
              padding: 10,
              fontSize: 12,
              color: '#cbd5e1',
              lineHeight: 1.45,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: '#fbbf24', fontWeight: 600, marginBottom: 4 }}>
              <AlertTriangle size={13} />
              Causal Root-Cause Path
            </div>
            {causalData?.root_cause_summary ||
              'Inspecting 3D causal pathways linking upstream operational friction to downstream churn.'}
          </div>
        </>
      )}

      {/* NEUROMORPHIC SNN & SYNTHETIC SWARM MODE */}
      {mode === 'neuromorphic' && (
        <>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <Cpu size={16} color="#a855f7" />
              <span className="font-display" style={{ fontWeight: 600, fontSize: 14 }}>
                Neuromorphic SNN & Swarm
              </span>
            </div>
            <span className="pill-badge" style={{ background: 'rgba(168,85,247,0.16)', color: '#c084fc' }}>
              &lt;1ms Spike
            </span>
          </div>

          <input
            className="input-glass"
            value={snnText}
            onChange={(e) => setSnnText(e.target.value)}
            placeholder="Signal for LIF spiking neuron inference..."
          />
          <button
            className="btn-primary"
            disabled={snnLoading}
            onClick={() => onRunSNN(snnText)}
          >
            <BrainCircuit size={14} />
            {snnLoading ? 'Firing Spikes...' : 'Fire Neuromorphic SNN'}
          </button>

          {snnData && (
            <div
              style={{
                background: 'rgba(168,85,247,0.08)',
                border: '1px solid rgba(168,85,247,0.25)',
                borderRadius: 10,
                padding: 10,
                fontSize: 12,
                display: 'grid',
                gridTemplateColumns: '1fr 1fr',
                gap: 8,
              }}
            >
              <div>
                <div style={{ fontSize: 10.5, color: '#94a3b8' }}>Latency</div>
                <div className="font-mono" style={{ color: '#34d399', fontWeight: 700 }}>
                  {snnData.neuromorphic_latency_ms.toFixed(3)} ms
                </div>
              </div>
              <div>
                <div style={{ fontSize: 10.5, color: '#94a3b8' }}>Spikes / Rate</div>
                <div className="font-mono" style={{ color: '#22d3ee', fontWeight: 700 }}>
                  {snnData.total_spikes_emitted} ({snnData.firing_rate_hz.toFixed(1)} Hz)
                </div>
              </div>
            </div>
          )}

          <div style={{ borderTop: '1px solid rgba(148,163,184,0.14)', paddingTop: 10, display: 'flex', flexDirection: 'column', gap: 8 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12.5, fontWeight: 600 }}>
              <Users size={14} color="#22d3ee" />
              100k Synthetic Focus Group
            </div>
            <input
              className="input-glass"
              value={proposalText}
              onChange={(e) => setProposalText(e.target.value)}
            />
            <button
              className="btn-ghost"
              style={{ justifyContent: 'center', borderColor: 'rgba(34,211,238,0.35)', color: '#22d3ee' }}
              disabled={focusLoading}
              onClick={() => onRunFocusGroup(proposalText)}
            >
              <Sparkles size={13} />
              {focusLoading ? 'Simulating 100,000 Agents...' : 'Simulate 100k Consumer Swarm'}
            </button>

            {focusGroupData && (
              <div
                style={{
                  background: 'rgba(34,211,238,0.06)',
                  border: '1px solid rgba(34,211,238,0.2)',
                  borderRadius: 10,
                  padding: 10,
                  fontSize: 12,
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                  <span style={{ color: '#94a3b8' }}>Purchase Intent</span>
                  <span className="font-mono" style={{ color: '#34d399', fontWeight: 700 }}>
                    {focusGroupData.overall_purchase_intent_pct.toFixed(1)}%
                  </span>
                </div>
                <div style={{ color: '#cbd5e1', fontSize: 11.5, lineHeight: 1.4 }}>
                  <CheckCircle2 size={12} style={{ display: 'inline', marginRight: 5, color: '#22d3ee' }} />
                  {focusGroupData.strategic_verdict}
                </div>
              </div>
            )}
          </div>
        </>
      )}
    </aside>
  );
};
