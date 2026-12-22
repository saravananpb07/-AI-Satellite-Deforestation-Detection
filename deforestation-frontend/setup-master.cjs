// Master setup script - writes ALL React component files
// Run from: deforestation-frontend directory
// Usage: node setup-master.cjs

const fs = require('fs');
const path = require('path');
const base = __dirname;

function write(relPath, content) {
  const fullPath = path.join(base, relPath);
  const dir = path.dirname(fullPath);
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(fullPath, content, 'utf8');
  console.log('Written:', relPath);
}

// ========== postcss.config.js ==========
write('postcss.config.js', `export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
`);

// ========== vite.config.js ==========
write('vite.config.js', `import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
`);

// ========== src/main.jsx ==========
write('src/main.jsx', `import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
`);

// ========== src/App.jsx ==========
write('src/App.jsx', `import { useState } from 'react';
import { BrowserRouter as Router } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Dashboard from './components/pages/Dashboard';
import SatelliteMonitoring from './components/pages/SatelliteMonitoring';
import ForestAreas from './components/pages/ForestAreas';
import DeforestationDetection from './components/pages/DeforestationDetection';
import AlertsPage from './components/pages/Alerts';
import Evidence from './components/pages/Evidence';
import SecurityVerification from './components/pages/SecurityVerification';
import AIModel from './components/pages/AIModel';
import SystemActivity from './components/pages/SystemActivity';
import Settings from './components/pages/Settings';

function App() {
  const [activePage, setActivePage] = useState('dashboard');

  const renderPage = () => {
    switch (activePage) {
      case 'dashboard': return <Dashboard setActivePage={setActivePage} />;
      case 'satellite': return <SatelliteMonitoring />;
      case 'forest-areas': return <ForestAreas />;
      case 'detection': return <DeforestationDetection />;
      case 'alerts': return <AlertsPage />;
      case 'evidence': return <Evidence />;
      case 'security': return <SecurityVerification />;
      case 'ai-model': return <AIModel />;
      case 'activity': return <SystemActivity />;
      case 'settings': return <Settings />;
      default: return <Dashboard setActivePage={setActivePage} />;
    }
  };

  return (
    <Router>
      <Layout activePage={activePage} setActivePage={setActivePage}>
        {renderPage()}
      </Layout>
    </Router>
  );
}

export default App;
`);

// ========== src/App.css ==========
write('src/App.css', '/* App styles handled by Tailwind in index.css */\n');

// ========== src/components/layout/Layout.jsx ==========
write('src/components/layout/Layout.jsx', `import Sidebar from './Sidebar';
import TopNavBar from './TopNavBar';

export default function Layout({ children, activePage, setActivePage }) {
  return (
    <div className="flex h-screen bg-dark-900 overflow-hidden">
      <Sidebar activePage={activePage} setActivePage={setActivePage} />
      <div className="flex flex-col flex-1 overflow-hidden">
        <TopNavBar activePage={activePage} />
        <main className="flex-1 overflow-y-auto p-4 md:p-6 bg-grid-pattern">
          {children}
        </main>
      </div>
    </div>
  );
}
`);

// ========== src/components/layout/Sidebar.jsx ==========
write('src/components/layout/Sidebar.jsx', `import { useState } from 'react';
import {
  LayoutDashboard, Satellite, Trees, AlertTriangle, Bell,
  FileText, ShieldCheck, Brain, Activity, Settings,
  ChevronLeft, ChevronRight, TreePine, Lock, Zap
} from 'lucide-react';

const navItems = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'satellite', label: 'Satellite Monitoring', icon: Satellite },
  { id: 'forest-areas', label: 'Forest Areas', icon: Trees },
  { id: 'detection', label: 'Deforestation Detection', icon: AlertTriangle },
  { id: 'alerts', label: 'Alerts', icon: Bell },
  { id: 'evidence', label: 'Evidence', icon: FileText },
  { id: 'security', label: 'Security Verification', icon: ShieldCheck },
  { id: 'ai-model', label: 'AI Model', icon: Brain },
  { id: 'activity', label: 'System Activity', icon: Activity },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export default function Sidebar({ activePage, setActivePage }) {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <aside className={\`flex flex-col bg-dark-800 border-r border-dark-600 transition-all duration-300 \${collapsed ? 'w-14' : 'w-60'}\`}>
      {/* Logo */}
      <div className={\`flex items-center gap-3 px-3 py-4 border-b border-dark-600 \${collapsed ? 'justify-center' : ''}\`}>
        <div className="w-8 h-8 bg-forest-700 rounded-lg flex items-center justify-center flex-shrink-0 glow-green">
          <TreePine className="w-4 h-4 text-forest-300" />
        </div>
        {!collapsed && (
          <div className="min-w-0">
            <div className="text-xs font-black text-forest-400 tracking-wider leading-none">FOREST GUARDIAN</div>
            <div className="text-xs text-dark-400 leading-none mt-0.5">AI Detection System</div>
          </div>
        )}
        {!collapsed && (
          <button onClick={() => setCollapsed(true)} className="ml-auto p-1 rounded hover:bg-dark-700 text-dark-400 hover:text-white flex-shrink-0">
            <ChevronLeft className="w-3.5 h-3.5" />
          </button>
        )}
      </div>
      {collapsed && (
        <button onClick={() => setCollapsed(false)} className="mx-auto mt-2 p-1.5 rounded hover:bg-dark-700 text-dark-400 hover:text-white">
          <ChevronRight className="w-3.5 h-3.5" />
        </button>
      )}

      {/* Nav */}
      <nav className="flex-1 px-2 py-3 space-y-0.5 overflow-y-auto">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activePage === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setActivePage(item.id)}
              title={collapsed ? item.label : undefined}
              className={\`sidebar-nav-item w-full \${collapsed ? 'justify-center px-2' : ''} \${isActive ? 'active' : 'text-dark-400'}\`}
            >
              <Icon className={\`w-4 h-4 flex-shrink-0 \${isActive ? 'text-forest-400' : ''}\`} />
              {!collapsed && <span className="text-sm">{item.label}</span>}
              {!collapsed && isActive && <div className="ml-auto w-1 h-4 bg-forest-500 rounded-full" />}
            </button>
          );
        })}
      </nav>

      {/* Status Panel */}
      {!collapsed && (
        <div className="p-3 border-t border-dark-600 space-y-2">
          <SidebarStatus icon={Zap} label="System Status" value="Operational" />
          <SidebarStatus icon={Satellite} label="Satellite Data" value="Connected" />
          <SidebarStatus icon={Brain} label="AI Engine" value="Active" />
          <SidebarStatus icon={Lock} label="Security" value="Protected" />
        </div>
      )}
    </aside>
  );
}

function SidebarStatus({ icon: Icon, label, value }) {
  return (
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-1.5">
        <div className="w-1.5 h-1.5 rounded-full bg-forest-400 pulse-dot" />
        <span className="text-xs text-dark-400">{label}</span>
      </div>
      <span className="text-xs font-semibold text-forest-400">{value}</span>
    </div>
  );
}
`);

// ========== src/components/layout/TopNavBar.jsx ==========
write('src/components/layout/TopNavBar.jsx', `import { useState, useEffect } from 'react';
import { Search, Bell, User, ChevronDown } from 'lucide-react';
import { NOTIFICATIONS } from '../../data/mockData';
import NotificationPanel from '../ui/NotificationPanel';

const PAGE_TITLES = {
  dashboard: 'Dashboard Overview',
  satellite: 'Satellite Monitoring',
  'forest-areas': 'Forest Areas',
  detection: 'Deforestation Detection',
  alerts: 'Alerts',
  evidence: 'Evidence',
  security: 'Security Verification',
  'ai-model': 'AI Model',
  activity: 'System Activity',
  settings: 'Settings',
};

export default function TopNavBar({ activePage }) {
  const [time, setTime] = useState(new Date());
  const [showNotif, setShowNotif] = useState(false);
  const [search, setSearch] = useState('');
  const unread = NOTIFICATIONS.filter(n => !n.read).length;

  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  return (
    <header className="bg-dark-800 border-b border-dark-600 px-4 py-2.5 flex items-center gap-3 flex-shrink-0">
      <div className="flex-shrink-0">
        <div className="text-sm font-bold text-white leading-tight">AI Autonomous Deforestation Detection</div>
        <div className="text-xs text-dark-400">Satellite-Based Forest Monitoring & Automated Alert System</div>
      </div>

      <div className="hidden md:flex items-center gap-1.5 ml-3">
        <span className="text-dark-600">/</span>
        <span className="text-xs font-semibold text-forest-400 bg-forest-950 border border-forest-900 px-2 py-0.5 rounded">
          {PAGE_TITLES[activePage] || 'Dashboard'}
        </span>
      </div>

      <div className="flex-1" />

      <div className="relative hidden lg:block">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-dark-400" />
        <input
          type="text"
          placeholder="Search alerts, areas, scenes..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          className="bg-dark-700 border border-dark-600 rounded-lg pl-9 pr-4 py-1.5 text-xs text-dark-100 placeholder-dark-500 w-56 focus:outline-none focus:border-forest-700"
        />
      </div>

      <div className="hidden xl:flex flex-col items-end flex-shrink-0">
        <span className="text-xs font-mono font-semibold text-forest-400">
          {time.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
        </span>
        <span className="text-xs text-dark-500">
          {time.toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' })}
        </span>
      </div>

      <div className="flex items-center gap-1.5 bg-forest-950 border border-forest-900 px-2.5 py-1 rounded-full">
        <div className="w-1.5 h-1.5 rounded-full bg-forest-400 pulse-dot" />
        <span className="text-xs font-bold text-forest-400">LIVE</span>
      </div>

      <div className="relative flex-shrink-0">
        <button onClick={() => setShowNotif(!showNotif)} className="relative p-2 rounded-lg hover:bg-dark-700 text-dark-400 hover:text-white transition-colors">
          <Bell className="w-4 h-4" />
          {unread > 0 && (
            <span className="absolute -top-0.5 -right-0.5 w-4 h-4 bg-red-500 rounded-full text-xs text-white flex items-center justify-center font-bold leading-none">
              {unread}
            </span>
          )}
        </button>
        {showNotif && <NotificationPanel onClose={() => setShowNotif(false)} />}
      </div>

      <div className="flex items-center gap-2 cursor-pointer hover:bg-dark-700 px-2 py-1.5 rounded-lg transition-colors flex-shrink-0">
        <div className="w-7 h-7 rounded-full bg-forest-800 border border-forest-700 flex items-center justify-center">
          <User className="w-3.5 h-3.5 text-forest-300" />
        </div>
        <div className="hidden md:block">
          <div className="text-xs font-semibold text-white leading-tight">Admin Officer</div>
          <div className="text-xs text-dark-400 leading-tight">Forest Dept.</div>
        </div>
        <ChevronDown className="w-3 h-3 text-dark-500 hidden md:block" />
      </div>
    </header>
  );
}
`);

