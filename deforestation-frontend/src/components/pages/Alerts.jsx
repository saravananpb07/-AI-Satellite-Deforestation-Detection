import { useState, useEffect } from 'react';
import { AlertTriangle, Shield, Lock, Send, MapPin, Eye, ChevronDown, ChevronUp, CheckCircle2, X, ExternalLink } from 'lucide-react';
import { ALERTS } from '../../data/mockData';
import { getAlerts, verifySignature, IS_PUBLIC_DATA_MODE } from '../../services/api';

export default function AlertsPage({ onViewEvidence }) {
  const [alerts, setAlerts] = useState(IS_PUBLIC_DATA_MODE ? [] : ALERTS);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isLiveDb, setIsLiveDb] = useState(false);
  const [expanded, setExpanded] = useState(null);
  const [verifying, setVerifying] = useState(null);
  const [results, setResults] = useState({});
  const [locationModal, setLocationModal] = useState(null);

  useEffect(() => {
    let active = true;
    getAlerts()
      .then((res) => {
        if (!active) return;
        setAlerts(Array.isArray(res?.data) ? res.data : []);
        setIsLiveDb(Boolean(res?.isDatabase && !res?.isDemo));
        if (res?.error) setError(res.error);
      })
      .catch((err) => {
        if (active) {
          setIsLiveDb(false);
          setError(err?.message || 'Failed to load alerts');
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, []);

  const handleVerify = async (id) => {
    setVerifying(id);
    try {
      const res = await verifySignature(id);
      setResults(prev => ({ ...prev, [id]: res.data }));
    } catch (err) {
      setResults(prev => ({
        ...prev,
        [id]: { signatureValid: false, integrityVerified: false, sourceAuthenticated: false, tamperingDetected: true, message: err?.message || 'Verification failed' },
      }));
    } finally {
      setVerifying(null);
    }
  };

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h2 className="text-xl font-bold text-white">Alert Management</h2>
          <p className="text-xs text-dark-400">Automatically generated, encrypted and digitally signed deforestation alerts</p>
        </div>
        <div className="flex items-center gap-2">
          <span className={IS_PUBLIC_DATA_MODE ? 'badge-info' : isLiveDb ? 'badge-info' : 'badge-warning'}>
            {IS_PUBLIC_DATA_MODE ? 'Public Genuine Mode' : isLiveDb ? 'Live Database' : 'Demo Fallback'}
          </span>
          <span className="badge-danger"><AlertTriangle className="w-3 h-3" />{alerts.length} {IS_PUBLIC_DATA_MODE ? 'Verified Alerts' : 'Alerts Generated'}</span>
        </div>
      </div>

      {loading && <div className="card text-xs text-dark-400">Loading alerts from backend...</div>}
      {error && <div className="card border-yellow-800 text-xs text-yellow-400">Backend unreachable ({error}) — showing demo fallback data.</div>}
      {!loading && alerts.length === 0 && (
        <div className="card text-xs text-dark-400">
          {IS_PUBLIC_DATA_MODE ? 'Zero verified deforestation alerts. Candidate LOSS-0008 was rejected as temporary/seasonal change.' : 'No alerts found.'}
        </div>
      )}

      <div className="space-y-4">
        {alerts.map(alert => {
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
                    <div className={`text-sm font-bold ${item.color}`}>{item.value}</div>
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
                <button
                  onClick={() => alert.evidenceId && onViewEvidence?.(alert.evidenceId)}
                  disabled={!alert.evidenceId}
                  className={`btn-secondary text-xs py-1.5 ${!alert.evidenceId ? 'opacity-50 cursor-not-allowed' : ''}`}>
                  <Eye className="w-3 h-3" />View Evidence
                </button>
                <button
                  onClick={() => alert.coordinates?.lat != null && alert.coordinates?.lng != null && setLocationModal(alert)}
                  disabled={alert.coordinates?.lat == null || alert.coordinates?.lng == null}
                  className={`btn-secondary text-xs py-1.5 ${alert.coordinates?.lat == null ? 'opacity-50 cursor-not-allowed' : ''}`}>
                  <MapPin className="w-3 h-3" />View Location
                </button>
                <button onClick={() => handleVerify(alert.id)} disabled={verifying === alert.id}
                  className={`btn-primary text-xs py-1.5 ${verifying === alert.id ? 'opacity-60 cursor-not-allowed' : ''}`}>
                  <Shield className="w-3 h-3" />
                  {verifying === alert.id ? 'Verifying...' : 'Verify Signature'}
                </button>
              </div>

              {vr && (
                <div className={`mt-3 p-3 rounded-lg border ${vr.signatureValid ? 'bg-forest-950 border-forest-800' : 'bg-red-950 border-red-800'} animate-fade-in`}>
                  <div className="space-y-1.5">
                    {vr.message && (
                      <div className="text-xs font-semibold text-white mb-1">
                        {vr.message}{vr.algorithm ? ` (${vr.algorithm})` : ''}
                      </div>
                    )}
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

      {locationModal && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4" onClick={() => setLocationModal(null)}>
          <div className="bg-dark-800 border border-dark-600 rounded-xl max-w-2xl w-full p-4 space-y-3" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-white">Alert Location — #{locationModal.id}</h3>
                <p className="text-xs text-dark-400">
                  {locationModal.location} ({locationModal.coordinates.lat}°N, {locationModal.coordinates.lng}°E)
                </p>
              </div>
              <button onClick={() => setLocationModal(null)} className="p-1 rounded hover:bg-dark-700 text-dark-400">
                <X className="w-4 h-4" />
              </button>
            </div>
            <iframe
              title={`Map for ${locationModal.id}`}
              className="w-full h-72 rounded-lg border border-dark-700"
              src={`https://www.openstreetmap.org/export/embed.html?bbox=${locationModal.coordinates.lng - 0.03}%2C${locationModal.coordinates.lat - 0.03}%2C${locationModal.coordinates.lng + 0.03}%2C${locationModal.coordinates.lat + 0.03}&layer=mapnik&marker=${locationModal.coordinates.lat}%2C${locationModal.coordinates.lng}`}
            />
            <div className="flex justify-end">
              <a
                href={`https://www.openstreetmap.org/?mlat=${locationModal.coordinates.lat}&mlon=${locationModal.coordinates.lng}#map=14/${locationModal.coordinates.lat}/${locationModal.coordinates.lng}`}
                target="_blank"
                rel="noreferrer"
                className="btn-secondary text-xs py-1.5 inline-flex items-center gap-1.5"
              >
                <ExternalLink className="w-3 h-3" />Open in OpenStreetMap
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
