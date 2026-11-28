import React, { useCallback, useEffect, useState } from 'react';
import {
  AgentStateResponse,
  api,
  CausalGraphDAG,
  HITLApprovalItem,
  LiveMetricsResponse,
  NeuromorphicInferResponse,
  PlanetaryMacroResponse,
  RevenueAtRiskBreakdown,
  SaaSUsage,
  SwarmStatusResponse,
  SyntheticSwarmResponse,
} from './api/client';
import { CommandDrawer } from './components/CommandDrawer';
import { SaaSModal } from './components/SaaSModal';
import { TelemetryPanel } from './components/TelemetryPanel';
import { ThreeCanvas } from './components/ThreeCanvas';
import { TopBar } from './components/TopBar';
import { NodeTooltipInfo, SceneMode } from './types/scene';

export default function App() {
  const [mode, setMode] = useState<SceneMode>('swarm');
  const [autoRotate, setAutoRotate] = useState(true);
  const [hudVisible, setHudVisible] = useState(true);
  const [resetSignal, setResetSignal] = useState(0);
  const [pulseSignal, setPulseSignal] = useState(0);

  const [apiOnline, setApiOnline] = useState(false);
  const [wsConnected, setWsConnected] = useState(false);
  const [fps, setFps] = useState(60);
  const [frameMs, setFrameMs] = useState(16.6);
  const [activeTenantId, setActiveTenantId] = useState('tenant_enterprise_01');
  const [saasUsage, setSaasUsage] = useState<SaaSUsage | null>(null);
  const [saasOpen, setSaasOpen] = useState(false);

  const [hoverNode, setHoverNode] = useState<NodeTooltipInfo | null>(null);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);

  const [metrics, setMetrics] = useState<LiveMetricsResponse | null>(null);
  const [swarmStatus, setSwarmStatus] = useState<SwarmStatusResponse | null>(null);
  const [hitlQueue, setHitlQueue] = useState<HITLApprovalItem[]>([]);
  const [swarmResult, setSwarmResult] = useState<AgentStateResponse | null>(null);
  const [swarmLoading, setSwarmLoading] = useState(false);

  const [macroData, setMacroData] = useState<PlanetaryMacroResponse | null>(null);
  const [geoData, setGeoData] = useState<Record<string, unknown> | null>(null);
  const [causalData, setCausalData] = useState<CausalGraphDAG | null>(null);
  const [rarData, setRarData] = useState<RevenueAtRiskBreakdown | null>(null);

  const [snnData, setSnnData] = useState<NeuromorphicInferResponse | null>(null);
  const [snnLoading, setSnnLoading] = useState(false);
  const [focusGroupData, setFocusGroupData] = useState<SyntheticSwarmResponse | null>(null);
  const [focusLoading, setFocusLoading] = useState(false);

  const refreshTelemetry = useCallback(async () => {
    try {
      const [health, live, status, hitl, usage] = await Promise.all([
        api.getHealth(),
        api.getLiveMetrics(activeTenantId).catch(() => null),
        api.getSwarmStatus().catch(() => null),
        api.getPendingHITL().catch(() => []),
        api.getTenantUsage(activeTenantId).catch(() => null),
      ]);
      setApiOnline(health?.status === 'healthy');
      if (live) setMetrics(live);
      if (status) setSwarmStatus(status);
      if (usage) setSaasUsage(usage);
      setHitlQueue(Array.isArray(hitl) ? hitl : []);
    } catch {
      setApiOnline(false);
    }
  }, [activeTenantId]);

  // Initial load + periodic refresh
  useEffect(() => {
    refreshTelemetry();
    const timer = setInterval(refreshTelemetry, 8000);
    return () => clearInterval(timer);
  }, [refreshTelemetry]);

  // Load mode-specific 3D datasets on mode change
  useEffect(() => {
    if (mode === 'globe') {
      api.getPlanetaryMacro().then(setMacroData).catch(() => {});
      api.getGeoHeatmap().then(setGeoData).catch(() => {});
    } else if (mode === 'causal') {
      api.getCausalDAG().then(setCausalData).catch(() => {});
      api.getRevenueAtRisk().then(setRarData).catch(() => {});
    }
  }, [mode]);

  // WebSocket live feed
  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/api/v1/ws/live-feed`;
    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(wsUrl);
      ws.onopen = () => setWsConnected(true);
      ws.onclose = () => setWsConnected(false);
      ws.onerror = () => setWsConnected(false);
      ws.onmessage = () => {
        setPulseSignal((s) => s + 1);
      };
    } catch {
      setWsConnected(false);
    }
    return () => {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.close();
      }
    };
  }, []);

  const handleDispatchSwarm = async (text: string) => {
    setSwarmLoading(true);
    try {
      const res = await api.executeSwarm({ tenant_id: activeTenantId, raw_text: text });
      setSwarmResult(res);
      setPulseSignal((s) => s + 1);
      api.meterTenantEvent(activeTenantId, 1).then(setSaasUsage).catch(() => {});
      await refreshTelemetry();
    } catch (err) {
      console.error('Swarm dispatch error:', err);
    } finally {
      setSwarmLoading(false);
    }
  };

  const handleHITLDecision = async (id: string, decision: 'APPROVE' | 'REJECT' | 'ESCALATE') => {
    try {
      await api.submitHITLDecision(id, decision);
      setPulseSignal((s) => s + 1);
      await refreshTelemetry();
    } catch (err) {
      console.error('HITL decision error:', err);
    }
  };

  const handleRunSNN = async (text: string) => {
    setSnnLoading(true);
    try {
      const res = await api.inferNeuromorphic(text);
      setSnnData(res);
      setPulseSignal((s) => s + 1);
    } catch (err) {
      console.error('SNN error:', err);
    } finally {
      setSnnLoading(false);
    }
  };

  const handleRunFocusGroup = async (concept: string) => {
    setFocusLoading(true);
    try {
      const res = await api.simulateFocusGroup(concept, 100000);
      setFocusGroupData(res);
      setPulseSignal((s) => s + 1);
    } catch (err) {
      console.error('Focus group simulation error:', err);
    } finally {
      setFocusLoading(false);
    }
  };

  return (
    <div className="app-shell">
      {/* Full-Viewport Interactive 3D WebGL Stage */}
      <ThreeCanvas
        mode={mode}
        autoRotate={autoRotate}
        resetSignal={resetSignal}
        pulseSignal={pulseSignal}
        lastSentiment={swarmResult?.sentiment_label}
        causalData={causalData}
        geoData={geoData}
        snnData={snnData}
        selectedNodeId={selectedNodeId}
        onHoverNode={setHoverNode}
        onSelectNode={setSelectedNodeId}
        onFpsUpdate={(newFps, newMs) => {
          setFps(newFps);
          setFrameMs(newMs);
        }}
      />

      {/* 3D Raycasted Floating Node Tooltip */}
      {hoverNode && (
        <div
          className="glass-panel-strong"
          style={{
            position: 'fixed',
            left: Math.min(hoverNode.x + 16, window.innerWidth - 260),
            top: Math.min(hoverNode.y + 16, window.innerHeight - 120),
            zIndex: 30,
            pointerEvents: 'none',
            padding: '10px 13px',
            borderRadius: 12,
            minWidth: 210,
            borderLeft: `3px solid ${hoverNode.color}`,
          }}
        >
          <div className="font-display" style={{ fontSize: 13, fontWeight: 700, color: '#f8fafc' }}>
            {hoverNode.title}
          </div>
          <div style={{ fontSize: 11, color: '#94a3b8', marginTop: 2 }}>{hoverNode.subtitle}</div>
          {hoverNode.metricLabel && (
            <div
              className="font-mono"
              style={{
                marginTop: 6,
                paddingTop: 6,
                borderTop: '1px solid rgba(148,163,184,0.15)',
                display: 'flex',
                justifyContent: 'space-between',
                fontSize: 11,
              }}
            >
              <span style={{ color: '#64748b' }}>{hoverNode.metricLabel}</span>
              <span style={{ color: hoverNode.color, fontWeight: 600 }}>{hoverNode.metricValue}</span>
            </div>
          )}
        </div>
      )}

      {/* Floating Glassmorphic HUD Layer */}
      <div className="hud-layer">
        <TopBar
          mode={mode}
          onModeChange={setMode}
          apiOnline={apiOnline}
          wsConnected={wsConnected}
          autoRotate={autoRotate}
          onToggleAutoRotate={() => setAutoRotate((v) => !v)}
          onResetCamera={() => setResetSignal((s) => s + 1)}
          hudVisible={hudVisible}
          onToggleHud={() => setHudVisible((v) => !v)}
          fps={fps}
          frameMs={frameMs}
          workspaceName={saasUsage?.workspace_name || 'Acme Global Retail'}
          tierLabel={(saasUsage?.tier || 'enterprise').toUpperCase()}
          onOpenSaaS={() => setSaasOpen(true)}
        />

        {hudVisible && (
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'flex-start',
              gap: 18,
              flex: 1,
              paddingTop: 14,
              paddingBottom: 14,
              pointerEvents: 'none',
            }}
          >
            <CommandDrawer
              mode={mode}
              swarmResult={swarmResult}
              swarmLoading={swarmLoading}
              onDispatchSwarm={handleDispatchSwarm}
              macroData={macroData}
              causalData={causalData}
              rarData={rarData}
              snnData={snnData}
              snnLoading={snnLoading}
              onRunSNN={handleRunSNN}
              focusGroupData={focusGroupData}
              focusLoading={focusLoading}
              onRunFocusGroup={handleRunFocusGroup}
            />

            <TelemetryPanel
              metrics={metrics}
              swarmStatus={swarmStatus}
              hitlQueue={hitlQueue}
              onHITLDecision={handleHITLDecision}
              selectedNodeId={selectedNodeId}
              onSelectNode={setSelectedNodeId}
            />
          </div>
        )}

        {/* Bottom Spatial Navigation Hint */}
        <footer style={{ display: 'flex', justifyContent: 'center' }}>
          <div
            className="glass-panel hud-interactive font-mono"
            style={{
              padding: '6px 14px',
              borderRadius: 999,
              fontSize: 11,
              color: '#94a3b8',
              display: 'flex',
              alignItems: 'center',
              gap: 12,
            }}
          >
            <span>Drag: Orbit 3D</span>
            <span style={{ color: '#475569' }}>|</span>
            <span>Scroll: Zoom</span>
            <span style={{ color: '#475569' }}>|</span>
            <span>Hover / Click Nodes: Inspect</span>
          </div>
        </footer>
      </div>

      <SaaSModal
        isOpen={saasOpen}
        onClose={() => setSaasOpen(false)}
        activeTenantId={activeTenantId}
        onSelectTenant={(tid) => setActiveTenantId(tid)}
        usage={saasUsage}
        onUsageUpdated={setSaasUsage}
      />
    </div>
  );
}
