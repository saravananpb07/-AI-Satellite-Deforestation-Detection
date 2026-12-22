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

// ============ postcss.config.js ============
write('postcss.config.js', `export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}\n`);

// ============ src/main.jsx ============
write('src/main.jsx', `import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)\n`);

// ============ src/App.jsx ============
write('src/App.jsx', `import { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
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
      case 'dashboard': return <Dashboard />;
      case 'satellite': return <SatelliteMonitoring />;
      case 'forest-areas': return <ForestAreas />;
      case 'detection': return <DeforestationDetection />;
      case 'alerts': return <AlertsPage />;
      case 'evidence': return <Evidence />;
      case 'security': return <SecurityVerification />;
      case 'ai-model': return <AIModel />;
      case 'activity': return <SystemActivity />;
      case 'settings': return <Settings />;
      default: return <Dashboard />;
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

export default App;\n`);

// ============ src/components/layout/Layout.jsx ============
write('src/components/layout/Layout.jsx', `import Sidebar from './Sidebar';
import TopNavBar from './TopNavBar';

export default function Layout({ children, activePage, setActivePage }) {
  return (
    <div className="flex h-screen bg-dark-900 overflow-hidden">
      <Sidebar activePage={activePage} setActivePage={setActivePage} />
      <div className="flex flex-col flex-1 overflow-hidden">
        <TopNavBar activePage={activePage} />
        <main className="flex-1 overflow-y-auto p-4 md:p-6">
          {children}
        </main>
      </div>
    </div>
  );
}\n`);

// ============ src/components/layout/Sidebar.jsx ============
write('src/components/layout/Sidebar.jsx', `import { useState } from 'react';
import {
  LayoutDashboard, Satellite, Trees, AlertTriangle, Bell,
  FileText, ShieldCheck, Brain, Activity, Settings,
  Wifi, Zap, Lock, CheckCircle2, ChevronLeft, ChevronRight, TreePine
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
    <aside
      className={\`
        flex flex-col bg-dark-800 border-r border-dark-600 transition-all duration-300
        \${collapsed ? 'w-16' : 'w-64'}
      \`}
    >
      {/* Logo */}
      <div className={\`flex items-center gap-3 px-4 py-4 border-b border-dark-600 \${collapsed ? 'justify-center' : ''}\`}>
        <div className="w-8 h-8 bg-forest-600 rounded-lg flex items-center justify-center flex-shrink-0">
          <TreePine className="w-5 h-5 text-white" />
        </div>
        {!collapsed && (
          <div>
            <div className="text-xs font-bold text-forest-400 leading-tight">FOREST</div>
            <div className="text-xs font-bold text-white leading-tight">GUARDIAN AI</div>
          </div>
        )}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className={\`ml-auto p-1 rounded hover:bg-dark-700 text-dark-300 hover:text-white transition-colors \${collapsed ? 'hidden' : ''}\`}
        >
          <ChevronLeft className="w-4 h-4" />
        </button>
      </div>

      {collapsed && (
        <button
          onClick={() => setCollapsed(false)}
          className="mx-auto mt-2 p-1 rounded hover:bg-dark-700 text-dark-300 hover:text-white transition-colors"
        >
          <ChevronRight className="w-4 h-4" />
        </button>
      )}

      {/* Nav Items */}
      <nav className="flex-1 px-2 py-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activePage === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setActivePage(item.id)}
              className={\`
                sidebar-nav-item w-full
                \${collapsed ? 'justify-center px-2' : ''}
                \${isActive ? 'active' : 'text-dark-300'}
              \`}
              title={collapsed ? item.label : undefined}
            >
              <Icon className={\`w-4 h-4 flex-shrink-0 \${isActive ? 'text-forest-400' : ''}\`} />
              {!collapsed && <span>{item.label}</span>}
            </button>
          );
        })}
      </nav>

      {/* Status Panel */}
      {!collapsed && (
        <div className="p-3 border-t border-dark-600 space-y-2">
          <StatusItem icon={Zap} label="System Status" value="Operational" color="green" />
          <StatusItem icon={Satellite} label="Satellite Data" value="Connected" color="green" />
          <StatusItem icon={Brain} label="AI Engine" value="Active" color="green" />
          <StatusItem icon={Lock} label="Security" value="Protected" color="green" />
        </div>
      )}
    </aside>
  );
}

function StatusItem({ icon: Icon, label, value, color }) {
  const colors = { green: 'text-forest-400', yellow: 'text-yellow-400', red: 'text-red-400' };
  return (
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-1.5">
        <div className={\`w-1.5 h-1.5 rounded-full bg-forest-400 pulse-dot\`} />
        <span className="text-xs text-dark-300">{label}</span>
      </div>
      <span className={\`text-xs font-semibold \${colors[color]}\`}>{value}</span>
    </div>
  );
}\n`);

