import { Settings, Server, Bell, Shield, Globe, Save, Key, Database } from 'lucide-react';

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
                <div className={`w-9 h-5 ${item.enabled ? 'bg-forest-600' : 'bg-dark-600'} rounded-full flex items-center ${item.enabled ? 'justify-end px-0.5' : 'px-0.5'} transition-all`}>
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
