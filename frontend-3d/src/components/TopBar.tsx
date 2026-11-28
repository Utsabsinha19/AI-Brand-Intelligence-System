import React from 'react';
import {
  Activity,
  Building2,
  Cpu,
  Eye,
  EyeOff,
  GitBranch,
  Globe2,
  Network,
  RotateCcw,
  Sparkles,
} from 'lucide-react';
import { SceneMode } from '../types/scene';

interface TopBarProps {
  mode: SceneMode;
  onModeChange: (m: SceneMode) => void;
  apiOnline: boolean;
  wsConnected: boolean;
  autoRotate: boolean;
  onToggleAutoRotate: () => void;
  onResetCamera: () => void;
  hudVisible: boolean;
  onToggleHud: () => void;
  fps?: number;
  frameMs?: number;
  workspaceName?: string;
  tierLabel?: string;
  onOpenSaaS?: () => void;
}

const MODES: Array<{ id: SceneMode; label: string; badge: string; icon: React.ReactNode }> = [
  { id: 'swarm', label: 'Neural Swarm', badge: 'v7.0', icon: <Network size={14} /> },
  { id: 'globe', label: 'Planetary Globe', badge: 'v6/10', icon: <Globe2 size={14} /> },
  { id: 'causal', label: 'Causal 3D DAG', badge: 'v9.0', icon: <GitBranch size={14} /> },
  { id: 'neuromorphic', label: 'SNN Matrix', badge: 'v10.0', icon: <Cpu size={14} /> },
];

export const TopBar: React.FC<TopBarProps> = ({
  mode,
  onModeChange,
  apiOnline,
  wsConnected,
  autoRotate,
  onToggleAutoRotate,
  onResetCamera,
  hudVisible,
  onToggleHud,
  fps = 60,
  frameMs = 16.6,
  workspaceName = 'Acme Global Retail',
  tierLabel = 'ENTERPRISE',
  onOpenSaaS,
}) => {
  return (
    <header
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: 14,
        flexWrap: 'wrap',
      }}
    >
      {/* Brand Identity */}
      <div
        className="glass-panel hud-interactive"
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 12,
          padding: '9px 15px',
          borderRadius: 14,
        }}
      >
        <div
          style={{
            width: 34,
            height: 34,
            borderRadius: 10,
            background: 'linear-gradient(135deg, rgba(34,211,238,0.22), rgba(168,85,247,0.28))',
            border: '1px solid rgba(34,211,238,0.45)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#22d3ee',
          }}
        >
          <Sparkles size={18} />
        </div>
        <div>
          <div
            className="font-display"
            style={{
              fontSize: 15,
              fontWeight: 700,
              letterSpacing: '-0.01em',
              display: 'flex',
              alignItems: 'center',
              gap: 8,
            }}
          >
            BrandSynapse
            <span
              className="font-mono"
              style={{
                fontSize: 10,
                padding: '2px 7px',
                borderRadius: 999,
                background: 'rgba(34,211,238,0.12)',
                color: '#22d3ee',
                border: '1px solid rgba(34,211,238,0.28)',
              }}
            >
              3D MATRIX v10
            </span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginTop: 2 }}>
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: 5, fontSize: 11, color: '#94a3b8' }}>
              <span
                className="pulse-dot"
                style={{
                  width: 7,
                  height: 7,
                  borderRadius: '50%',
                  background: apiOnline ? '#34d399' : '#fb7185',
                  boxShadow: apiOnline ? '0 0 8px #34d399' : '0 0 8px #fb7185',
                }}
              />
              {apiOnline ? 'API Gateway Online' : 'API Offline'}
            </span>
            <span style={{ fontSize: 11, color: '#64748b' }}>•</span>
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4, fontSize: 11, color: wsConnected ? '#22d3ee' : '#64748b' }}>
              <Activity size={11} />
              {wsConnected ? 'WS Live' : 'Polling'}
            </span>
            <span style={{ fontSize: 11, color: '#64748b' }}>•</span>
            <span className="font-mono" style={{ fontSize: 10.5, color: fps >= 50 ? '#34d399' : '#fbbf24' }}>
              {fps} FPS ({frameMs}ms)
            </span>
          </div>
        </div>
      </div>

      {/* Center 3D Scene Dock */}
      <nav
        className="glass-panel hud-interactive"
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 6,
          padding: 6,
          borderRadius: 14,
        }}
      >
        {MODES.map((m) => {
          const active = mode === m.id;
          return (
            <button
              key={m.id}
              onClick={() => onModeChange(m.id)}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: 7,
                padding: '8px 13px',
                borderRadius: 10,
                border: active ? '1px solid rgba(34,211,238,0.45)' : '1px solid transparent',
                background: active
                  ? 'linear-gradient(135deg, rgba(34,211,238,0.18), rgba(99,102,241,0.22))'
                  : 'transparent',
                color: active ? '#f8fafc' : '#94a3b8',
                fontSize: 12.5,
                fontWeight: active ? 600 : 500,
                cursor: 'pointer',
                transition: 'all 0.18s ease',
                boxShadow: active ? '0 4px 18px rgba(34,211,238,0.16)' : 'none',
              }}
            >
              <span style={{ color: active ? '#22d3ee' : '#64748b', display: 'flex' }}>{m.icon}</span>
              <span>{m.label}</span>
              <span
                className="font-mono"
                style={{
                  fontSize: 9.5,
                  opacity: active ? 0.95 : 0.6,
                  padding: '1px 5px',
                  borderRadius: 5,
                  background: 'rgba(255,255,255,0.06)',
                }}
              >
                {m.badge}
              </span>
            </button>
          );
        })}
      </nav>

      {/* Right Camera & Immersion Controls */}
      <div
        className="glass-panel hud-interactive"
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 6,
          padding: 6,
          borderRadius: 14,
        }}
      >
        {onOpenSaaS && (
          <button
            className="btn-ghost"
            onClick={onOpenSaaS}
            style={{
              borderColor: 'rgba(129,140,248,0.45)',
              color: '#e0e7ff',
              background: 'rgba(99,102,241,0.16)',
            }}
            title="SaaS Workspace, Billing & API Keys"
          >
            <Building2 size={13} color="#818cf8" />
            <span>{workspaceName}</span>
            <span className="font-mono" style={{ fontSize: 9.5, color: '#34d399' }}>
              {tierLabel}
            </span>
          </button>
        )}
        <button
          className="btn-ghost"
          onClick={onToggleAutoRotate}
          style={{
            borderColor: autoRotate ? 'rgba(34,211,238,0.4)' : undefined,
            color: autoRotate ? '#22d3ee' : undefined,
          }}
          title="Toggle 3D Orbital Auto-Rotation"
        >
          Orbit: {autoRotate ? 'ON' : 'OFF'}
        </button>
        <button className="btn-ghost" onClick={onResetCamera} title="Reset 3D Camera">
          <RotateCcw size={13} />
          Reset
        </button>
        <button className="btn-ghost" onClick={onToggleHud} title="Toggle HUD Panels">
          {hudVisible ? <EyeOff size={13} /> : <Eye size={13} />}
          {hudVisible ? 'Zen 3D' : 'Show HUD'}
        </button>
      </div>
    </header>
  );
};