// ============ src/components/layout/TopNavBar.jsx ============
write('src/components/layout/TopNavBar.jsx', `import { useState, useEffect } from 'react';
import { Search, Bell, User, ChevronDown, Clock } from 'lucide-react';
import { NOTIFICATIONS } from '../../data/mockData';
import NotificationPanel from '../ui/NotificationPanel';

const PAGE_TITLES = {
  dashboard: 'Dashboard',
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
  const [currentTime, setCurrentTime] = useState(new Date());
  const [showNotifications, setShowNotifications] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const unreadCount = NOTIFICATIONS.filter(n => !n.read).length;

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  const formatTime = (date) =>
    date.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  const formatDate = (date) =>
    date.toLocaleDateString('en-IN', { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric' });

  return (
    <header className="bg-dark-800 border-b border-dark-600 px-4 md:px-6 py-3 flex items-center gap-4 flex-shrink-0">
      {/* Title */}
      <div className="flex-shrink-0">
        <h1 className="text-sm font-bold text-white leading-tight">AI Autonomous Deforestation Detection</h1>
        <p className="text-xs text-dark-400">Satellite-Based Forest Monitoring & Automated Alert System</p>
      </div>

      {/* Page breadcrumb */}
      <div className="hidden md:flex items-center gap-2 ml-4">
        <span className="text-dark-500">/</span>
        <span className="text-xs font-semibold text-forest-400 bg-forest-900/50 px-2 py-1 rounded">
          {PAGE_TITLES[activePage] || 'Dashboard'}
        </span>
      </div>

      <div className="flex-1" />

      {/* Search */}
      <div className="relative hidden md:block">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-400" />
        <input
          type="text"
          placeholder="Search alerts, areas, scenes..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="bg-dark-700 border border-dark-500 rounded-lg pl-9 pr-4 py-1.5 text-sm text-dark-100 placeholder-dark-400 w-64 focus:outline-none focus:border-forest-600"
        />
      </div>

      {/* Clock */}
      <div className="hidden lg:flex flex-col items-end">
        <span className="text-xs font-mono font-semibold text-forest-400">{formatTime(currentTime)}</span>
        <span className="text-xs text-dark-400">{formatDate(currentTime)}</span>
      </div>

      {/* Status dot */}
      <div className="flex items-center gap-1.5 bg-forest-900/50 border border-forest-800 px-2 py-1 rounded-full">
        <div className="w-2 h-2 rounded-full bg-forest-400 pulse-dot" />
        <span className="text-xs font-semibold text-forest-400">LIVE</span>
      </div>

      {/* Notifications */}
      <div className="relative">
        <button
          onClick={() => setShowNotifications(!showNotifications)}
          className="relative p-2 rounded-lg hover:bg-dark-700 text-dark-300 hover:text-white transition-colors"
        >
          <Bell className="w-5 h-5" />
          {unreadCount > 0 && (
            <span className="absolute -top-0.5 -right-0.5 w-4 h-4 bg-red-500 rounded-full text-xs text-white flex items-center justify-center font-bold">
              {unreadCount}
            </span>
          )}
        </button>
        {showNotifications && (
          <NotificationPanel onClose={() => setShowNotifications(false)} />
        )}
      </div>

      {/* User Profile */}
      <div className="flex items-center gap-2 cursor-pointer hover:bg-dark-700 px-2 py-1.5 rounded-lg transition-colors">
        <div className="w-7 h-7 rounded-full bg-forest-700 flex items-center justify-center">
          <User className="w-4 h-4 text-forest-300" />
        </div>
        <div className="hidden md:block">
          <div className="text-xs font-semibold text-white">Authority Admin</div>
          <div className="text-xs text-dark-400">Forest Dept.</div>
        </div>
        <ChevronDown className="w-3 h-3 text-dark-400 hidden md:block" />
      </div>
    </header>
  );
}\n`);

