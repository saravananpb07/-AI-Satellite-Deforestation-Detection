import { useState, useEffect } from 'react';
import {
  TreePine, Satellite, AlertTriangle, Bell, AreaChart,
  Cpu, Activity, Play, RotateCcw, CheckCircle2,
  Shield, Lock, Send, Search, FileStack, Calculator, Brain, ChevronRight
} from 'lucide-react';
import { DASHBOARD_STATS, FOREST_AREAS, ALERTS, DEMO_STEPS } from '../../data/mockData';
import { useDemo } from '../../hooks/useDemo';
import { getDashboardStats, getAlerts, getForestAreas, IS_PUBLIC_DATA_MODE } from '../../services/api';

const ICON_MAP = { Satellite, Cpu, Brain, Search, TreePine, Calculator, FileStack, Lock, ShieldCheck: Shield, Send };

const PUBLIC_INITIAL_STATS = {
  monitoredAreas: 1,
  satelliteScenesProcessed: 5,
  deforestationDetected: 0,
  activeAlerts: 0,
  totalAffectedArea: 0,
  candidateAreaHa: 1.2402,
  averageConfidence: null,
};

export default function Dashboard({ setActivePage }) {
  const demo = useDemo();
  const [dashboardStats, setDashboardStats] = useState(IS_PUBLIC_DATA_MODE ? PUBLIC_INITIAL_STATS : DASHBOARD_STATS);
  const [recentAlerts, setRecentAlerts] = useState(IS_PUBLIC_DATA_MODE ? [] : ALERTS);
  const [forestAreas, setForestAreas] = useState(IS_PUBLIC_DATA_MODE ? [] : FOREST_AREAS);
  const [isDemoData, setIsDemoData] = useState(!IS_PUBLIC_DATA_MODE);

  useEffect(() => {
    let active = true;
    Promise.all([getDashboardStats(), getAlerts(), getForestAreas()]).then(([statsRes, alertsRes, areasRes]) => {
      if (!active) return;
      if (statsRes?.data) {
        setDashboardStats(statsRes.data);
        setIsDemoData(Boolean(statsRes.isDemo));
      }
      if (Array.isArray(alertsRes?.data)) {
        setRecentAlerts(alertsRes.data);
      }
      if (Array.isArray(areasRes?.data)) {
        setForestAreas(areasRes.data);
      }
    });
    return () => { active = false; };
  }, []);

  const stats = [
    { label: 'Monitored Forest Areas', value: dashboardStats.monitoredAreas, sub: IS_PUBLIC_DATA_MODE ? 'Study AOI (LOSS-0008)' : 'Active areas', icon: TreePine, color: 'text-forest-400', bg: 'bg-forest-950', border: 'border-forest-900' },
    { label: 'Satellite Scenes Processed', value: Number(dashboardStats.satelliteScenesProcessed || 0).toLocaleString(), sub: IS_PUBLIC_DATA_MODE ? '2020–2026 Sentinel-2 L2A' : 'Total analyzed', icon: Satellite, color: 'text-blue-400', bg: 'bg-blue-950', border: 'border-blue-900' },
    { label: IS_PUBLIC_DATA_MODE ? 'Confirmed Deforestation' : 'Deforestation Detected', value: dashboardStats.deforestationDetected, sub: IS_PUBLIC_DATA_MODE ? 'LOSS-0008 rejected (seasonal)' : 'Total events', icon: AlertTriangle, color: 'text-red-400', bg: 'bg-red-950', border: 'border-red-900' },
    { label: 'Active Alerts', value: String(dashboardStats.activeAlerts || 0).padStart(2, '0'), sub: IS_PUBLIC_DATA_MODE ? 'Zero verified alerts' : 'Require attention', icon: Bell, color: 'text-yellow-400', bg: 'bg-yellow-950', border: 'border-yellow-900' },
    { label: 'Area Affected', value: dashboardStats.totalAffectedArea + ' ha', sub: IS_PUBLIC_DATA_MODE ? `Confirmed (${dashboardStats.candidateAreaHa || 1.2402} ha seasonal)` : 'Total affected', icon: AreaChart, color: 'text-orange-400', bg: 'bg-orange-950', border: 'border-orange-900' },
    { label: 'AI Confidence', value: dashboardStats.averageConfidence != null ? dashboardStats.averageConfidence + '%' : 'N/A', sub: IS_PUBLIC_DATA_MODE ? 'See per-year U-Net prob.' : 'Average score', icon: Cpu, color: 'text-purple-400', bg: 'bg-purple-950', border: 'border-purple-900' },
  ];

  return (
    <div className="space-y-5 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Operational Dashboard</h2>
          <p className="text-xs text-dark-400 mt-0.5">Real-time forest monitoring and deforestation detection overview</p>
        </div>
        <div className="flex items-center gap-2">
          <span className={IS_PUBLIC_DATA_MODE ? 'badge-success' : isDemoData ? 'badge-warning' : 'badge-info'}>
            {IS_PUBLIC_DATA_MODE ? 'Public Satellite Data' : isDemoData ? 'Demo Fallback' : 'Live Backend'}
          </span>
          <span className="badge-success"><div className="w-1.5 h-1.5 rounded-full bg-forest-400 pulse-dot" />System Operational</span>
          <span className="badge-danger"><AlertTriangle className="w-3 h-3" />{dashboardStats.deforestationDetected ?? 0} {IS_PUBLIC_DATA_MODE ? 'Confirmed Deforestation' : 'Active Detections'}</span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-6 gap-3">
        {stats.map(s => {
          const Icon = s.icon;
          return (
            <div key={s.label} className={`bg-dark-800 border ${s.border} rounded-xl p-4 hover:border-opacity-80 transition-all cursor-default`}>
              <div className={`w-9 h-9 rounded-lg ${s.bg} border ${s.border} flex items-center justify-center mb-3`}>
                <Icon className={`w-4 h-4 ${s.color}`} />
              </div>
              <div className={`text-2xl font-black ${s.color}`}>{s.value}</div>
              <div className="text-xs font-semibold text-white mt-0.5 leading-tight">{s.label}</div>
              <div className="text-xs text-dark-500 mt-0.5">{s.sub}</div>
            </div>
          );
        })}
      </div>

      {/* Pipeline + System Status */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
        {/* Pipeline Demo */}
        <div className="xl:col-span-2 card">
          <div className="card-header">
            <div>
              <h3 className="text-sm font-bold text-white">Autonomous Detection Pipeline</h3>
              <p className="text-xs text-dark-400">Satellite → Preprocessing → AI → Evidence → Encryption → Alert</p>
            </div>
            <div className="flex gap-2">
              {demo.isDone && (
                <button onClick={demo.resetDemo} className="btn-secondary text-xs px-3 py-1.5">
                  <RotateCcw className="w-3 h-3" />Reset
                </button>
              )}
              <button
                onClick={demo.runDemo}
                disabled={demo.isRunning || IS_PUBLIC_DATA_MODE}
                className={`btn-primary text-xs px-4 py-1.5 ${demo.isRunning || IS_PUBLIC_DATA_MODE ? 'opacity-60 cursor-not-allowed' : ''}`}
              >
                <Play className="w-3 h-3" />
                {IS_PUBLIC_DATA_MODE ? 'Demo Disabled' : demo.isRunning ? 'Running...' : 'RUN DEMO'}
              </button>
            </div>
          </div>

          {(demo.isRunning || demo.isDone) && (
            <div className="mb-4">
              <div className="flex justify-between text-xs text-dark-400 mb-1">
                <span>Pipeline Progress</span>
                <span className="font-semibold text-forest-400">{demo.progressPercent}%</span>
              </div>
              <div className="w-full h-1.5 bg-dark-700 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-forest-700 to-forest-400 rounded-full transition-all duration-500"
                  style={{ width: demo.progressPercent + '%' }}
                />
              </div>
            </div>
          )}

          <div className="grid grid-cols-5 gap-1.5">
            {DEMO_STEPS.map((step, i) => {
              const status = demo.getStepStatus(i);
              const StepIcon = ICON_MAP[step.icon] || Activity;
              return (
                <div key={step.id} className="workflow-step group">
                  <div className={`step-icon ${
                    status === 'complete' ? 'bg-forest-800 border-forest-600' :
                    status === 'active' ? 'bg-forest-600 border-forest-400 animate-pulse' :
                    'bg-dark-700 border-dark-600'
                  }`}>
                    {status === 'complete'
                      ? <CheckCircle2 className="w-4 h-4 text-forest-300" />
                      : <StepIcon className={`w-4 h-4 ${status === 'active' ? 'text-white' : 'text-dark-500'}`} />}
                  </div>
                  <span className={`text-xs font-medium leading-tight text-center mt-1 ${
                    status === 'active' ? 'text-forest-300' :
                    status === 'complete' ? 'text-forest-600' : 'text-dark-600'
                  }`}>{step.label}</span>
                </div>
              );
            })}
          </div>

          {demo.isDone && (
            <div className="mt-4 p-3 bg-forest-950 border border-forest-800 rounded-lg flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-forest-400 flex-shrink-0" />
              <span className="text-sm text-forest-400 font-semibold">Demo complete — Full autonomous pipeline executed. Encrypted alert delivered to authority.</span>
            </div>
          )}

          {demo.isRunning && demo.demoLog.length > 0 && (
            <div className="mt-4 p-3 bg-dark-700 rounded-lg">
              <div className="text-xs text-dark-400 mb-2 font-semibold">Live Activity</div>
              {demo.demoLog.slice(-3).map(log => (
                <div key={log.id} className={`text-xs py-1 ${log.status === 'active' ? 'text-forest-400' : 'text-dark-400'}`}>
                  {log.status === 'active' ? '▶ ' : '✓ '}{log.message}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* System Status */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-sm font-bold text-white">System Components</h3>
            <span className="badge-success text-xs">All Online</span>
          </div>
          <div className="space-y-1.5">
            {[
              { name: 'Satellite Acquisition', uptime: '99.8%' },
              { name: 'Preprocessing Engine', uptime: '99.9%' },
              { name: 'AI Detection Engine', uptime: '99.7%' },
              { name: 'Database', uptime: '100%' },
              { name: 'Alert Engine', uptime: '99.6%' },
              { name: 'AES-256 Encryption', uptime: '100%' },
              { name: 'Digital Signature', uptime: '100%' },
              { name: 'Authority Comm.', uptime: '98.9%' },
            ].map(c => (
              <div key={c.name} className="flex items-center justify-between py-1.5 border-b border-dark-700 last:border-0">
                <div className="flex items-center gap-2">
                  <div className="w-1.5 h-1.5 rounded-full bg-forest-400 pulse-dot" />
                  <span className="text-xs text-dark-300">{c.name}</span>
                </div>
                <span className="text-xs text-forest-400 font-semibold">{c.uptime}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Alerts + Forest Areas */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card">
          <div className="card-header">
            <h3 className="text-sm font-bold text-white">Recent Alerts</h3>
            <button onClick={() => setActivePage && setActivePage('alerts')} className="text-xs text-forest-400 hover:underline flex items-center gap-1">
              View All <ChevronRight className="w-3 h-3" />
            </button>
          </div>
          <div className="space-y-3">
            {recentAlerts.length === 0 ? (
              <div className="p-3 bg-dark-700 rounded-lg border border-dark-600 text-xs text-dark-400">
                No verified deforestation alerts.
              </div>
            ) : recentAlerts.slice(0, 4).map(alert => (
              <div key={alert.id} className="p-3 bg-dark-700 rounded-lg border border-dark-600 hover:border-red-900 transition-colors">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <AlertTriangle className="w-3.5 h-3.5 text-red-400" />
                    <span className="text-xs font-bold text-red-400">{alert.id}</span>
                    <span className="badge-danger text-xs">DETECTED</span>
                  </div>
                  <span className="badge-success text-xs"><Shield className="w-3 h-3" />Verified</span>
                </div>
                <div className="grid grid-cols-2 gap-1 text-xs">
                  <div><span className="text-dark-500">Location: </span><span className="text-white">{alert.location.split(' - ')[0]}</span></div>
                  <div><span className="text-dark-500">Ratio: </span><span className="text-red-400 font-bold">{alert.deforestationRatio}%</span></div>
                  <div><span className="text-dark-500">Area: </span><span className="text-white">{alert.affectedArea} ha</span></div>
                  <div><span className="text-dark-500">Confidence: </span><span className="text-forest-400">{alert.confidence}%</span></div>
                </div>
                <div className="flex items-center gap-1.5 mt-2 pt-2 border-t border-dark-600">
                  <Lock className="w-3 h-3 text-blue-400" />
                  <span className="text-xs text-blue-400">{alert.encryption.algorithm}</span>
                  <span className="text-dark-600 mx-1">•</span>
                  <Send className="w-3 h-3 text-forest-400" />
                  <span className="text-xs text-forest-400">Delivered</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="text-sm font-bold text-white">Forest Area Status</h3>
            <button onClick={() => setActivePage && setActivePage('forest-areas')} className="text-xs text-forest-400 hover:underline flex items-center gap-1">
              View All <ChevronRight className="w-3 h-3" />
            </button>
          </div>
          <div className="space-y-2">
            {forestAreas.length === 0 && IS_PUBLIC_DATA_MODE ? (
              <div onClick={() => setActivePage && setActivePage('detection')} className="flex items-center justify-between p-2.5 bg-dark-700 rounded-lg border border-dark-600 hover:border-dark-500 transition-colors cursor-pointer">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full flex-shrink-0 bg-yellow-400" />
                  <div>
                    <div className="text-xs font-semibold text-white">Study Candidate LOSS-0008 (1.2402 ha)</div>
                    <div className="text-xs text-dark-500">Sentinel-2 L2A · 11.52085°N, 76.51535°E</div>
                  </div>
                </div>
                <span className="text-xs font-semibold text-yellow-400">Seasonal (Not Confirmed)</span>
              </div>
            ) : forestAreas.map(area => (
              <div key={area.id} className="flex items-center justify-between p-2.5 bg-dark-700 rounded-lg border border-dark-600 hover:border-dark-500 transition-colors cursor-pointer">
                <div className="flex items-center gap-2">
                  <div className={`w-2 h-2 rounded-full flex-shrink-0 ${area.status === 'deforestation_detected' ? 'bg-red-400' : area.status === 'monitoring' ? 'bg-yellow-400' : 'bg-forest-400'}`} />
                  <div>
                    <div className="text-xs font-semibold text-white">{area.name.split(' - ')[0]}</div>
                    <div className="text-xs text-dark-500">{area.satellite} · {area.location}</div>
                  </div>
                </div>
                <div className="text-right">
                  {area.status === 'deforestation_detected'
                    ? <span className="text-xs font-bold text-red-400">{area.deforestation}% Loss</span>
                    : area.status === 'monitoring'
                    ? <span className="text-xs font-semibold text-yellow-400">Monitoring</span>
                    : <span className="text-xs font-semibold text-forest-400">Normal</span>}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