// ========== src/components/ui/NotificationPanel.jsx ==========
write('src/components/ui/NotificationPanel.jsx', `import { X, AlertTriangle, CheckCircle2, Info } from 'lucide-react';
import { NOTIFICATIONS } from '../../data/mockData';

const typeMap = {
  critical: { icon: AlertTriangle, color: 'text-red-400', dot: 'bg-red-400', bg: 'bg-red-950/40' },
  warning: { icon: AlertTriangle, color: 'text-yellow-400', dot: 'bg-yellow-400', bg: 'bg-yellow-950/40' },
  success: { icon: CheckCircle2, color: 'text-forest-400', dot: 'bg-forest-400', bg: 'bg-forest-950/40' },
  info: { icon: Info, color: 'text-blue-400', dot: 'bg-blue-400', bg: 'bg-blue-950/40' },
};

export default function NotificationPanel({ onClose }) {
  const fmt = ts => new Date(ts).toLocaleString('en-IN', { hour: '2-digit', minute: '2-digit', day: 'numeric', month: 'short' });
  return (
    <div className="absolute right-0 top-full mt-2 w-96 bg-dark-800 border border-dark-600 rounded-xl shadow-2xl z-50 animate-fade-in">
      <div className="flex items-center justify-between px-4 py-3 border-b border-dark-600">
        <h3 className="text-sm font-bold text-white">Notifications</h3>
        <div className="flex items-center gap-2">
          <span className="text-xs text-dark-400">{NOTIFICATIONS.filter(n=>!n.read).length} unread</span>
          <button onClick={onClose} className="p-1 rounded hover:bg-dark-700 text-dark-400 hover:text-white"><X className="w-4 h-4" /></button>
        </div>
      </div>
      <div className="max-h-80 overflow-y-auto divide-y divide-dark-700/50">
        {NOTIFICATIONS.map(notif => {
          const cfg = typeMap[notif.type] || typeMap.info;
          const Icon = cfg.icon;
          return (
            <div key={notif.id} className={\`px-4 py-3 \${notif.read ? 'opacity-70' : cfg.bg} hover:bg-dark-700/50 transition-colors cursor-pointer\`}>
              <div className="flex items-start gap-3">
                <Icon className={\`w-4 h-4 mt-0.5 flex-shrink-0 \${cfg.color}\`} />
                <div className="flex-1 min-w-0">
                  <p className={\`text-xs leading-relaxed \${notif.read ? 'text-dark-300' : 'text-white font-medium'}\`}>{notif.message}</p>
                  <p className="text-xs text-dark-500 mt-0.5">{fmt(notif.timestamp)}</p>
                </div>
                {!notif.read && <div className={\`w-2 h-2 rounded-full flex-shrink-0 mt-1 \${cfg.dot}\`} />}
              </div>
            </div>
          );
        })}
      </div>
      <div className="px-4 py-2.5 border-t border-dark-600 flex justify-between">
        <button className="text-xs text-forest-400 hover:text-forest-300">Mark all as read</button>
        <button className="text-xs text-dark-400 hover:text-dark-300">View all</button>
      </div>
    </div>
  );
}
`);

console.log('\n=== Phase 1: Layout + UI files done ===\n');

// ========== src/components/pages/Dashboard.jsx ==========
write('src/components/pages/Dashboard.jsx', `import { useState } from 'react';
import {
  TreePine, Satellite, AlertTriangle, Bell, AreaChart,
  Cpu, Activity, Play, RotateCcw, CheckCircle2,
  Shield, Lock, Send, Search, FileStack, Calculator, Brain, ChevronRight
} from 'lucide-react';
import { DASHBOARD_STATS, FOREST_AREAS, ALERTS, DEMO_STEPS } from '../../data/mockData';
import { useDemo } from '../../hooks/useDemo';

const ICON_MAP = { Satellite, Cpu, Brain, Search, TreePine, Calculator, FileStack, Lock, ShieldCheck: Shield, Send };

export default function Dashboard({ setActivePage }) {
  const demo = useDemo();

  const stats = [
    { label: 'Monitored Forest Areas', value: DASHBOARD_STATS.monitoredAreas, sub: 'Active areas', icon: TreePine, color: 'text-forest-400', bg: 'bg-forest-950', border: 'border-forest-900' },
    { label: 'Satellite Scenes Processed', value: DASHBOARD_STATS.satelliteScenesProcessed.toLocaleString(), sub: 'Total analyzed', icon: Satellite, color: 'text-blue-400', bg: 'bg-blue-950', border: 'border-blue-900' },
    { label: 'Deforestation Detected', value: DASHBOARD_STATS.deforestationDetected, sub: 'Total events', icon: AlertTriangle, color: 'text-red-400', bg: 'bg-red-950', border: 'border-red-900' },
    { label: 'Active Alerts', value: String(DASHBOARD_STATS.activeAlerts).padStart(2, '0'), sub: 'Require attention', icon: Bell, color: 'text-yellow-400', bg: 'bg-yellow-950', border: 'border-yellow-900' },
    { label: 'Area Affected', value: DASHBOARD_STATS.totalAffectedArea + ' ha', sub: 'Total affected', icon: AreaChart, color: 'text-orange-400', bg: 'bg-orange-950', border: 'border-orange-900' },
    { label: 'AI Confidence', value: DASHBOARD_STATS.averageConfidence + '%', sub: 'Average score', icon: Cpu, color: 'text-purple-400', bg: 'bg-purple-950', border: 'border-purple-900' },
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
          <span className="badge-success"><div className="w-1.5 h-1.5 rounded-full bg-forest-400 pulse-dot" />System Operational</span>
          <span className="badge-danger"><AlertTriangle className="w-3 h-3" />2 Active Detections</span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-6 gap-3">
        {stats.map(s => {
          const Icon = s.icon;
          return (
            <div key={s.label} className={\`bg-dark-800 border \${s.border} rounded-xl p-4 hover:border-opacity-80 transition-all cursor-default\`}>
              <div className={\`w-9 h-9 rounded-lg \${s.bg} border \${s.border} flex items-center justify-center mb-3\`}>
                <Icon className={\`w-4 h-4 \${s.color}\`} />
              </div>
              <div className={\`text-2xl font-black \${s.color}\`}>{s.value}</div>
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
                disabled={demo.isRunning}
                className={\`btn-primary text-xs px-4 py-1.5 \${demo.isRunning ? 'opacity-60 cursor-not-allowed' : ''}\`}
              >
                <Play className="w-3 h-3" />
                {demo.isRunning ? 'Running...' : 'RUN DEMO'}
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
                  <div className={\`step-icon \${
                    status === 'complete' ? 'bg-forest-800 border-forest-600' :
                    status === 'active' ? 'bg-forest-600 border-forest-400 animate-pulse' :
                    'bg-dark-700 border-dark-600'
                  }\`}>
                    {status === 'complete'
                      ? <CheckCircle2 className="w-4 h-4 text-forest-300" />
                      : <StepIcon className={\`w-4 h-4 \${status === 'active' ? 'text-white' : 'text-dark-500'}\`} />}
                  </div>
                  <span className={\`text-xs font-medium leading-tight text-center mt-1 \${
                    status === 'active' ? 'text-forest-300' :
                    status === 'complete' ? 'text-forest-600' : 'text-dark-600'
                  }\`}>{step.label}</span>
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
                <div key={log.id} className={\`text-xs py-1 \${log.status === 'active' ? 'text-forest-400' : 'text-dark-400'}\`}>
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
            {ALERTS.map(alert => (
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
            {FOREST_AREAS.map(area => (
              <div key={area.id} className="flex items-center justify-between p-2.5 bg-dark-700 rounded-lg border border-dark-600 hover:border-dark-500 transition-colors cursor-pointer">
                <div className="flex items-center gap-2">
                  <div className={\`w-2 h-2 rounded-full flex-shrink-0 \${area.status === 'deforestation_detected' ? 'bg-red-400' : area.status === 'monitoring' ? 'bg-yellow-400' : 'bg-forest-400'}\`} />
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
`);

