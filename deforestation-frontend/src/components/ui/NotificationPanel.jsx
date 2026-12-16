import { X, AlertTriangle, CheckCircle2, Info } from 'lucide-react';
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
            <div key={notif.id} className={`px-4 py-3 ${notif.read ? 'opacity-70' : cfg.bg} hover:bg-dark-700/50 transition-colors cursor-pointer`}>
              <div className="flex items-start gap-3">
                <Icon className={`w-4 h-4 mt-0.5 flex-shrink-0 ${cfg.color}`} />
                <div className="flex-1 min-w-0">
                  <p className={`text-xs leading-relaxed ${notif.read ? 'text-dark-300' : 'text-white font-medium'}`}>{notif.message}</p>
                  <p className="text-xs text-dark-500 mt-0.5">{fmt(notif.timestamp)}</p>
                </div>
                {!notif.read && <div className={`w-2 h-2 rounded-full flex-shrink-0 mt-1 ${cfg.dot}`} />}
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
