import { useState, useEffect } from 'react';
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