console.log('Dashboard written!');

// ========== src/components/pages/SatelliteMonitoring.jsx ==========
write('src/components/pages/SatelliteMonitoring.jsx', `import { useState } from 'react';
import { Satellite, Cloud, Layers, ChevronLeft, ChevronRight, MapPin, Calendar } from 'lucide-react';
import { SATELLITE_SCENES, FOREST_AREAS } from '../../data/mockData';

export default function SatelliteMonitoring() {
  const [selected, setSelected] = useState(SATELLITE_SCENES[0]);
  const [slider, setSlider] = useState(50);
  const area = FOREST_AREAS.find(a => a.id === selected?.forestAreaId);

  const prevImg = 'https://images.unsplash.com/photo-1448375240586-882707db888b?w=900&h=500&fit=crop&q=80';
  const currImg = 'https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?w=900&h=500&fit=crop&q=80';

  const satColors = { 'Sentinel-2': 'text-blue-400', 'Landsat-9': 'text-purple-400', 'Landsat-8': 'text-orange-400' };

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Satellite Monitoring</h2>
          <p className="text-xs text-dark-400">Sentinel-2 and Landsat 8/9 imagery acquisition and before/after comparison</p>
        </div>
      </div>

      {/* Satellite sources */}
      <div className="grid grid-cols-3 gap-3">
        {['Sentinel-2', 'Landsat-8', 'Landsat-9'].map(sat => (
          <div key={sat} className="card border-dark-600">
            <div className="flex items-center gap-2 mb-2">
              <Satellite className={\`w-4 h-4 \${satColors[sat]}\`} />
              <span className="text-sm font-bold text-white">{sat}</span>
            </div>
            <div className="flex items-center gap-1.5">
              <div className="w-2 h-2 rounded-full bg-forest-400 pulse-dot" />
              <span className="text-xs text-forest-400">Operational</span>
            </div>
          </div>
        ))}
      </div>

      {/* Scene selector */}
      <div className="flex gap-2 flex-wrap">
        {SATELLITE_SCENES.map(s => (
          <button key={s.id} onClick={() => setSelected(s)}
            className={\`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all \${selected?.id === s.id ? 'bg-blue-950 border-blue-700 text-blue-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}\`}>
            <Satellite className="w-3 h-3 inline mr-1" />{s.satellite} — {s.location.split(' - ')[0]}
          </button>
        ))}
      </div>

      {selected && (
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
          <div className="xl:col-span-2 space-y-4">
            {/* Scene Info */}
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-3">Scene Information</h3>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {[
                  { label: 'Satellite', value: selected.satellite },
                  { label: 'Scene ID', value: selected.sceneId.slice(0, 24) + '...' },
                  { label: 'Acquisition Date', value: new Date(selected.acquisitionDate).toLocaleDateString('en-IN') },
                  { label: 'Cloud Coverage', value: selected.cloudCoverage + '%' },
                  { label: 'Resolution', value: selected.resolution },
                  { label: 'Processing', value: selected.processingStatus.toUpperCase() },
                ].map(item => (
                  <div key={item.label} className="bg-dark-700 rounded-lg p-2.5">
                    <div className="text-xs text-dark-400 mb-0.5">{item.label}</div>
                    <div className="text-sm font-semibold text-white">{item.value}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Before/After Comparison */}
            <div className="card">
              <div className="card-header">
                <h3 className="text-sm font-bold text-white">Before / After Comparison</h3>
                <span className="text-xs text-dark-400">Drag slider to compare</span>
              </div>
              <div className="relative overflow-hidden rounded-lg select-none" style={{ height: 300 }}>
                {/* Background = Previous (BEFORE) */}
                <img src={prevImg} alt="Previous" className="absolute inset-0 w-full h-full object-cover" />
                {/* Foreground = Current (AFTER) clipped by slider */}
                <div className="absolute inset-0 overflow-hidden" style={{ width: slider + '%' }}>
                  <img src={currImg} alt="Current" className="absolute inset-0 object-cover"
                    style={{ width: (10000 / slider) + '%', height: '100%', maxWidth: 'none' }} />
                </div>
                {/* Divider */}
                <div className="absolute inset-y-0 flex items-center pointer-events-none" style={{ left: slider + '%', transform: 'translateX(-50%)' }}>
                  <div className="w-0.5 h-full bg-white/70" />
                  <div className="absolute w-8 h-8 bg-white rounded-full shadow-xl flex items-center justify-center">
                    <ChevronLeft className="w-3 h-3 text-dark-800" />
                    <ChevronRight className="w-3 h-3 text-dark-800" />
                  </div>
                </div>
                <div className="absolute top-2 left-3 bg-forest-800/90 text-forest-200 text-xs font-bold px-2 py-0.5 rounded">PREVIOUS</div>
                <div className="absolute top-2 right-3 bg-orange-800/90 text-orange-200 text-xs font-bold px-2 py-0.5 rounded">CURRENT</div>
              </div>
              <input type="range" min="5" max="95" value={slider} onChange={e => setSlider(+e.target.value)}
                className="w-full mt-3 accent-forest-500 cursor-pointer" />
              <div className="grid grid-cols-3 gap-3 mt-3 text-xs text-center">
                <div>
                  <div className="text-dark-400">Previous Date</div>
                  <div className="text-white font-semibold">{new Date(selected.previousDate).toLocaleDateString('en-IN')}</div>
                </div>
                <div>
                  <div className="text-dark-400">Change Detection</div>
                  <div className={\`font-bold \${area?.deforestation ? 'text-red-400' : 'text-forest-400'}\`}>
                    {area?.deforestation ? area.deforestation + '% Loss' : 'No Change'}
                  </div>
                </div>
                <div>
                  <div className="text-dark-400">Current Date</div>
                  <div className="text-white font-semibold">{new Date(selected.acquisitionDate).toLocaleDateString('en-IN')}</div>
                </div>
              </div>
            </div>
          </div>

          {/* Right panel */}
          <div className="space-y-4">
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-3">Forest Area Details</h3>
              <div className="space-y-2 text-xs">
                {[
                  { label: 'Area Name', value: area?.name },
                  { label: 'Location', value: area?.location },
                  { label: 'Coordinates', value: area ? area.coordinates.lat + '°N, ' + area.coordinates.lng + '°E' : '-' },
                  { label: 'Forest Area', value: area ? area.forestArea + ' ha' : '-' },
                  { label: 'Status', value: area?.status?.replace(/_/g, ' ') },
                  { label: 'Last Scan', value: area ? new Date(area.lastScan).toLocaleDateString('en-IN') : '-' },
                ].map(item => (
                  <div key={item.label} className="flex justify-between py-1.5 border-b border-dark-700">
                    <span className="text-dark-400">{item.label}</span>
                    <span className="text-white font-medium text-right">{item.value || '-'}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-3">Previous Scene</h3>
              <div className="space-y-2 text-xs">
                <div className="flex justify-between py-1 border-b border-dark-700">
                  <span className="text-dark-400">Scene ID</span>
                  <span className="text-white font-mono text-xs">{selected.previousSceneId?.slice(0, 20)}...</span>
                </div>
                <div className="flex justify-between py-1 border-b border-dark-700">
                  <span className="text-dark-400">Date</span>
                  <span className="text-white">{new Date(selected.previousDate).toLocaleDateString('en-IN')}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
`);

console.log('Satellite Monitoring written!');

