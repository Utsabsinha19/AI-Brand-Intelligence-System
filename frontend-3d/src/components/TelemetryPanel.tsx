import React from 'react';
import { Check, ShieldAlert, TrendingUp, Users, X } from 'lucide-react';
import { HITLApprovalItem, LiveMetricsResponse, SwarmStatusResponse } from '../api/client';
import { SWARM_AGENTS } from '../types/scene';

interface TelemetryPanelProps {
  metrics: LiveMetricsResponse | null;
  swarmStatus: SwarmStatusResponse | null;
  hitlQueue: HITLApprovalItem[];
  onHITLDecision: (id: string, decision: 'APPROVE' | 'REJECT' | 'ESCALATE') => void;
  selectedNodeId: string | null;
  onSelectNode: (id: string | null) => void;
}

export const TelemetryPanel: React.FC<TelemetryPanelProps> = ({
  metrics,
  swarmStatus,
  hitlQueue,
  onHITLDecision,
  selectedNodeId,
  onSelectNode,
}) => {
  return (
    <aside
      className="glass-panel-strong hud-interactive"
      style={{
        width: 340,
        maxHeight: 'calc(100vh - 150px)',
        overflowY: 'auto',
        borderRadius: 16,
        padding: 16,
        display: 'flex',
        flexDirection: 'column',
        gap: 14,
      }}
    >
      {/* Live Telemetry KPIs */}
      <div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
          <span className="font-display" style={{ fontSize: 13.5, fontWeight: 600, display: 'flex', alignItems: 'center', gap: 6 }}>
            <TrendingUp size={15} color="#22d3ee" />
            Live Stream Telemetry
          </span>
          <span className="font-mono" style={{ fontSize: 10.5, color: '#64748b' }}>
            {swarmStatus?.orchestrator_version || '7.0.0-SWARM'}
          </span>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 7 }}>
          <div style={{ background: 'rgba(255,255,255,0.03)', borderRadius: 10, padding: '8px 9px' }}>
            <div style={{ fontSize: 10, color: '#64748b' }}>Events</div>
            <div className="font-mono" style={{ fontSize: 14, fontWeight: 700, color: '#f8fafc', marginTop: 2 }}>
              {swarmStatus?.total_events_processed ?? metrics?.total_events ?? 0}
            </div>
          </div>
          <div style={{ background: 'rgba(255,255,255,0.03)', borderRadius: 10, padding: '8px 9px' }}>
            <div style={{ fontSize: 10, color: '#64748b' }}>Neg %</div>
            <div className="font-mono" style={{ fontSize: 14, fontWeight: 700, color: '#fb7185', marginTop: 2 }}>
              {Number(metrics?.negative_percent ?? 0).toFixed(1)}%
            </div>
          </div>
          <div style={{ background: 'rgba(255,255,255,0.03)', borderRadius: 10, padding: '8px 9px' }}>
            <div style={{ fontSize: 10, color: '#64748b' }}>HITL Queue</div>
            <div className="font-mono" style={{ fontSize: 14, fontWeight: 700, color: '#fbbf24', marginTop: 2 }}>
              {hitlQueue.length}
            </div>
          </div>
        </div>
      </div>

      {/* 3D Agent Roster */}
      <div style={{ borderTop: '1px solid rgba(148,163,184,0.12)', paddingTop: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12.5, fontWeight: 600, marginBottom: 8 }}>
          <Users size={14} color="#818cf8" />
          3D Swarm Roster (Click to Focus)
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 6 }}>
          {SWARM_AGENTS.map((a) => {
            const active = selectedNodeId === a.id;
            return (
              <button
                key={a.id}
                onClick={() => onSelectNode(active ? null : a.id)}
                style={{
                  textAlign: 'left',
                  padding: '7px 9px',
                  borderRadius: 9,
                  background: active ? 'rgba(34,211,238,0.12)' : 'rgba(255,255,255,0.03)',
                  border: active ? `1px solid ${a.color}` : '1px solid rgba(255,255,255,0.06)',
                  cursor: 'pointer',
                  transition: 'all 0.15s ease',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  <span style={{ width: 7, height: 7, borderRadius: '50%', background: a.color }} />
                  <span style={{ fontSize: 11.5, fontWeight: 600, color: '#f8fafc' }}>{a.id}</span>
                </div>
                <div className="font-mono" style={{ fontSize: 10, color: '#64748b', marginTop: 2 }}>
                  {a.metricValue}
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* HITL Approval Gateway */}
      <div style={{ borderTop: '1px solid rgba(148,163,184,0.12)', paddingTop: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
          <span style={{ fontSize: 12.5, fontWeight: 600, display: 'flex', alignItems: 'center', gap: 6 }}>
            <ShieldAlert size={14} color="#fbbf24" />
            HITL Safety Gateway
          </span>
          <span className="font-mono" style={{ fontSize: 10.5, color: '#fbbf24' }}>
            {hitlQueue.length} pending
          </span>
        </div>

        {hitlQueue.length === 0 ? (
          <div
            style={{
              fontSize: 11.5,
              color: '#64748b',
              background: 'rgba(255,255,255,0.02)',
              borderRadius: 10,
              padding: 10,
              textAlign: 'center',
            }}
          >
            No pending HITL approvals. Dispatch a high-value complaint to trigger a gate.
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {hitlQueue.slice(0, 3).map((item) => (
              <div
                key={item.approval_id}
                style={{
                  background: 'rgba(251,191,36,0.06)',
                  border: '1px solid rgba(251,191,36,0.22)',
                  borderRadius: 10,
                  padding: 10,
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11.5, fontWeight: 600 }}>
                  <span style={{ color: '#f8fafc' }}>{item.action_type}</span>
                  <span className="font-mono" style={{ color: '#fbbf24' }}>
                    ${item.amount_usd.toFixed(2)}
                  </span>
                </div>
                <div style={{ fontSize: 11, color: '#94a3b8', marginTop: 3 }}>
                  {item.customer_id} • {item.urgency_level}
                </div>
                <div style={{ display: 'flex', gap: 6, marginTop: 8 }}>
                  <button
                    className="btn-ghost"
                    style={{ flex: 1, justifyContent: 'center', color: '#34d399', borderColor: 'rgba(52,211,153,0.3)' }}
                    onClick={() => onHITLDecision(item.approval_id, 'APPROVE')}
                  >
                    <Check size={12} /> Approve
                  </button>
                  <button
                    className="btn-ghost"
                    style={{ flex: 1, justifyContent: 'center', color: '#fb7185', borderColor: 'rgba(251,113,133,0.3)' }}
                    onClick={() => onHITLDecision(item.approval_id, 'REJECT')}
                  >
                    <X size={12} /> Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </aside>
  );
};
