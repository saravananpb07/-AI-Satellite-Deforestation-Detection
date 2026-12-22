import { useState, useEffect } from 'react';
import { Satellite, Cloud, Layers, ChevronLeft, ChevronRight, MapPin, Calendar } from 'lucide-react';
import { SATELLITE_SCENES, FOREST_AREAS } from '../../data/mockData';
import { getSatelliteScenes, getForestAreas, API_BASE_URL, IS_PUBLIC_DATA_MODE, VALIDATED_LAYER_PATHS } from '../../services/api';

const resolveImageUrl = (url) => {
  if (!url || url.includes('images.unsplash.com')) return null;
  return url.startsWith('/') ? `${API_BASE_URL}${url}` : url;
};

export default function SatelliteMonitoring() {
  const [scenes, setScenes] = useState(IS_PUBLIC_DATA_MODE ? [] : SATELLITE_SCENES);
  const [areas, setAreas] = useState(IS_PUBLIC_DATA_MODE ? [] : FOREST_AREAS);
  const [selected, setSelected] = useState(IS_PUBLIC_DATA_MODE ? null : SATELLITE_SCENES[0]);
  const [validated, setValidated] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isDemoData, setIsDemoData] = useState(!IS_PUBLIC_DATA_MODE);
  const [slider, setSlider] = useState(50);

  useEffect(() => {
    let active = true;
    if (IS_PUBLIC_DATA_MODE) {
      fetch('/validated/validated-persistence.json')
        .then((res) => {
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          return res.json();
        })
        .then((data) => {
          if (active) setValidated(data);
        })
        .catch((err) => {
          if (active) setError(err?.message || 'Failed to load validated satellite evidence');
        })
        .finally(() => {
          if (active) setLoading(false);
        });
      return () => { active = false; };
    }
    Promise.all([getSatelliteScenes(), getForestAreas()])
      .then(([scRes, arRes]) => {
        if (!active) return;
        const scList = Array.isArray(scRes?.data) ? scRes.data : [];
        setScenes(scList);
        setSelected(scList[0] || null);
        setAreas(Array.isArray(arRes?.data) ? arRes.data : []);
        setIsDemoData(Boolean(scRes?.isDemo));
        if (scRes?.isDemo && scRes?.error) setError(scRes.error);
      })
      .catch((err) => {
        if (active) setError(err?.message || 'Failed to load satellite scenes');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    if (IS_PUBLIC_DATA_MODE) {
    const publicImages = [
      { title: '2020 Sentinel-2 RGB (2020-01-22)', tag: '2020 RGB', src: VALIDATED_LAYER_PATHS['2020_rgb'] },
      { title: '2021 Sentinel-2 RGB (2021-02-02)', tag: '2021 RGB', src: VALIDATED_LAYER_PATHS['2021_rgb'] },
      { title: 'LOSS-0008 Overlay (Phase G2 Audit)', tag: 'OVERLAY', src: VALIDATED_LAYER_PATHS.loss_0008_overlay },
      { title: 'SCL-Filtered Temporal Change Map', tag: 'CHANGE', src: VALIDATED_LAYER_PATHS.temporal_change },
      { title: '5-Year Persistence RGB Strip (2020–2026)', tag: '5-YR STRIP', src: VALIDATED_LAYER_PATHS.five_year_strip },
    ];

    return (
      <div className="space-y-5 animate-fade-in">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-xl font-bold text-white">Satellite Evidence Viewer</h2>
            <p className="text-xs text-dark-400">Genuine Sentinel-2 L2A Phase G/G2 &amp; Phase I observations for study candidate LOSS-0008</p>
          </div>
          <span className="badge-success">Public Satellite Evidence</span>
        </div>

        {loading && <div className="card text-xs text-dark-400">Loading validated satellite evidence...</div>}
        {error && <div className="card border-red-800 text-xs text-red-400">Unable to load satellite evidence ({error}).</div>}

        {validated && (
          <>
            <div className="card border border-amber-800/70 bg-amber-950/20">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                <div>
                  <div className="text-xs font-semibold text-amber-400 uppercase tracking-wider">Actual Satellite Evidence — Study Candidate</div>
                  <h3 className="text-base font-bold text-white mt-0.5">
                    {validated.candidateId} · {validated.affectedAreaHa} ha · {validated.coordinates.lat}°N, {validated.coordinates.lng}°E
                  </h3>
                </div>
                <span className="px-3 py-1 rounded-full text-xs font-bold bg-amber-900/60 border border-amber-700 text-amber-300">
                  {validated.classification}
                </span>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
                {validated.timeline.map((t) => (
                  <div key={t.year} className="bg-dark-800/80 border border-dark-700 rounded-lg p-2.5 text-xs">
                    <div className="font-bold text-white">{t.year} ({t.observationDate?.slice(0, 10)})</div>
                    <div className="text-forest-400 mt-0.5">Forest Prob: {t.forestProbability}</div>
                    <div className="text-dark-400">NDVI: {t.ndviMean} · Valid: {t.sclValidPct}%</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <h3 className="text-sm font-bold text-white">2020 vs 2021 Sentinel-2 RGB Comparison</h3>
                <span className="text-xs text-dark-400">Drag slider to compare 2020-01-22 and 2021-02-02</span>
              </div>
              <div className="relative overflow-hidden rounded-lg select-none" style={{ height: 300 }}>
                <img src={VALIDATED_LAYER_PATHS['2020_rgb']} alt="2020 Sentinel-2 RGB" className="absolute inset-0 w-full h-full object-cover" />
                <div className="absolute inset-0 overflow-hidden" style={{ width: slider + '%' }}>
                  <img src={VALIDATED_LAYER_PATHS['2021_rgb']} alt="2021 Sentinel-2 RGB" className="absolute inset-0 object-cover"
                    style={{ width: (10000 / slider) + '%', height: '100%', maxWidth: 'none' }} />
                </div>
                <div className="absolute inset-y-0 flex items-center pointer-events-none" style={{ left: slider + '%', transform: 'translateX(-50%)' }}>
                  <div className="w-0.5 h-full bg-white/70" />
                  <div className="absolute w-8 h-8 bg-white rounded-full shadow-xl flex items-center justify-center">
                    <ChevronLeft className="w-3 h-3 text-dark-800" />
                    <ChevronRight className="w-3 h-3 text-dark-800" />
                  </div>
                </div>
                <div className="absolute top-2 left-3 bg-forest-800/90 text-forest-200 text-xs font-bold px-2 py-0.5 rounded">2020-01-22</div>
                <div className="absolute top-2 right-3 bg-orange-800/90 text-orange-200 text-xs font-bold px-2 py-0.5 rounded">2021-02-02</div>
              </div>
              <input type="range" min="5" max="95" value={slider} onChange={e => setSlider(+e.target.value)}
                className="w-full mt-3 accent-forest-500 cursor-pointer" />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {publicImages.map((img) => (
                <div key={img.title} className="card">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-bold text-white">{img.title}</span>
                    <span className="badge-info text-[10px]">{img.tag}</span>
                  </div>
                  <div className="rounded-lg overflow-hidden bg-dark-900 border border-dark-700">
                    <img src={img.src} alt={img.title} className="w-full h-44 object-contain bg-dark-900" />
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    );
  }

  return () => { active = false; };
  }, []);

  const area = areas.find(a => a.id === selected?.forestAreaId);

  const prevImg = resolveImageUrl(selected?.previousImageUrl);
  const currImg = resolveImageUrl(selected?.currentImageUrl);

  const satColors = { 'Sentinel-2': 'text-blue-400', 'Landsat-9': 'text-purple-400', 'Landsat-8': 'text-orange-400' };

  if (IS_PUBLIC_DATA_MODE) {
    const publicImages = [
      { title: '2020 Sentinel-2 RGB (2020-01-22)', tag: '2020 RGB', src: VALIDATED_LAYER_PATHS['2020_rgb'] },
      { title: '2021 Sentinel-2 RGB (2021-02-02)', tag: '2021 RGB', src: VALIDATED_LAYER_PATHS['2021_rgb'] },
      { title: 'LOSS-0008 Overlay (Phase G2 Audit)', tag: 'OVERLAY', src: VALIDATED_LAYER_PATHS.loss_0008_overlay },
      { title: 'SCL-Filtered Temporal Change Map', tag: 'CHANGE', src: VALIDATED_LAYER_PATHS.temporal_change },
      { title: '5-Year Persistence RGB Strip (2020–2026)', tag: '5-YR STRIP', src: VALIDATED_LAYER_PATHS.five_year_strip },
    ];

    return (
      <div className="space-y-5 animate-fade-in">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-xl font-bold text-white">Satellite Evidence Viewer</h2>
            <p className="text-xs text-dark-400">Genuine Sentinel-2 L2A Phase G/G2 &amp; Phase I observations for study candidate LOSS-0008</p>
          </div>
          <span className="badge-success">Public Satellite Evidence</span>
        </div>

        {loading && <div className="card text-xs text-dark-400">Loading validated satellite evidence...</div>}
        {error && <div className="card border-red-800 text-xs text-red-400">Unable to load satellite evidence ({error}).</div>}

        {validated && (
          <>
            <div className="card border border-amber-800/70 bg-amber-950/20">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                <div>
                  <div className="text-xs font-semibold text-amber-400 uppercase tracking-wider">Actual Satellite Evidence — Study Candidate</div>
                  <h3 className="text-base font-bold text-white mt-0.5">
                    {validated.candidateId} · {validated.affectedAreaHa} ha · {validated.coordinates.lat}°N, {validated.coordinates.lng}°E
                  </h3>
                </div>
                <span className="px-3 py-1 rounded-full text-xs font-bold bg-amber-900/60 border border-amber-700 text-amber-300">
                  {validated.classification}
                </span>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
                {validated.timeline.map((t) => (
                  <div key={t.year} className="bg-dark-800/80 border border-dark-700 rounded-lg p-2.5 text-xs">
                    <div className="font-bold text-white">{t.year} ({t.observationDate?.slice(0, 10)})</div>
                    <div className="text-forest-400 mt-0.5">Forest Prob: {t.forestProbability}</div>
                    <div className="text-dark-400">NDVI: {t.ndviMean} · Valid: {t.sclValidPct}%</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <h3 className="text-sm font-bold text-white">2020 vs 2021 Sentinel-2 RGB Comparison</h3>
                <span className="text-xs text-dark-400">Drag slider to compare 2020-01-22 and 2021-02-02</span>
              </div>
              <div className="relative overflow-hidden rounded-lg select-none" style={{ height: 300 }}>
                <img src={VALIDATED_LAYER_PATHS['2020_rgb']} alt="2020 Sentinel-2 RGB" className="absolute inset-0 w-full h-full object-cover" />
                <div className="absolute inset-0 overflow-hidden" style={{ width: slider + '%' }}>
                  <img src={VALIDATED_LAYER_PATHS['2021_rgb']} alt="2021 Sentinel-2 RGB" className="absolute inset-0 object-cover"
                    style={{ width: (10000 / slider) + '%', height: '100%', maxWidth: 'none' }} />
                </div>
                <div className="absolute inset-y-0 flex items-center pointer-events-none" style={{ left: slider + '%', transform: 'translateX(-50%)' }}>
                  <div className="w-0.5 h-full bg-white/70" />
                  <div className="absolute w-8 h-8 bg-white rounded-full shadow-xl flex items-center justify-center">
                    <ChevronLeft className="w-3 h-3 text-dark-800" />
                    <ChevronRight className="w-3 h-3 text-dark-800" />
                  </div>
                </div>
                <div className="absolute top-2 left-3 bg-forest-800/90 text-forest-200 text-xs font-bold px-2 py-0.5 rounded">2020-01-22</div>
                <div className="absolute top-2 right-3 bg-orange-800/90 text-orange-200 text-xs font-bold px-2 py-0.5 rounded">2021-02-02</div>
              </div>
              <input type="range" min="5" max="95" value={slider} onChange={e => setSlider(+e.target.value)}
                className="w-full mt-3 accent-forest-500 cursor-pointer" />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {publicImages.map((img) => (
                <div key={img.title} className="card">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-bold text-white">{img.title}</span>
                    <span className="badge-info text-[10px]">{img.tag}</span>
                  </div>
                  <div className="rounded-lg overflow-hidden bg-dark-900 border border-dark-700">
                    <img src={img.src} alt={img.title} className="w-full h-44 object-contain bg-dark-900" />
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h2 className="text-xl font-bold text-white">Satellite Monitoring</h2>
          <p className="text-xs text-dark-400">Sentinel-2 and Landsat 8/9 imagery acquisition and before/after comparison</p>
        </div>
        <span className={isDemoData ? 'badge-warning' : 'badge-info'}>{isDemoData ? 'Demo Fallback' : 'Live Database'}</span>
      </div>

      {loading && <div className="card text-xs text-dark-400">Loading satellite scenes from backend...</div>}
      {error && <div className="card border-yellow-800 text-xs text-yellow-400">Backend unreachable ({error}) — showing demo fallback data.</div>}
      {!loading && scenes.length === 0 && <div className="card text-xs text-dark-400">No satellite scenes available.</div>}

      {/* Satellite sources */}
      <div className="grid grid-cols-3 gap-3">
        {['Sentinel-2', 'Landsat-8', 'Landsat-9'].map(sat => (
          <div key={sat} className="card border-dark-600">
            <div className="flex items-center gap-2 mb-2">
              <Satellite className={`w-4 h-4 ${satColors[sat]}`} />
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
        {scenes.map(s => (
          <button key={s.id} onClick={() => setSelected(s)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${selected?.id === s.id ? 'bg-blue-950 border-blue-700 text-blue-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}`}>
            <Satellite className="w-3 h-3 inline mr-1" />{s.satellite} — {(s.location || s.sceneId || '').split(' - ')[0]}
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
              {prevImg && currImg ? (
                <>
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
                </>
              ) : (
                <div className="rounded-lg bg-dark-900 border border-dark-700 flex items-center justify-center text-xs text-dark-400" style={{ height: 300 }}>
                  Genuine satellite imagery unavailable for this scene ({selected.satellite}).
                </div>
              )}
              <div className="grid grid-cols-3 gap-3 mt-3 text-xs text-center">
                <div>
                  <div className="text-dark-400">Previous Date</div>
                  <div className="text-white font-semibold">{new Date(selected.previousDate).toLocaleDateString('en-IN')}</div>
                </div>
                <div>
                  <div className="text-dark-400">Change Detection</div>
                  <div className={`font-bold ${area?.deforestation ? 'text-red-400' : 'text-forest-400'}`}>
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