// ========== src/components/pages/ForestAreas.jsx ==========
write('src/components/pages/ForestAreas.jsx', `import { useState } from 'react';
import { TreePine, MapPin, CheckCircle2, Search, AlertTriangle, Eye } from 'lucide-react';
import { FOREST_AREAS } from '../../data/mockData';

const statusCfg = {
  normal: { label: 'Normal', color: 'text-forest-400', bg: 'bg-forest-950', border: 'border-forest-900', dot: 'bg-forest-400' },
  monitoring: { label: 'Monitoring', color: 'text-yellow-400', bg: 'bg-yellow-950', border: 'border-yellow-900', dot: 'bg-yellow-400' },
  deforestation_detected: { label: 'Deforestation Detected', color: 'text-red-400', bg: 'bg-red-950', border: 'border-red-900', dot: 'bg-red-400' },
};

export default function ForestAreas() {
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');

  const filtered = FOREST_AREAS.filter(a => {
    const s = a.name.toLowerCase().includes(search.toLowerCase()) || a.location.toLowerCase().includes(search.toLowerCase());
    const f = filter === 'all' || a.status === filter;
    return s && f;
  });

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Forest Areas</h2>
          <p className="text-xs text-dark-400">{FOREST_AREAS.length} monitored regions across Southern India</p>
        </div>
      </div>

      <div className="flex gap-3 flex-wrap items-center">
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-dark-400" />
          <input type="text" placeholder="Search by name or location..." value={search} onChange={e => setSearch(e.target.value)}
            className="w-full bg-dark-700 border border-dark-600 rounded-lg pl-9 pr-4 py-2 text-sm text-white placeholder-dark-500 focus:outline-none focus:border-forest-700" />
        </div>
        {['all', 'normal', 'monitoring', 'deforestation_detected'].map(f => (
          <button key={f} onClick={() => setFilter(f)}
            className={\`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all \${filter === f ? 'bg-forest-950 border-forest-700 text-forest-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}\`}>
            {f === 'all' ? 'All Areas' : f.replace(/_/g, ' ').replace(/\\b\\w/g, c => c.toUpperCase())}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {filtered.map(area => {
          const cfg = statusCfg[area.status] || statusCfg.normal;
          return (
            <div key={area.id} className={\`card \${cfg.border} hover:shadow-lg transition-all cursor-pointer group\`}>
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-2">
                  <div className={\`w-9 h-9 rounded-lg \${cfg.bg} border \${cfg.border} flex items-center justify-center flex-shrink-0\`}>
                    <TreePine className={\`w-4 h-4 \${cfg.color}\`} />
                  </div>
                  <div>
                    <div className="text-xs text-dark-500 font-mono">{area.id}</div>
                    <div className="text-sm font-bold text-white leading-tight">{area.name.split(' - ')[0]}</div>
                    {area.name.includes(' - ') && <div className="text-xs text-dark-400">{area.name.split(' - ')[1]}</div>}
                  </div>
                </div>
                <div className={\`flex items-center gap-1 px-2 py-0.5 rounded-full \${cfg.bg} border \${cfg.border} flex-shrink-0\`}>
                  <div className={\`w-1.5 h-1.5 rounded-full \${cfg.dot} pulse-dot\`} />
                  <span className={\`text-xs font-semibold \${cfg.color}\`}>{cfg.label}</span>
                </div>
              </div>

              <div className="space-y-1.5 text-xs">
                <div className="flex items-center gap-1.5 text-dark-400">
                  <MapPin className="w-3 h-3 flex-shrink-0" />{area.location}
                </div>
                <div className="font-mono text-dark-500">{area.coordinates.lat}°N, {area.coordinates.lng}°E</div>

                <div className="grid grid-cols-2 gap-2 pt-2 border-t border-dark-700">
                  <div>
                    <span className="text-dark-500">Forest Area</span>
                    <div className="text-white font-semibold">{area.forestArea} ha</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Satellite</span>
                    <div className="text-blue-400 font-semibold">{area.satellite}</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Last Scan</span>
                    <div className="text-white">{new Date(area.lastScan).toLocaleDateString('en-IN')}</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Monitoring</span>
                    <div className="text-forest-400 font-semibold capitalize">{area.monitoringStatus}</div>
                  </div>
                </div>

                {area.deforestation ? (
                  <div className="pt-2 border-t border-dark-700 flex items-center justify-between">
                    <div className="flex items-center gap-1 text-red-400">
                      <AlertTriangle className="w-3 h-3" />
                      <span className="font-semibold">Deforestation: {area.deforestation}%</span>
                    </div>
                    <span className="text-orange-400 font-semibold">{area.affectedArea} ha</span>
                  </div>
                ) : (
                  <div className="pt-2 border-t border-dark-700 flex items-center gap-1 text-forest-500">
                    <CheckCircle2 className="w-3 h-3" />
                    <span>No significant change detected</span>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
`);

console.log('Forest Areas written!');

// ========== src/components/pages/DeforestationDetection.jsx ==========
write('src/components/pages/DeforestationDetection.jsx', `import { useState } from 'react';
import { AlertTriangle, MapPin, Target, ZoomIn, ZoomOut } from 'lucide-react';
import { DETECTIONS, FOREST_AREAS } from '../../data/mockData';

export default function DeforestationDetection() {
  const [sel, setSel] = useState(DETECTIONS[0]);
  const [zoom, setZoom] = useState(1);

  const area = FOREST_AREAS.find(a => a.id === sel?.forestAreaId);
  const det = sel;

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Deforestation Detection</h2>
          <p className="text-xs text-dark-400">CNN + YOLOv8 AI detection results and analysis</p>
        </div>
        <span className="badge-danger"><AlertTriangle className="w-3 h-3" />{DETECTIONS.length} Active Detections</span>
      </div>

      <div className="flex gap-2">
        {DETECTIONS.map(d => (
          <button key={d.id} onClick={() => setSel(d)}
            className={\`px-4 py-2 rounded-lg text-sm font-semibold border transition-all \${sel?.id === d.id ? 'bg-red-950 border-red-700 text-red-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}\`}>
            {d.id}
          </button>
        ))}
      </div>

      {det && (
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
          <div className="xl:col-span-2 space-y-4">
            {/* Status Banner */}
            <div className="p-4 bg-red-950/50 border border-red-800 rounded-xl glow-red">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-10 h-10 rounded-lg bg-red-900/60 border border-red-800 flex items-center justify-center flex-shrink-0">
                  <AlertTriangle className="w-5 h-5 text-red-400" />
                </div>
                <div>
                  <div className="text-lg font-black text-red-400 tracking-wide">DEFORESTATION DETECTED</div>
                  <div className="text-xs text-dark-400">ID: {det.id} · {new Date(det.detectionDate).toLocaleString('en-IN')}</div>
                </div>
                <div className="ml-auto badge-success">Confidence: {det.confidence}%</div>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {[
                  { label: 'Deforestation Ratio', value: det.deforestationRatio + '%', color: 'text-red-400' },
                  { label: 'Affected Area', value: det.affectedArea + ' ha', color: 'text-orange-400' },
                  { label: 'AI Confidence', value: det.confidence + '%', color: 'text-forest-400' },
                  { label: 'AI Architecture', value: det.aiModel, color: 'text-purple-400' },
                ].map(item => (
                  <div key={item.label} className="bg-dark-800/70 rounded-lg p-3">
                    <div className="text-xs text-dark-400 mb-1">{item.label}</div>
                    <div className={\`text-lg font-black \${item.color}\`}>{item.value}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* YOLOv8 Visualization */}
            <div className="card">
              <div className="card-header">
                <h3 className="text-sm font-bold text-white">YOLOv8 Detection Visualization</h3>
                <div className="flex gap-1">
                  <button onClick={() => setZoom(z => Math.min(z + 0.25, 2))} className="p-1.5 bg-dark-700 rounded hover:bg-dark-600 text-dark-300">
                    <ZoomIn className="w-3.5 h-3.5" />
                  </button>
                  <button onClick={() => setZoom(z => Math.max(z - 0.25, 0.5))} className="p-1.5 bg-dark-700 rounded hover:bg-dark-600 text-dark-300">
                    <ZoomOut className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
              <div className="relative bg-dark-900 rounded-lg overflow-hidden" style={{ height: 360 }}>
                <div style={{ transform: \`scale(\${zoom})\`, transformOrigin: 'top left', width: (100/zoom)+'%', height: (100/zoom)+'%' }}>
                  <img src="https://images.unsplash.com/photo-1448375240586-882707db888b?w=800&h=500&fit=crop&q=80"
                    alt="Satellite" className="w-full object-cover" style={{ height: 360 }} />
                  {det.boundingBoxes.map((box, i) => (
                    <div key={i} className="detection-box absolute"
                      style={{ left: box.x, top: box.y, width: box.width, height: box.height }}>
                      <div className="absolute -top-6 left-0 bg-red-600 text-white text-xs px-1.5 py-0.5 rounded font-bold whitespace-nowrap shadow-lg">
                        {box.label} — {box.confidence}%
                      </div>
                    </div>
                  ))}
                </div>
                <div className="absolute bottom-2 left-2 bg-dark-900/80 px-2 py-1 rounded text-xs text-dark-300">
                  Zoom: {Math.round(zoom * 100)}% · {det.boundingBoxes.length} regions detected
                </div>
              </div>
              <div className="mt-3 flex flex-wrap gap-2">
                {det.boundingBoxes.map((box, i) => (
                  <div key={i} className="flex items-center gap-1.5 px-2.5 py-1.5 bg-red-950 border border-red-900 rounded-lg text-xs">
                    <Target className="w-3 h-3 text-red-400" />
                    <span className="text-red-400 font-bold">{box.label}</span>
                    <span className="text-dark-400">{box.confidence}% conf.</span>
                    <span className="text-dark-600">{box.width}×{box.height}px</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right Panel */}
          <div className="space-y-4">
            {/* Ratio Viz */}
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-4">Deforestation Ratio</h3>
              <div className="flex justify-center mb-4">
                <div className="relative w-36 h-36">
                  <svg className="w-36 h-36 -rotate-90" viewBox="0 0 120 120">
                    <circle cx="60" cy="60" r="50" fill="none" stroke="#052e16" strokeWidth="12" />
                    <circle cx="60" cy="60" r="50" fill="none" stroke="#ef4444" strokeWidth="12"
                      strokeDasharray={\`\${2 * Math.PI * 50 * det.deforestationRatio / 100} \${2 * Math.PI * 50}\`}
                      className="transition-all duration-1000" />
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-2xl font-black text-red-400">{det.deforestationRatio}%</span>
                    <span className="text-xs text-dark-500">Forest Loss</span>
                  </div>
                </div>
              </div>
              <div className="space-y-2">
                {[
                  { label: 'Previous Forest Area', value: det.previousForestArea + ' ha', color: 'text-forest-400', bg: 'bg-forest-950' },
                  { label: 'Current Forest Area', value: det.currentForestArea + ' ha', color: 'text-yellow-400', bg: 'bg-yellow-950' },
                  { label: 'Detected Loss', value: det.affectedArea + ' ha', color: 'text-red-400', bg: 'bg-red-950' },
                ].map(item => (
                  <div key={item.label} className={\`flex justify-between items-center px-3 py-2 \${item.bg} rounded-lg\`}>
                    <span className="text-xs text-dark-400">{item.label}</span>
                    <span className={\`text-sm font-bold \${item.color}\`}>{item.value}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Details */}
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-3">Detection Details</h3>
              <div className="space-y-1.5 text-xs">
                {[
                  { label: 'Detection Date', value: new Date(det.detectionDate).toLocaleDateString('en-IN') },
                  { label: 'Satellite', value: det.satellite },
                  { label: 'Scene ID', value: det.sceneId.slice(0, 22) + '...' },
                  { label: 'AI Model', value: det.aiModel },
                  { label: 'Model Version', value: det.modelVersion },
                  { label: 'Alert Status', value: 'Alert Sent ✓' },
                ].map(item => (
                  <div key={item.label} className="flex justify-between py-1.5 border-b border-dark-700">
                    <span className="text-dark-400">{item.label}</span>
                    <span className="text-white font-medium">{item.value}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="card">
              <h3 className="text-sm font-bold text-white mb-2">Location</h3>
              <div className="flex items-start gap-2">
                <MapPin className="w-4 h-4 text-red-400 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="text-sm font-semibold text-white">{area?.name}</div>
                  <div className="text-xs text-dark-400">{area?.location}</div>
                  <div className="text-xs font-mono text-forest-400 mt-1">{det.coordinates.lat}°N, {det.coordinates.lng}°E</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
`);