// ============ src/components/ui/NotificationPanel.jsx ============
write('src/components/ui/NotificationPanel.jsx', `import { X, AlertTriangle, CheckCircle, Info } from 'lucide-react';
import { NOTIFICATIONS } from '../../data/mockData';

const typeConfig = {
  critical: { icon: AlertTriangle, color: 'text-red-400', bg: 'bg-red-900/20', border: 'border-red-800/50', dot: 'bg-red-400' },
  warning: { icon: AlertTriangle, color: 'text-yellow-400', bg: 'bg-yellow-900/20', border: 'border-yellow-800/50', dot: 'bg-yellow-400' },
  success: { icon: CheckCircle, color: 'text-forest-400', bg: 'bg-forest-900/20', border: 'border-forest-800/50', dot: 'bg-forest-400' },
  info: { icon: Info, color: 'text-blue-400', bg: 'bg-blue-900/20', border: 'border-blue-800/50', dot: 'bg-blue-400' },
};

export default function NotificationPanel({ onClose }) {
  const formatTime = (ts) => {
    const d = new Date(ts);
    return d.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' }) + ' ' + d.toLocaleDateString('en-IN', { month: 'short', day: 'numeric' });
  };

  return (
    <div className="absolute right-0 top-full mt-2 w-96 bg-dark-800 border border-dark-600 rounded-xl shadow-2xl z-50 animate-fade-in">
      <div className="flex items-center justify-between px-4 py-3 border-b border-dark-600">
        <h3 className="text-sm font-bold text-white">Notifications</h3>
        <button onClick={onClose} className="p-1 rounded hover:bg-dark-700 text-dark-400 hover:text-white">
          <X className="w-4 h-4" />
        </button>
      </div>
      <div className="max-h-80 overflow-y-auto divide-y divide-dark-700">
        {NOTIFICATIONS.map((notif) => {
          const cfg = typeConfig[notif.type] || typeConfig.info;
          const Icon = cfg.icon;
          return (
            <div key={notif.id} className={\`px-4 py-3 \${notif.read ? '' : cfg.bg} hover:bg-dark-700 transition-colors cursor-pointer\`}>
              <div className="flex items-start gap-3">
                <Icon className={\`w-4 h-4 mt-0.5 flex-shrink-0 \${cfg.color}\`} />
                <div className="flex-1 min-w-0">
                  <p className={\`text-xs \${notif.read ? 'text-dark-300' : 'text-white font-medium'}\`}>{notif.message}</p>
                  <p className="text-xs text-dark-500 mt-0.5">{formatTime(notif.timestamp)}</p>
                </div>
                {!notif.read && <div className={\`w-2 h-2 rounded-full flex-shrink-0 mt-1 \${cfg.dot}\`} />}
              </div>
            </div>
          );
        })}
      </div>
      <div className="px-4 py-2 border-t border-dark-600">
        <button className="text-xs text-forest-400 hover:text-forest-300">Mark all as read</button>
      </div>
    </div>
  );
}\n`);

console.log('\n=== All layout and UI files written successfully! ===');
