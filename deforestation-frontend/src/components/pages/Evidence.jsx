import { useState, useEffect } from 'react';
import { FileText, MapPin, Clock, Satellite, Shield, Lock, ZoomIn, X } from 'lucide-react';
import { EVIDENCE, ALERTS } from '../../data/mockData';
import { getAllEvidence, getAlerts, API_BASE_URL, IS_PUBLIC_DATA_MODE } from '../../services/api';

const resolveImageUrl = (url) => {
  if (!url || url.includes('images.unsplash.com')) return null;
  if (url.startsWith('/validated/')) return url;
  return url.startsWith('/') ? `${API_BASE_URL}${url}` : url;
};

export default function Evidence({ initialEvidenceId = null }) {
  const [evidenceList, setEvidenceList] = useState(IS_PUBLIC_DATA_MODE ? [] : EVIDENCE);
  const [alertsList, setAlertsList] = useState(IS_PUBLIC_DATA_MODE ? [] : ALERTS);
  const [sel, setSel] = useState(
    IS_PUBLIC_DATA_MODE ? null : ((initialEvidenceId && EVIDENCE.find(e => e.id === initialEvidenceId)) || EVIDENCE[0])
  );
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isDemoData, setIsDemoData] = useState(true);
  const [lightbox, setLightbox] = useState(null);

  useEffect(() => {
    let active = true;
    Promise.all([getAllEvidence(), getAlerts()])
      .then(([evRes, alRes]) => {
        if (!active) return;
        const items = Array.isArray(evRes?.data) ? evRes.data : [];
        setEvidenceList(items);
        const matched = initialEvidenceId ? items.find(e => e.id === initialEvidenceId) : null;
        setSel(matched || items[0] || null);
        setAlertsList(Array.isArray(alRes?.data) ? alRes.data : []);
        setIsDemoData(Boolean(evRes?.isDemo));
        if (evRes?.isDemo && evRes?.error) setError(evRes.error);
      })
      .catch((err) => {
        if (active) setError(err?.message || 'Failed to load evidence packages');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, []);

  const ev = sel;
  const alert = alertsList.find(a => a.evidenceId === ev?.id);

  const images = ev ? [
    { label: '2020 Sentinel-2 RGB (2020-01-22)', src: resolveImageUrl(ev.previousImage), tag: 'BEFORE', date: ev.previousSceneDate, tagColor: 'bg-forest-800 text-forest-200' },
    { label: '2021 Sentinel-2 RGB (2021-02-02)', src: resolveImageUrl(ev.currentImage), tag: 'AFTER', date: ev.currentSceneDate, tagColor: 'bg-orange-800 text-orange-200' },
    { label: 'SCL-Filtered Temporal Change Map', src: resolveImageUrl(ev.changeImage), tag: 'CHANGE', date: ev.timestamp, tagColor: 'bg-red-800 text-red-200' },
    { label: 'LOSS-0008 Overlay (Phase G2 Audit)', src: resolveImageUrl(ev.detectionMap), tag: 'OVERLAY', date: ev.timestamp, tagColor: 'bg-purple-800 text-purple-200' },
    ...(ev.fiveYearStripImage ? [{ label: '5-Year Persistence RGB Strip (2020–2026)', src: resolveImageUrl(ev.fiveYearStripImage), tag: '5-YR STRIP', date: ev.timestamp, tagColor: 'bg-blue-800 text-blue-200' }] : []),
  ] : [];

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h2 className="text-xl font-bold text-white">Evidence Package</h2>
          <p className="text-xs text-dark-400">
            {IS_PUBLIC_DATA_MODE ? 'Genuine Phase G/G2 & Phase I Sentinel-2 analysis artifacts' : 'Automatically generated, encrypted and signed evidence for each detection event'}
          </p>
        </div>
        <span className={IS_PUBLIC_DATA_MODE ? 'badge-success' : isDemoData ? 'badge-warning' : 'badge-info'}>
          {IS_PUBLIC_DATA_MODE ? 'Public Satellite Data' : isDemoData ? 'Demo Fallback' : 'Live Database'}
        </span>
      </div>

      {loading && <div className="card text-xs text-dark-400">Loading evidence packages from backend...</div>}
      {error && <div className="card border-yellow-800 text-xs text-yellow-400">Backend unreachable ({error}) — showing demo fallback data.</div>}
      {!loading && evidenceList.length === 0 && <div className="card text-xs text-dark-400">No evidence packages available.</div>}

      <div className="flex gap-2 flex-wrap">
        {evidenceList.map(e => {
          const isGenuine = e.evidenceSource === 'satellite_analysis' || e.id === 'EV-2026-001' || e.id === 'LOSS-0008';
          return (
            <button key={e.id} onClick={() => setSel(e)}
              className={`px-4 py-2 rounded-lg text-sm font-semibold border transition-all flex items-center gap-2 ${sel?.id === e.id ? 'bg-forest-950 border-forest-700 text-forest-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}`}>
              <span>{e.id}</span>
              <span className={`text-[10px] px-1.5 py-0.5 rounded font-bold ${isGenuine ? 'bg-forest-900/80 text-forest-300' : 'bg-yellow-950 text-yellow-300'}`}>
                {isGenuine ? 'Sentinel-2' : 'Simulated'}
              </span>
            </button>
          );
        })}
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
                <div className="flex gap-2 flex-wrap">
                  <span className={ev.evidenceSource === 'satellite_analysis' || ev.id === 'EV-2026-001' || ev.id === 'LOSS-0008' ? 'badge-success' : 'badge-warning'}>
                    {ev.evidenceSource === 'satellite_analysis' || ev.id === 'EV-2026-001' || ev.id === 'LOSS-0008' ? 'Genuine Satellite (Phase G/G2/I)' : 'Simulated Demo'}
                  </span>
                  {ev.encrypted && <span className="badge-info"><Lock className="w-3 h-3" />AES-256</span>}
                  {ev.signed && <span className="badge-success"><Shield className="w-3 h-3" />Signed</span>}
                </div>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {[
                  { label: 'Evidence ID', value: ev.id },
                  { label: 'Alert ID', value: ev.alertId || alert?.id || 'N/A' },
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
            {(ev.evidenceSource === 'simulated_demo' || ev.detectionId?.startsWith('DT-DEMO-')) && (
              <div className="card border-yellow-800/70 bg-yellow-950/20 text-xs text-yellow-300">
                Simulated demo evidence ({ev.id}): Before/After panels display synthetic local demonstration images, not genuine satellite imagery. See EV-2026-001 for real Phase G/G2 Sentinel-2 rasters.
              </div>
            )}
            {images.every(i => !i.src) && ev.evidenceSource !== 'simulated_demo' && !ev.detectionId?.startsWith('DT-DEMO-') && (
              <div className="card border-yellow-800/70 bg-yellow-950/20 text-xs text-yellow-300">
                No genuine {ev.satellite} imagery exists locally for {ev.id}. Only Sentinel-2 evidence (EV-2026-001) has local Phase G/G2 satellite rasters.
              </div>
            )}
            <div className="grid grid-cols-2 gap-3">
              {images.map(img => (
                <div key={img.label}
                  className={`card transition-all group ${img.src ? 'cursor-pointer hover:border-forest-800' : 'opacity-80'}`}
                  onClick={() => img.src && setLightbox(img)}>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-bold text-white">{img.label}</span>
                    <span className={`text-xs font-bold px-2 py-0.5 rounded ${img.tagColor}`}>{img.tag}</span>
                  </div>
                  <div className="relative rounded-lg overflow-hidden bg-dark-900 border border-dark-700 flex items-center justify-center" style={{ height: 140 }}>
                    {img.src ? (
                      <>
                        <img src={img.src} alt={img.label} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" />
                        <div className="absolute inset-0 bg-dark-900/0 group-hover:bg-dark-900/20 transition-colors flex items-center justify-center">
                          <ZoomIn className="w-6 h-6 text-white opacity-0 group-hover:opacity-100 transition-opacity" />
                        </div>
                      </>
                    ) : (
                      <span className="text-xs text-dark-400 px-3 text-center">Satellite image unavailable ({ev.satellite})</span>
                    )}
                  </div>
                  <div className="text-xs text-dark-500 mt-1.5">{img.date ? new Date(img.date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' }) : 'N/A'}</div>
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
                  { label: 'Detection ID', value: ev.detectionId || alert?.detectionId || 'N/A' },
                  { label: 'Location', value: ev.location },
                  { label: 'Coordinates', value: ev.coordinates.lat + '°N, ' + ev.coordinates.lng + '°E' },
                  { label: 'Deforestation Ratio', value: ev.deforestationRatio + '%' },
                  { label: 'Affected Area', value: ev.affectedArea + ' ha' },
                  { label: 'Change %', value: ev.changePercentage + '%' },
                  { label: 'Satellite', value: ev.satellite },
                  { label: 'Timestamp', value: ev.timestamp ? new Date(ev.timestamp).toLocaleString('en-IN') : 'N/A' },
                  { label: 'Prev. Scene Date', value: ev.previousSceneDate ? new Date(ev.previousSceneDate).toLocaleDateString('en-IN') : 'N/A' },
                  { label: 'Curr. Scene Date', value: ev.currentSceneDate ? new Date(ev.currentSceneDate).toLocaleDateString('en-IN') : 'N/A' },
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
                { label: 'Encryption', value: ev.encrypted ? 'AES-256-GCM' : (IS_PUBLIC_DATA_MODE ? 'N/A (Static Analysis)' : 'None'), ok: ev.encrypted || IS_PUBLIC_DATA_MODE },
                { label: 'Digital Signature', value: ev.signed ? 'RSA-4096' : (IS_PUBLIC_DATA_MODE ? 'N/A (Static Analysis)' : 'None'), ok: ev.signed || IS_PUBLIC_DATA_MODE },
                { label: 'Package Status', value: (ev.packageStatus || 'N/A').toUpperCase(), ok: true },
              ].map(item => (
                <div key={item.label} className={`flex justify-between items-center p-2.5 rounded-lg mb-2 ${item.ok ? 'bg-forest-950 border border-forest-900' : 'bg-red-950 border border-red-900'}`}>
                  <span className="text-xs text-dark-300">{item.label}</span>
                  <span className={`text-xs font-bold ${item.ok ? 'text-forest-400' : 'text-red-400'}`}>{item.value}</span>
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