console.log('Detection page written!');

// ========== src/components/pages/Alerts.jsx ==========
write('src/components/pages/Alerts.jsx', `import { useState } from 'react';
import { AlertTriangle, Shield, Lock, Send, MapPin, Eye, ChevronDown, ChevronUp, CheckCircle2 } from 'lucide-react';
import { ALERTS } from '../../data/mockData';
import { verifySignature } from '../../services/api';

export default function AlertsPage() {
  const [expanded, setExpanded] = useState(null);
  const [verifying, setVerifying] = useState(null);
  const [results, setResults] = useState({});

  const handleVerify = async (id) => {
    setVerifying(id);
    const res = await verifySignature(id);
    setResults(prev => ({ ...prev, [id]: res.data }));
    setVerifying(null);
  };

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Alert Management</h2>
          <p className="text-xs text-dark-400">Automatically generated, encrypted and digitally signed deforestation alerts</p>
        </div>
        <span className="badge-danger"><AlertTriangle className="w-3 h-3" />{ALERTS.length} Alerts Generated</span>
      </div>

      <div className="space-y-4">
        {ALERTS.map(alert => {
          const isExp = expanded === alert.id;
          const vr = results[alert.id];
          return (
            <div key={alert.id} className="card border-dark-600 hover:border-red-950 transition-all">
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-start gap-3">
                  <div className="w-10 h-10 bg-red-950 border border-red-900 rounded-lg flex items-center justify-center flex-shrink-0">
                    <AlertTriangle className="w-5 h-5 text-red-400" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="text-base font-black text-red-400">ALERT #{alert.id}</span>
                      <span className="badge-danger text-xs">DEFORESTATION DETECTED</span>
                    </div>
                    <div className="flex items-center gap-1 mt-0.5">
                      <MapPin className="w-3 h-3 text-dark-400" />
                      <span className="text-xs text-dark-400">{alert.location}</span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span className="badge-success text-xs"><Shield className="w-3 h-3" />Verified</span>
                  <button onClick={() => setExpanded(isExp ? null : alert.id)} className="p-1 rounded hover:bg-dark-700 text-dark-400">
                    {isExp ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-5 gap-2 mb-3">
                {[
                  { label: 'Coordinates', value: alert.coordinates.lat + '°N, ' + alert.coordinates.lng + '°E', color: 'text-white' },
                  { label: 'Deforestation', value: alert.deforestationRatio + '%', color: 'text-red-400' },
                  { label: 'Affected Area', value: alert.affectedArea + ' ha', color: 'text-orange-400' },
                  { label: 'Confidence', value: alert.confidence + '%', color: 'text-forest-400' },
                  { label: 'Satellite', value: alert.satellite, color: 'text-blue-400' },
                ].map(item => (
                  <div key={item.label} className="bg-dark-700 rounded-lg px-3 py-2">
                    <div className="text-xs text-dark-500">{item.label}</div>
                    <div className={\`text-sm font-bold \${item.color}\`}>{item.value}</div>
                  </div>
                ))}
              </div>

              <div className="flex flex-wrap gap-2 mb-3">
                <div className="flex items-center gap-1.5 px-3 py-1.5 bg-blue-950 border border-blue-900 rounded-lg">
                  <Lock className="w-3 h-3 text-blue-400" />
                  <span className="text-xs text-blue-400 font-semibold">{alert.encryption.algorithm} Encrypted</span>
                </div>
                <div className="flex items-center gap-1.5 px-3 py-1.5 bg-forest-950 border border-forest-900 rounded-lg">
                  <Shield className="w-3 h-3 text-forest-400" />
                  <span className="text-xs text-forest-400 font-semibold">Signature: {alert.signature.status.toUpperCase()}</span>
                </div>
                <div className="flex items-center gap-1.5 px-3 py-1.5 bg-forest-950 border border-forest-900 rounded-lg">
                  <Send className="w-3 h-3 text-forest-400" />
                  <span className="text-xs text-forest-400 font-semibold">Delivered to {alert.recipient}</span>
                </div>
              </div>

              <div className="flex flex-wrap gap-2">
                <button className="btn-secondary text-xs py-1.5"><Eye className="w-3 h-3" />View Evidence</button>
                <button className="btn-secondary text-xs py-1.5"><MapPin className="w-3 h-3" />View Location</button>
                <button onClick={() => handleVerify(alert.id)} disabled={verifying === alert.id}
                  className={\`btn-primary text-xs py-1.5 \${verifying === alert.id ? 'opacity-60 cursor-not-allowed' : ''}\`}>
                  <Shield className="w-3 h-3" />
                  {verifying === alert.id ? 'Verifying...' : 'Verify Signature'}
                </button>
              </div>

              {vr && (
                <div className={\`mt-3 p-3 rounded-lg border \${vr.signatureValid ? 'bg-forest-950 border-forest-800' : 'bg-red-950 border-red-800'} animate-fade-in\`}>
                  <div className="space-y-1.5">
                    {[
                      { label: 'Digital Signature Valid', ok: vr.signatureValid },
                      { label: 'Evidence Integrity Verified', ok: vr.integrityVerified },
                      { label: 'Source Authenticated', ok: vr.sourceAuthenticated },
                      { label: 'No Tampering Detected', ok: !vr.tamperingDetected },
                    ].map(item => (
                      <div key={item.label} className="flex items-center gap-2 text-xs">
                        {item.ok ? <CheckCircle2 className="w-3.5 h-3.5 text-forest-400" /> : <AlertTriangle className="w-3.5 h-3.5 text-red-400" />}
                        <span className={item.ok ? 'text-forest-300' : 'text-red-300'}>{item.ok ? '✓' : '✕'} {item.label}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {isExp && (
                <div className="mt-4 pt-4 border-t border-dark-700 grid grid-cols-1 md:grid-cols-2 gap-4 animate-fade-in">
                  <div>
                    <div className="text-xs font-bold text-dark-500 uppercase mb-2">Alert Details</div>
                    {[
                      { label: 'Alert ID', value: alert.id },
                      { label: 'Detection ID', value: alert.detectionId },
                      { label: 'Evidence ID', value: alert.evidenceId },
                      { label: 'Timestamp', value: new Date(alert.timestamp).toLocaleString('en-IN') },
                      { label: 'Sent At', value: new Date(alert.sentAt).toLocaleString('en-IN') },
                    ].map(item => (
                      <div key={item.label} className="flex justify-between py-1 border-b border-dark-700 text-xs">
                        <span className="text-dark-400">{item.label}</span>
                        <span className="text-white font-medium">{item.value}</span>
                      </div>
                    ))}
                  </div>
                  <div>
                    <div className="text-xs font-bold text-dark-500 uppercase mb-2">Security & Delivery</div>
                    {[
                      { label: 'Recipient', value: alert.recipient },
                      { label: 'Email', value: alert.recipientEmail },
                      { label: 'Delivery Status', value: alert.deliveryStatus.toUpperCase() },
                      { label: 'Encryption Key ID', value: alert.encryption.keyId },
                      { label: 'Sig. Algorithm', value: alert.signature.algorithm },
                    ].map(item => (
                      <div key={item.label} className="flex justify-between py-1 border-b border-dark-700 text-xs">
                        <span className="text-dark-400">{item.label}</span>
                        <span className="text-white font-medium">{item.value}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
`);

