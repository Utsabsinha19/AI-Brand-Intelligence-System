import React, { useEffect, useState } from 'react';
import {
  Building2,
  Check,
  Copy,
  CreditCard,
  KeyRound,
  Plus,
  ShieldCheck,
  Trash2,
  X,
} from 'lucide-react';
import { api, SaaSAPIKey, SaaSUsage, SaaSWorkspace } from '../api/client';

interface SaaSModalProps {
  isOpen: boolean;
  onClose: () => void;
  activeTenantId: string;
  onSelectTenant: (tenantId: string) => void;
  usage: SaaSUsage | null;
  onUsageUpdated: (u: SaaSUsage) => void;
}

const TIERS = [
  { id: 'starter', name: 'Starter', price: '$0/mo', quota: '10k events', rpm: '100 RPM' },
  { id: 'pro', name: 'Growth Pro', price: '$299/mo', quota: '250k events', rpm: '500 RPM' },
  { id: 'enterprise', name: 'Enterprise', price: '$1,499/mo', quota: '5M events', rpm: '10,000 RPM' },
];

export const SaaSModal: React.FC<SaaSModalProps> = ({
  isOpen,
  onClose,
  activeTenantId,
  onSelectTenant,
  usage,
  onUsageUpdated,
}) => {
  const [workspaces, setWorkspaces] = useState<SaaSWorkspace[]>([]);
  const [keys, setKeys] = useState<SaaSAPIKey[]>([]);
  const [newKeyLabel, setNewKeyLabel] = useState('CI/CD Production Key');
  const [createdSecret, setCreatedSecret] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [newWsName, setNewWsName] = useState('');
  const [newWsEmail, setNewWsEmail] = useState('');

  useEffect(() => {
    if (!isOpen) return;
    api.listWorkspaces().then(setWorkspaces).catch(() => {});
    api.listApiKeys(activeTenantId).then(setKeys).catch(() => {});
  }, [isOpen, activeTenantId]);

  if (!isOpen) return null;

  const handleUpgrade = async (tier: string) => {
    const updated = await api.upgradeTenantTier(activeTenantId, tier);
    onUsageUpdated(updated);
    const ws = await api.listWorkspaces();
    setWorkspaces(ws);
  };

  const handleCreateKey = async () => {
    if (!newKeyLabel.trim()) return;
    const res = await api.createApiKey(activeTenantId, newKeyLabel);
    setCreatedSecret(res.plaintext_secret);
    setNewKeyLabel('');
    const list = await api.listApiKeys(activeTenantId);
    setKeys(list);
  };

  const handleRevokeKey = async (keyId: string) => {
    await api.revokeApiKey(activeTenantId, keyId);
    const list = await api.listApiKeys(activeTenantId);
    setKeys(list);
  };

  const handleCreateWorkspace = async () => {
    if (!newWsName.trim()) return;
    const ws = await api.createWorkspace(newWsName, newWsEmail || 'founder@startup.io', 'pro');
    setNewWsName('');
    setNewWsEmail('');
    const list = await api.listWorkspaces();
    setWorkspaces(list);
    onSelectTenant(ws.tenant_id);
  };

  const copySecret = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 60,
        background: 'rgba(2, 4, 10, 0.72)',
        backdropFilter: 'blur(8px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: 20,
      }}
      onClick={onClose}
    >
      <div
        className="glass-panel-strong"
        style={{
          width: '100%',
          maxWidth: 780,
          maxHeight: '88vh',
          overflowY: 'auto',
          borderRadius: 18,
          padding: 22,
          display: 'flex',
          flexDirection: 'column',
          gap: 18,
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Building2 size={20} color="#22d3ee" />
            <div>
              <div className="font-display" style={{ fontSize: 17, fontWeight: 700 }}>
                SaaS Multi-Tenant Control Plane
              </div>
              <div style={{ fontSize: 12, color: '#94a3b8' }}>
                Workspace Isolation, Plan Tiers, Live Quota Metering & Scoped API Keys
              </div>
            </div>
          </div>
          <button className="btn-ghost" onClick={onClose}>
            <X size={15} />
          </button>
        </div>

        {/* Workspace Switcher */}
        <div>
          <div style={{ fontSize: 11.5, fontWeight: 600, color: '#94a3b8', marginBottom: 8 }}>
            ACTIVE WORKSPACE (TENANT ISOLATION)
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: 8 }}>
            {workspaces.map((ws) => {
              const active = ws.tenant_id === activeTenantId;
              return (
                <button
                  key={ws.tenant_id}
                  onClick={() => onSelectTenant(ws.tenant_id)}
                  style={{
                    textAlign: 'left',
                    padding: '10px 12px',
                    borderRadius: 11,
                    background: active ? 'rgba(34,211,238,0.12)' : 'rgba(255,255,255,0.03)',
                    border: active ? '1px solid #22d3ee' : '1px solid rgba(255,255,255,0.08)',
                    cursor: 'pointer',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: 13, fontWeight: 600, color: '#f8fafc' }}>{ws.name}</span>
                    <span
                      className="font-mono"
                      style={{
                        fontSize: 10,
                        padding: '2px 6px',
                        borderRadius: 6,
                        background: 'rgba(129,140,248,0.18)',
                        color: '#a5b4fc',
                        textTransform: 'uppercase',
                      }}
                    >
                      {ws.tier}
                    </span>
                  </div>
                  <div className="font-mono" style={{ fontSize: 10.5, color: '#64748b', marginTop: 4 }}>
                    {ws.tenant_id} • {ws.role}
                  </div>
                </button>
              );
            })}
          </div>

          {/* Create Workspace */}
          <div style={{ display: 'flex', gap: 8, marginTop: 10 }}>
            <input
              className="input-glass"
              placeholder="New Workspace Name (e.g. Stripe AI Ops)"
              value={newWsName}
              onChange={(e) => setNewWsName(e.target.value)}
            />
            <input
              className="input-glass"
              placeholder="Owner Email"
              value={newWsEmail}
              onChange={(e) => setNewWsEmail(e.target.value)}
            />
            <button className="btn-ghost" onClick={handleCreateWorkspace} style={{ whiteSpace: 'nowrap' }}>
              <Plus size={14} /> Create Tenant
            </button>
          </div>
        </div>

        {/* Live Usage & Plan Tiers */}
        {usage && (
          <div
            style={{
              background: 'rgba(255,255,255,0.03)',
              border: '1px solid rgba(148,163,184,0.14)',
              borderRadius: 12,
              padding: 14,
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
              <span style={{ display: 'flex', alignItems: 'center', gap: 7, fontSize: 13, fontWeight: 600 }}>
                <CreditCard size={15} color="#34d399" />
                {usage.plan_name} (${usage.price_monthly_usd}/mo)
              </span>
              <span className="font-mono" style={{ fontSize: 11.5, color: '#22d3ee' }}>
                {usage.events_used_month.toLocaleString()} / {usage.monthly_event_quota.toLocaleString()} events ({usage.quota_utilization_pct}%)
              </span>
            </div>

            <div style={{ height: 7, borderRadius: 999, background: 'rgba(255,255,255,0.08)', overflow: 'hidden', marginBottom: 12 }}>
              <div
                style={{
                  width: `${Math.min(100, Math.max(2, usage.quota_utilization_pct))}%`,
                  height: '100%',
                  background: 'linear-gradient(90deg, #22d3ee, #818cf8)',
                }}
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 8 }}>
              {TIERS.map((t) => {
                const isCurrent = usage.tier === t.id;
                return (
                  <button
                    key={t.id}
                    onClick={() => handleUpgrade(t.id)}
                    style={{
                      textAlign: 'left',
                      padding: 10,
                      borderRadius: 10,
                      background: isCurrent ? 'rgba(52,211,153,0.12)' : 'rgba(0,0,0,0.28)',
                      border: isCurrent ? '1px solid #34d399' : '1px solid rgba(255,255,255,0.08)',
                      cursor: 'pointer',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12.5, fontWeight: 600, color: '#f8fafc' }}>
                      <span>{t.name}</span>
                      <span className="font-mono" style={{ color: '#34d399' }}>{t.price}</span>
                    </div>
                    <div className="font-mono" style={{ fontSize: 10.5, color: '#94a3b8', marginTop: 4 }}>
                      {t.quota} • {t.rpm}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {/* Scoped API Keys */}
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 7, fontSize: 13, fontWeight: 600, marginBottom: 8 }}>
            <KeyRound size={15} color="#fbbf24" />
            Scoped API Keys ({activeTenantId})
          </div>

          <div style={{ display: 'flex', gap: 8, marginBottom: 10 }}>
            <input
              className="input-glass"
              value={newKeyLabel}
              onChange={(e) => setNewKeyLabel(e.target.value)}
              placeholder="Key label (e.g. Shopify Webhook Prod)"
            />
            <button className="btn-primary" onClick={handleCreateKey} style={{ whiteSpace: 'nowrap' }}>
              <Plus size={14} /> Generate Key
            </button>
          </div>

          {createdSecret && (
            <div
              style={{
                background: 'rgba(52,211,153,0.1)',
                border: '1px solid rgba(52,211,153,0.35)',
                borderRadius: 10,
                padding: '9px 12px',
                marginBottom: 10,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 10,
              }}
            >
              <div className="font-mono" style={{ fontSize: 11.5, color: '#34d399', wordBreak: 'break-all' }}>
                <ShieldCheck size={13} style={{ display: 'inline', marginRight: 6 }} />
                {createdSecret}
              </div>
              <button className="btn-ghost" onClick={() => copySecret(createdSecret)}>
                {copied ? <Check size={13} color="#34d399" /> : <Copy size={13} />}
                {copied ? 'Copied' : 'Copy'}
              </button>
            </div>
          )}

          <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
            {keys.map((k) => (
              <div
                key={k.key_id}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '8px 11px',
                  borderRadius: 9,
                  background: 'rgba(255,255,255,0.03)',
                  border: '1px solid rgba(255,255,255,0.06)',
                }}
              >
                <div>
                  <div style={{ fontSize: 12.5, fontWeight: 600, color: '#f8fafc' }}>{k.label}</div>
                  <div className="font-mono" style={{ fontSize: 10.5, color: '#64748b' }}>
                    {k.prefix} • {k.scopes.join(', ')}
                  </div>
                </div>
                <button
                  className="btn-ghost"
                  style={{ color: '#fb7185', borderColor: 'rgba(251,113,133,0.25)' }}
                  onClick={() => handleRevokeKey(k.key_id)}
                >
                  <Trash2 size={12} /> Revoke
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
