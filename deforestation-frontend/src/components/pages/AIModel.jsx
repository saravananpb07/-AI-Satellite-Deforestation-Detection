import { useState, useEffect } from 'react';
import { Brain, Cpu, Activity } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { AI_MODEL_STATUS } from '../../data/mockData';
import { getModelStatus } from '../../services/api';

export default function AIModel() {
  const [m, setM] = useState(AI_MODEL_STATUS);
  const [loading, setLoading] = useState(true);
  const [isDemoData, setIsDemoData] = useState(true);

  useEffect(() => {
    let active = true;
    getModelStatus()
      .then((res) => {
        if (active && res?.data) {
          setM(res.data);
          setIsDemoData(Boolean(res.isDemo));
        }
      })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  const metrics = [
    { label: 'Precision', value: m.metrics?.precision ?? 0, color: '#22c55e' },
    { label: 'Recall', value: m.metrics?.recall ?? 0, color: '#4ade80' },
    { label: 'IoU / mAP', value: m.metrics?.mAP ?? 0, color: '#86efac' },
    { label: 'Dice / F1 Score', value: m.metrics?.f1Score ?? 0, color: '#3b82f6' },
  ];

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h2 className="text-xl font-bold text-white">AI Model Monitoring</h2>
          <p className="text-xs text-dark-400">{m.architecture || 'ResNet34 U-Net + YOLOv8'} — performance metrics and status</p>
        </div>
        <div className="flex items-center gap-2">
          <span className={isDemoData ? 'badge-warning' : 'badge-info'}>{isDemoData ? 'Demo Fallback' : 'Live Model Status'}</span>
          <span className="badge-success"><Cpu className="w-3 h-3" />Model {m.status?.toUpperCase()} {m.version}</span>
        </div>
      </div>

      {loading && <div className="card text-xs text-dark-400">Loading AI model status...</div>}

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {[
          { label: 'Architecture', value: 'ResNet34 U-Net', color: 'text-purple-400' },
          { label: 'Version', value: m.version, color: 'text-white' },
          { label: 'Status', value: m.status.toUpperCase(), color: 'text-forest-400' },
          { label: 'Images Processed', value: m.totalImagesProcessed.toLocaleString(), color: 'text-blue-400' },
          { label: 'Events Detected', value: m.deforestationEventsDetected, color: 'text-red-400' },
          { label: 'Avg Confidence', value: m.averageConfidence + '%', color: 'text-forest-400' },
        ].map(item => (
          <div key={item.label} className="stat-card">
            <div className={`text-xl font-black ${item.color} mb-1`}>{item.value}</div>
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