console.log('Alerts page written!');

// ========== src/components/pages/Evidence.jsx ==========
write('src/components/pages/Evidence.jsx', `import { useState } from 'react';
import { FileText, MapPin, Clock, Satellite, Shield, Lock, ZoomIn, X } from 'lucide-react';
import { EVIDENCE, ALERTS } from '../../data/mockData';

export default function Evidence() {
  const [sel, setSel] = useState(EVIDENCE[0]);
  const [lightbox, setLightbox] = useState(null);
  const ev = sel;
  const alert = ALERTS.find(a => a.evidenceId === ev?.id);

  const images = ev ? [
    { label: 'Previous Satellite Image', src: ev.previousImage, tag: 'BEFORE', date: ev.previousSceneDate, tagColor: 'bg-forest-800 text-forest-200' },
    { label: 'Current Satellite Image', src: ev.currentImage, tag: 'AFTER', date: ev.currentSceneDate, tagColor: 'bg-orange-800 text-orange-200' },
    { label: 'Change Detection Map', src: ev.changeImage, tag: 'CHANGE', date: ev.timestamp, tagColor: 'bg-red-800 text-red-200' },
    { label: 'AI Detection Map', src: ev.detectionMap, tag: 'AI DETECT', date: ev.timestamp, tagColor: 'bg-purple-800 text-purple-200' },
  ] : [];

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Evidence Package</h2>
          <p className="text-xs text-dark-400">Automatically generated, encrypted and signed evidence for each detection event</p>
        </div>
      </div>

      <div className="flex gap-2">
        {EVIDENCE.map(e => (
          <button key={e.id} onClick={() => setSel(e)}
            className={\`px-4 py-2 rounded-lg text-sm font-semibold border transition-all \${sel?.id === e.id ? 'bg-forest-950 border-forest-700 text-forest-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}\`}>
            {e.id}
          </button>
        ))}
      </div>

      {ev && (
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
          <div className="xl:col-span-2 space-y-4">
            {/* Package Header */}
            <div className="card">
              <div className="flex items-center justify-between mb-3">
                <div>
                  <h3 className="text-sm font-bold text-white">Alert Evidence Package</h3>
                  <p className="text-xs text-dark-400">Status: <span className="text-forest-400 font-semibold">Generated Automatically</span></p>
                </div>
                <div className="flex gap-2">
                  <span className="badge-info"><Lock className="w-3 h-3" />AES-256</span>
                  <span className="badge-success"><Shield className="w-3 h-3" />Signed</span>
                </div>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {[
                  { label: 'Evidence ID', value: ev.id },
                  { label: 'Alert ID', value: alert?.id || 'N/A' },
                  { label: 'Generated Date', value: new Date(ev.generatedAt).toLocaleDateString('en-IN') },
                  { label: 'Generated Time', value: new Date(ev.generatedAt).toLocaleTimeString('en-IN') },
                ].map(item => (
                  <div key={item.label} className="bg-dark-700 rounded-lg p-2.5">
                    <div className="text-xs text-dark-400">{item.label}</div>
                    <div className="text-sm font-semibold text-white">{item.value}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Image Grid */}
            <div className="grid grid-cols-2 gap-3">
              {images.map(img => (
                <div key={img.label} className="card cursor-pointer hover:border-forest-800 transition-all group" onClick={() => setLightbox(img)}>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-bold text-white">{img.label}</span>
                    <span className={\`text-xs font-bold px-2 py-0.5 rounded \${img.tagColor}\`}>{img.tag}</span>
                  </div>
                  <div className="relative rounded-lg overflow-hidden" style={{ height: 140 }}>
                    <img src={img.src} alt={img.label} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" />
                    <div className="absolute inset-0 bg-dark-900/0 group-hover:bg-dark-900/20 transition-colors flex items-center justify-center">
                      <ZoomIn className="w-6 h-6 text-white opacity-0 group-hover:opacity-100 transition-opacity" />
                    </div>
                  </div>
                  <div className="text-xs text-dark-500 mt-1.5">{new Date(img.date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Right */}
          <div className="space-y-4">
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-3">Evidence Details</h3>
              <div className="space-y-1.5 text-xs">
                {[
                  { label: 'Location', value: ev.location },
                  { label: 'Coordinates', value: ev.coordinates.lat + '°N, ' + ev.coordinates.lng + '°E' },
                  { label: 'Deforestation Ratio', value: ev.deforestationRatio + '%' },
                  { label: 'Affected Area', value: ev.affectedArea + ' ha' },
                  { label: 'Change %', value: ev.changePercentage + '%' },
                  { label: 'Satellite', value: ev.satellite },
                  { label: 'Timestamp', value: new Date(ev.timestamp).toLocaleString('en-IN') },
                  { label: 'Prev. Scene Date', value: new Date(ev.previousSceneDate).toLocaleDateString('en-IN') },
                  { label: 'Curr. Scene Date', value: new Date(ev.currentSceneDate).toLocaleDateString('en-IN') },
                ].map(item => (
                  <div key={item.label} className="flex justify-between py-1.5 border-b border-dark-700">
                    <span className="text-dark-400">{item.label}</span>
                    <span className="text-white font-medium text-right max-w-[55%]">{item.value}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="card">
              <h3 className="text-sm font-bold text-white mb-3">Security Status</h3>
              {[
                { label: 'Encryption', value: ev.encrypted ? 'AES-256-GCM' : 'None', ok: ev.encrypted },
                { label: 'Digital Signature', value: ev.signed ? 'RSA-4096' : 'None', ok: ev.signed },
                { label: 'Package Status', value: ev.packageStatus.toUpperCase(), ok: true },
              ].map(item => (
                <div key={item.label} className={\`flex justify-between items-center p-2.5 rounded-lg mb-2 \${item.ok ? 'bg-forest-950 border border-forest-900' : 'bg-red-950 border border-red-900'}\`}>
                  <span className="text-xs text-dark-300">{item.label}</span>
                  <span className={\`text-xs font-bold \${item.ok ? 'text-forest-400' : 'text-red-400'}\`}>{item.value}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {lightbox && (
        <div className="fixed inset-0 bg-black/85 z-50 flex items-center justify-center p-4" onClick={() => setLightbox(null)}>
          <div className="max-w-4xl w-full" onClick={e => e.stopPropagation()}>
            <div className="bg-dark-800 border border-dark-600 rounded-xl overflow-hidden">
              <div className="flex items-center justify-between px-4 py-3 border-b border-dark-600">
                <span className="text-sm font-bold text-white">{lightbox.label}</span>
                <button onClick={() => setLightbox(null)} className="p-1 rounded hover:bg-dark-700 text-dark-400 hover:text-white">
                  <X className="w-4 h-4" />
                </button>
              </div>
              <img src={lightbox.src} alt={lightbox.label} className="w-full object-contain max-h-[70vh]" />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
`);

console.log('Evidence page written!');

