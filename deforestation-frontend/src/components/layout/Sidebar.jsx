import { useState } from 'react';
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
    <aside className={`flex flex-col bg-dark-800 border-r border-dark-600 transition-all duration-300 ${collapsed ? 'w-14' : 'w-60'}`}>
      {/* Logo */}
      <div className={`flex items-center gap-3 px-3 py-4 border-b border-dark-600 ${collapsed ? 'justify-center' : ''}`}>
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
              className={`sidebar-nav-item w-full ${collapsed ? 'justify-center px-2' : ''} ${isActive ? 'active' : 'text-dark-400'}`}
            >
              <Icon className={`w-4 h-4 flex-shrink-0 ${isActive ? 'text-forest-400' : ''}`} />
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
