import { useState, useEffect } from 'react';
import { Activity, Satellite, Cpu, Brain, Search, TreePine, Calculator, FileStack, Lock, Shield, Send, CheckCircle2 } from 'lucide-react';
import { SYSTEM_ACTIVITY } from '../../data/mockData';
import { getSystemActivity } from '../../services/api';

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
  const [activities, setActivities] = useState(SYSTEM_ACTIVITY);
  const [loading, setLoading] = useState(true);
  const [isLiveDb, setIsLiveDb] = useState(false);

  useEffect(() => {
    let active = true;
    getSystemActivity()
      .then((res) => {
        if (!active) return;
        setActivities(Array.isArray(res?.data) ? res.data : []);
        setIsLiveDb(Boolean(res?.isDatabase && !res?.isDemo));
      })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h2 className="text-xl font-bold text-white">System Activity</h2>
          <p className="text-xs text-dark-400">Autonomous pipeline execution timeline</p>
        </div>
        <div className="flex items-center gap-2">
          <span className={isLiveDb ? 'badge-info' : 'badge-warning'}>{isLiveDb ? 'Live Database' : 'Demo Fallback'}</span>
          <span className="badge-success"><Activity className="w-3 h-3" />Pipeline Active</span>
        </div>
      </div>

      {loading && <div className="card text-xs text-dark-400">Loading activity timeline...</div>}

      <div className="card">
        <h3 className="text-sm font-bold text-white mb-4">Autonomous Detection Pipeline — Full Timeline</h3>
        <div className="space-y-0">
          {activities.map((act, i) => {
            const cfg = typeConfig[act.type] || { icon: Activity, color: 'text-dark-400', bg: 'bg-dark-700 border-dark-600' };
            const Icon = cfg.icon;
            const isLast = i === activities.length - 1;
            return (
              <div key={act.id} className="relative pl-10 pb-6">
                {!isLast && <div className="absolute left-5 top-7 bottom-0 w-px bg-dark-700" />}
                <div className={`absolute left-0 top-0 w-10 h-10 rounded-full border flex items-center justify-center ${cfg.bg}`}>
                  <Icon className={`w-4 h-4 ${cfg.color}`} />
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