// ========== src/components/pages/SecurityVerification.jsx ==========
write('src/components/pages/SecurityVerification.jsx', `import { useState } from 'react';
import { Shield, Lock, CheckCircle2, AlertTriangle, Key, Fingerprint, Send, Clock, User } from 'lucide-react';
import { ALERTS } from '../../data/mockData';
import { verifySignature } from '../../services/api';

export default function SecurityVerification() {
  const [selAlert, setSelAlert] = useState(ALERTS[0]);
  const [verifying, setVerifying] = useState(false);
  const [result, setResult] = useState(null);
  const [sending, setSending] = useState(false);
  const [sent, setSent] = useState(false);
  const alert = selAlert;

  const handleVerify = async () => {
    setVerifying(true); setResult(null);
    const res = await verifySignature(alert.id);
    setResult(res.data); setVerifying(false);
  };

  const handleSend = async () => {
    setSending(true);
    await new Promise(r => setTimeout(r, 2000));
    setSending(false); setSent(true);
  };

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Security Verification</h2>
          <p className="text-xs text-dark-400">AES-256 encryption and RSA-4096 digital signature verification</p>
        </div>
        <span className="badge-success"><Shield className="w-3 h-3" />Security Active</span>
      </div>

      <div className="flex gap-2">
        {ALERTS.map(a => (
          <button key={a.id} onClick={() => { setSelAlert(a); setResult(null); setSent(false); }}
            className={\`px-4 py-2 rounded-lg text-sm font-semibold border transition-all \${selAlert?.id === a.id ? 'bg-forest-950 border-forest-700 text-forest-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}\`}>
            {a.id}
          </button>
        ))}
      </div>

      {alert && (
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
          <div className="xl:col-span-2 space-y-4">
            {/* AES-256 */}
            <div className="card">
              <div className="card-header">
                <div className="flex items-center gap-2">
                  <Lock className="w-4 h-4 text-blue-400" />
                  <h3 className="text-sm font-bold text-white">AES-256 Encryption</h3>
                </div>
                <span className="badge-info">ENCRYPTED</span>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3 mb-4">
                {[
                  { label: 'Encryption Status', value: 'Encrypted', color: 'text-blue-400' },
                  { label: 'Algorithm', value: 'AES-256-GCM', color: 'text-blue-400' },
                  { label: 'Evidence Package', value: 'Protected', color: 'text-forest-400' },
                  { label: 'Encryption Key', value: '*** Protected ***', color: 'text-yellow-400' },
                  { label: 'Key ID', value: alert.encryption.keyId, color: 'text-purple-400' },
                  { label: 'Mode', value: 'GCM (Authenticated)', color: 'text-forest-400' },
                ].map(item => (
                  <div key={item.label} className="bg-dark-700 rounded-lg p-3">
                    <div className="text-xs text-dark-400 mb-1">{item.label}</div>
                    <div className={\`text-sm font-semibold \${item.color}\`}>{item.value}</div>
                  </div>
                ))}
              </div>
              <div className="p-3 bg-blue-950/40 border border-blue-900/50 rounded-lg">
                <p className="text-xs text-blue-300 leading-relaxed">
                  The alert evidence package — including satellite imagery, coordinates, detection results, timestamps and metadata —
                  is encrypted using AES-256-GCM before transmission. The encryption key is securely managed and not exposed in this interface.
                </p>
              </div>
            </div>

            {/* Digital Signature */}
            <div className="card">
              <div className="card-header">
                <div className="flex items-center gap-2">
                  <Fingerprint className="w-4 h-4 text-forest-400" />
                  <h3 className="text-sm font-bold text-white">Authority Signature Verification</h3>
                </div>
                <span className="badge-success">VALID</span>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
                {[
                  { label: 'Signature Status', value: 'VALID' },
                  { label: 'Integrity', value: 'Verified' },
                  { label: 'Source Auth.', value: 'Verified' },
                  { label: 'Tampering', value: 'None Detected' },
                ].map(item => (
                  <div key={item.label} className="bg-forest-950 border border-forest-900 rounded-lg p-3">
                    <div className="text-xs text-dark-400 mb-1">{item.label}</div>
                    <div className="text-sm font-bold text-forest-400">{item.value}</div>
                  </div>
                ))}
              </div>
              <div className="p-3 bg-dark-700 rounded-lg mb-4">
                <div className="text-xs text-dark-400 mb-1">Signature Hash ({alert.signature.algorithm})</div>
                <div className="text-xs font-mono text-forest-400 break-all">{alert.signature.signatureHash}</div>
              </div>
              <button onClick={handleVerify} disabled={verifying}
                className={\`w-full btn-primary justify-center py-3 \${verifying ? 'opacity-60 cursor-not-allowed' : ''}\`}>
                <Shield className="w-4 h-4" />
                {verifying ? 'Verifying Signature...' : 'Verify Signature'}
              </button>

              {result && (
                <div className={\`mt-4 p-4 rounded-lg border animate-fade-in \${result.signatureValid ? 'bg-forest-950 border-forest-800' : 'bg-red-950 border-red-800'}\`}>
                  <div className={\`text-sm font-bold mb-3 \${result.signatureValid ? 'text-forest-400' : 'text-red-400'}\`}>
                    {result.signatureValid ? '✓ Verification Successful' : '✕ Verification Failed'}
                  </div>
                  <div className="space-y-2">
                    {[
                      { label: 'Digital Signature Valid', ok: result.signatureValid },
                      { label: 'Evidence Integrity Verified', ok: result.integrityVerified },
                      { label: 'Source Authenticated', ok: result.sourceAuthenticated },
                      { label: 'No Tampering Detected', ok: !result.tamperingDetected },
                    ].map(item => (
                      <div key={item.label} className="flex items-center gap-2">
                        {item.ok ? <CheckCircle2 className="w-4 h-4 text-forest-400" /> : <AlertTriangle className="w-4 h-4 text-red-400" />}
                        <span className={\`text-sm \${item.ok ? 'text-forest-300' : 'text-red-300'}\`}>{item.ok ? '✓' : '✕'} {item.label}</span>
                      </div>
                    ))}
                  </div>
                  <div className="mt-2 text-xs text-dark-400">Verified: {new Date(result.verifiedAt).toLocaleString('en-IN')}</div>
                </div>
              )}
            </div>
          </div>

          {/* Right */}
          <div className="space-y-4">
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-4">Alert Delivery</h3>
              <div className="space-y-3">
                {[
                  { label: 'Recipient', value: alert.recipient, icon: User },
                  { label: 'Status', value: 'Successfully Sent', icon: Send, color: 'text-forest-400' },
                  { label: 'Encryption', value: 'AES-256', icon: Lock, color: 'text-blue-400' },
                  { label: 'Signature', value: 'Verified', icon: Shield, color: 'text-forest-400' },
                  { label: 'Timestamp', value: new Date(alert.sentAt).toLocaleString('en-IN'), icon: Clock },
                ].map(item => {
                  const Icon = item.icon;
                  return (
                    <div key={item.label} className="flex items-start gap-2">
                      <Icon className={\`w-4 h-4 mt-0.5 flex-shrink-0 \${item.color || 'text-dark-400'}\`} />
                      <div>
                        <div className="text-xs text-dark-400">{item.label}</div>
                        <div className={\`text-sm font-semibold \${item.color || 'text-white'}\`}>{item.value}</div>
                      </div>
                    </div>
                  );
                })}
              </div>
              <div className="mt-4 p-3 bg-forest-950 border border-forest-800 rounded-lg flex items-center gap-2">
                <CheckCircle2 className="w-5 h-5 text-forest-400" />
                <span className="text-sm font-bold text-forest-400">✓ Delivered Successfully</span>
              </div>
            </div>

            <div className="card">
              <h3 className="text-sm font-bold text-white mb-2">Resend Alert</h3>
              <p className="text-xs text-dark-400 mb-3">Resend encrypted alert with fresh digital signature.</p>
              <button onClick={handleSend} disabled={sending || sent}
                className={\`w-full btn-primary justify-center py-2.5 \${(sending || sent) ? 'opacity-60 cursor-not-allowed' : ''}\`}>
                <Send className="w-4 h-4" />
                {sending ? 'Sending...' : sent ? '✓ Alert Sent!' : 'Resend Alert'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
`);

console.log('Security Verification written!');

// ========== src/components/pages/AIModel.jsx ==========
write('src/components/pages/AIModel.jsx', `import { Brain, Cpu, Activity } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { AI_MODEL_STATUS } from '../../data/mockData';

export default function AIModel() {
  const m = AI_MODEL_STATUS;
  const metrics = [
    { label: 'Precision', value: m.metrics.precision, color: '#22c55e' },
    { label: 'Recall', value: m.metrics.recall, color: '#4ade80' },
    { label: 'mAP', value: m.metrics.mAP, color: '#86efac' },
    { label: 'F1 Score', value: m.metrics.f1Score, color: '#3b82f6' },
  ];

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">AI Model Monitoring</h2>
          <p className="text-xs text-dark-400">CNN + YOLOv8 architecture — performance metrics and status</p>
        </div>
        <span className="badge-success"><Cpu className="w-3 h-3" />Model Active v{m.version}</span>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {[
          { label: 'Architecture', value: 'CNN + YOLOv8', color: 'text-purple-400' },
          { label: 'Version', value: m.version, color: 'text-white' },
          { label: 'Status', value: m.status.toUpperCase(), color: 'text-forest-400' },
          { label: 'Images Processed', value: m.totalImagesProcessed.toLocaleString(), color: 'text-blue-400' },
          { label: 'Events Detected', value: m.deforestationEventsDetected, color: 'text-red-400' },
          { label: 'Avg Confidence', value: m.averageConfidence + '%', color: 'text-forest-400' },
        ].map(item => (
          <div key={item.label} className="stat-card">
            <div className={\`text-xl font-black \${item.color} mb-1\`}>{item.value}</div>
            <div className="text-xs text-dark-400">{item.label}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card">
          <h3 className="text-sm font-bold text-white mb-4">Performance Metrics</h3>
          <div className="space-y-3">
            {metrics.map(metric => (
              <div key={metric.label}>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-dark-300">{metric.label}</span>
                  <span className="font-bold text-white">{metric.value}%</span>
                </div>
                <div className="w-full h-2 bg-dark-700 rounded-full overflow-hidden">
                  <div className="h-full rounded-full transition-all duration-1000"
                    style={{ width: metric.value + '%', backgroundColor: metric.color }} />
                </div>
              </div>
            ))}
            <div className="pt-2 border-t border-dark-700 flex justify-between text-xs">
              <span className="text-dark-400">Avg. Inference Time</span>
              <span className="text-white font-bold">{m.metrics.averageInferenceTime}s / image</span>
            </div>
          </div>
        </div>

        <div className="card">
          <h3 className="text-sm font-bold text-white mb-4">Monthly Detections (2026)</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={m.monthlyDetections}>
              <XAxis dataKey="month" tick={{ fill: '#64748b', fontSize: 11 }} />
              <YAxis tick={{ fill: '#64748b', fontSize: 11 }} />
              <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px', fontSize: '12px' }} />
              <Bar dataKey="detections" fill="#16a34a" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h3 className="text-sm font-bold text-white mb-4">Confidence Score Distribution</h3>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={m.confidenceDistribution}>
              <XAxis dataKey="range" tick={{ fill: '#64748b', fontSize: 11 }} />
              <YAxis tick={{ fill: '#64748b', fontSize: 11 }} />
              <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px', fontSize: '12px' }} />
              <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h3 className="text-sm font-bold text-white mb-4">Model Architecture</h3>
          <div className="space-y-3">
            {[
              { step: '1', component: 'Input Layer', desc: 'Sentinel-2 / Landsat 8/9 satellite imagery (10m–30m)' },
              { step: '2', component: 'CNN Backbone', desc: 'Deep feature extraction — ResNet50 architecture' },
              { step: '3', component: 'Feature Pyramid Network', desc: 'Multi-scale feature aggregation for detection' },
              { step: '4', component: 'YOLOv8 Detection Head', desc: 'Real-time bounding box prediction & classification' },
              { step: '5', component: 'Post-processing', desc: 'NMS, confidence thresholding, ratio calculation' },
            ].map(item => (
              <div key={item.step} className="flex items-start gap-3">
                <div className="w-6 h-6 rounded-full bg-forest-950 border border-forest-900 flex items-center justify-center text-xs font-bold text-forest-400 flex-shrink-0">{item.step}</div>
                <div>
                  <div className="text-xs font-semibold text-white">{item.component}</div>
                  <div className="text-xs text-dark-400">{item.desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
`);

console.log('AI Model page written!');

// ========== src/components/pages/SystemActivity.jsx ==========
write('src/components/pages/SystemActivity.jsx', `import { Activity, Satellite, Cpu, Brain, Search, TreePine, Calculator, FileStack, Lock, Shield, Send, CheckCircle2 } from 'lucide-react';
import { SYSTEM_ACTIVITY } from '../../data/mockData';

const typeConfig = {
  satellite_received: { icon: Satellite, color: 'text-blue-400', bg: 'bg-blue-950 border-blue-900' },
  preprocessing: { icon: Cpu, color: 'text-purple-400', bg: 'bg-purple-950 border-purple-900' },
  ai_inference: { icon: Brain, color: 'text-indigo-400', bg: 'bg-indigo-950 border-indigo-900' },
  yolo_detection: { icon: Search, color: 'text-yellow-400', bg: 'bg-yellow-950 border-yellow-900' },
  deforestation_detected: { icon: TreePine, color: 'text-red-400', bg: 'bg-red-950 border-red-900' },
  ratio_calculated: { icon: Calculator, color: 'text-orange-400', bg: 'bg-orange-950 border-orange-900' },
  evidence_generated: { icon: FileStack, color: 'text-cyan-400', bg: 'bg-cyan-950 border-cyan-900' },
  encryption: { icon: Lock, color: 'text-blue-400', bg: 'bg-blue-950 border-blue-900' },
  signature_generated: { icon: Shield, color: 'text-forest-400', bg: 'bg-forest-950 border-forest-900' },
  alert_sent: { icon: Send, color: 'text-forest-400', bg: 'bg-forest-950 border-forest-900' },
};

export default function SystemActivity() {
  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">System Activity</h2>
          <p className="text-xs text-dark-400">Complete autonomous pipeline execution timeline — Detection #DT-2026-001</p>
        </div>
        <span className="badge-success"><Activity className="w-3 h-3" />Pipeline Active</span>
      </div>

      <div className="card">
        <h3 className="text-sm font-bold text-white mb-4">Autonomous Detection Pipeline — Full Timeline</h3>
        <div className="space-y-0">
          {SYSTEM_ACTIVITY.map((act, i) => {
            const cfg = typeConfig[act.type] || { icon: Activity, color: 'text-dark-400', bg: 'bg-dark-700 border-dark-600' };
            const Icon = cfg.icon;
            const isLast = i === SYSTEM_ACTIVITY.length - 1;
            return (
              <div key={act.id} className="relative pl-10 pb-6">
                {!isLast && <div className="absolute left-5 top-7 bottom-0 w-px bg-dark-700" />}
                <div className={\`absolute left-0 top-0 w-10 h-10 rounded-full border flex items-center justify-center \${cfg.bg}\`}>
                  <Icon className={\`w-4 h-4 \${cfg.color}\`} />
                </div>
                <div className="flex items-start justify-between gap-4 pt-1">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="text-sm font-semibold text-white">{act.description}</span>
                      <span className="badge-success text-xs"><CheckCircle2 className="w-3 h-3" />Completed</span>
                    </div>
                    <div className="text-xs text-dark-400 mt-1 leading-relaxed">{act.details}</div>
                  </div>
                  <div className="text-xs text-dark-500 font-mono whitespace-nowrap pt-0.5">
                    {new Date(act.timestamp).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
`);

console.log('System Activity written!');

// ========== src/components/pages/Settings.jsx ==========
write('src/components/pages/Settings.jsx', `import { Settings, Server, Bell, Shield, Globe, Save, Key, Database } from 'lucide-react';

export default function SettingsPage() {
  return (
    <div className="space-y-5 animate-fade-in">
      <div>
        <h2 className="text-xl font-bold text-white">System Settings</h2>
        <p className="text-xs text-dark-400">Configure the AI Autonomous Deforestation Detection System</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <Server className="w-4 h-4 text-forest-400" />
            <h3 className="text-sm font-bold text-white">Backend API Configuration</h3>
          </div>
          <div className="space-y-3">
            {[
              { label: 'API Base URL', value: 'http://localhost:8000', type: 'text' },
              { label: 'API Key', value: '••••••••••••••••', type: 'password' },
              { label: 'Timeout (seconds)', value: '30', type: 'number' },
            ].map(item => (
              <div key={item.label}>
                <label className="text-xs text-dark-400 block mb-1">{item.label}</label>
                <input type={item.type} defaultValue={item.value}
                  className="w-full bg-dark-700 border border-dark-600 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-forest-700" />
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <Bell className="w-4 h-4 text-yellow-400" />
            <h3 className="text-sm font-bold text-white">Alert Configuration</h3>
          </div>
          <div className="space-y-3">
            {[
              { label: 'Alert Recipient Email', value: 'alerts@tnforest.gov.in' },
              { label: 'Deforestation Threshold (%)', value: '5' },
              { label: 'Confidence Threshold (%)', value: '85' },
            ].map(item => (
              <div key={item.label}>
                <label className="text-xs text-dark-400 block mb-1">{item.label}</label>
                <input type="text" defaultValue={item.value}
                  className="w-full bg-dark-700 border border-dark-600 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-forest-700" />
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <Shield className="w-4 h-4 text-blue-400" />
            <h3 className="text-sm font-bold text-white">Security Settings</h3>
          </div>
          <div className="space-y-2">
            {[
              { label: 'AES-256 Encryption', enabled: true },
              { label: 'RSA-4096 Digital Signature', enabled: true },
              { label: 'TLS/HTTPS Communication', enabled: true },
              { label: 'Audit Logging', enabled: true },
              { label: 'Tamper Detection', enabled: true },
            ].map(item => (
              <div key={item.label} className="flex items-center justify-between py-2 border-b border-dark-700 last:border-0">
                <span className="text-sm text-dark-300">{item.label}</span>
                <div className={\`w-9 h-5 \${item.enabled ? 'bg-forest-600' : 'bg-dark-600'} rounded-full flex items-center \${item.enabled ? 'justify-end px-0.5' : 'px-0.5'} transition-all\`}>
                  <div className="w-4 h-4 bg-white rounded-full shadow" />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <Globe className="w-4 h-4 text-purple-400" />
            <h3 className="text-sm font-bold text-white">Satellite Sources</h3>
          </div>
          <div className="space-y-2">
            {[
              { name: 'Sentinel-2 (ESA Copernicus)', status: 'Connected', resolution: '10m' },
              { name: 'Landsat-8 (USGS)', status: 'Connected', resolution: '30m' },
              { name: 'Landsat-9 (USGS)', status: 'Connected', resolution: '30m' },
            ].map(sat => (
              <div key={sat.name} className="flex items-center justify-between p-3 bg-dark-700 rounded-lg border border-dark-600">
                <div>
                  <div className="text-sm font-semibold text-white">{sat.name}</div>
                  <div className="text-xs text-dark-400">Resolution: {sat.resolution}</div>
                </div>
                <span className="badge-success text-xs">{sat.status}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="flex justify-end">
        <button className="btn-primary">
          <Save className="w-4 h-4" />Save Settings
        </button>
      </div>
    </div>
  );
}
`);

console.log('Settings written!');
console.log('\n=== ALL FILES WRITTEN SUCCESSFULLY ===');
console.log('Total components created:');
console.log('  Layout: Layout, Sidebar, TopNavBar');
console.log('  UI: NotificationPanel');
console.log('  Pages: Dashboard, SatelliteMonitoring, ForestAreas, DeforestationDetection,');
console.log('         Alerts, Evidence, SecurityVerification, AIModel, SystemActivity, Settings');
