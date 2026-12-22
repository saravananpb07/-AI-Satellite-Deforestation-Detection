import { useState, useEffect } from 'react';
import { AlertTriangle, CheckCircle2, MapPin, Target, ZoomIn, ZoomOut } from 'lucide-react';
import { DETECTIONS, FOREST_AREAS } from '../../data/mockData';
import { getDetections, getValidatedPersistence, getForestAreas, API_BASE_URL, IS_PUBLIC_DATA_MODE, resolveSatelliteLayerUrl } from '../../services/api';

export default function DeforestationDetection() {
  const [detections, setDetections] = useState(IS_PUBLIC_DATA_MODE ? [] : DETECTIONS);
  const [forestAreas, setForestAreas] = useState(IS_PUBLIC_DATA_MODE ? [] : FOREST_AREAS);
  const [sel, setSel] = useState(IS_PUBLIC_DATA_MODE ? null : DETECTIONS[0]);
  const [zoom, setZoom] = useState(1);
  const [validated, setValidated] = useState(null);
  const [vizLayer, setVizLayer] = useState('loss_0008_overlay');

  useEffect(() => {
    let active = true;
    Promise.all([getValidatedPersistence(), getDetections(), getForestAreas()]).then(([valRes, detRes, areasRes]) => {
      if (!active) return;
      if (valRes?.success && valRes?.data) setValidated(valRes.data);
      if (Array.isArray(detRes?.data) && detRes.data.length > 0) {
        setDetections(detRes.data);
        setSel(detRes.data[0]);
      }
      if (Array.isArray(areasRes?.data) && areasRes.data.length > 0) {
        setForestAreas(areasRes.data);
      }
    });
    return () => { active = false; };
  }, []);

  const area = forestAreas.find(a => a.id === sel?.forestAreaId);
  const det = sel;

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Deforestation Detection</h2>
          <p className="text-xs text-dark-400">CNN + YOLOv8 AI detection results and validated 5-year persistence analysis</p>
        </div>
        <div className="flex items-center gap-2">
          {IS_PUBLIC_DATA_MODE ? (
            <span className="badge-info">Public Genuine Data</span>
          ) : (
            <span className="badge-warning">Demo Sample Detections: {detections.length}</span>
          )}
          {validated && <span className="badge-success"><CheckCircle2 className="w-3 h-3" />Phase I Validated</span>}
        </div>
      </div>

      {validated && (
        <div className="card border border-amber-800/70 bg-amber-950/20">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
            <div>
              <div className="text-xs font-semibold text-amber-400 uppercase tracking-wider">Validated 5-Year Persistence Analysis (Phase I)</div>
              <h3 className="text-base font-bold text-white mt-0.5">
                Candidate {validated.candidateId} · {validated.affectedAreaHa} ha · {validated.coordinates.lat.toFixed(5)}°N, {validated.coordinates.lng.toFixed(5)}°E
              </h3>
            </div>
            <span className="px-3 py-1 rounded-full text-xs font-bold bg-amber-900/60 border border-amber-700 text-amber-300">
              REJECTED — {validated.classification}
            </span>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-3">
            <div className="bg-dark-800/70 rounded-lg p-3">
              <div className="text-xs text-dark-400">Persistent Non-Forest</div>
              <div className="text-lg font-black text-forest-400">{validated.persistentNonForestPixels} / {validated.totalCandidatePixels} px</div>
            </div>
            <div className="bg-dark-800/70 rounded-lg p-3">
              <div className="text-xs text-dark-400">Valid Observations</div>
              <div className="text-lg font-black text-blue-400">{validated.validObservationCount} years</div>
            </div>
            <div className="bg-dark-800/70 rounded-lg p-3">
              <div className="text-xs text-dark-400">2021 Dip → 2026 Recovery</div>
              <div className="text-lg font-black text-amber-300">0.4193 → 0.9723</div>
            </div>
            <div className="bg-dark-800/70 rounded-lg p-3">
              <div className="text-xs text-dark-400">Deforestation Confirmed</div>
              <div className="text-lg font-black text-forest-400">No (Seasonal)</div>
            </div>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 mb-3">
            {validated.timeline.map((t) => (
              <div key={t.year} className="bg-dark-800/80 border border-dark-700 rounded-lg p-2.5 text-xs">
                <div className="font-bold text-white">{t.year} ({t.observationDate?.slice(0, 10)})</div>
                <div className="text-forest-400 mt-0.5">Prob: {(t.forestProbability * 100).toFixed(2)}%</div>
                <div className="text-dark-400">NDVI: {t.ndviMean} · NF: {t.nonForestPixels} px</div>
              </div>
            ))}
          </div>
          <img
            src={validated.evidenceImageUrl?.startsWith('/validated/') ? validated.evidenceImageUrl : `${API_BASE_URL}${validated.evidenceImageUrl}`}
            alt="LOSS-0008 5-year RGB strip (2020, 2021, 2022, 2025, 2026)"
            className="w-full max-w-2xl rounded-lg border border-dark-700"
          />
        </div>
      )}

      {IS_PUBLIC_DATA_MODE && validated && (
        <div className="card">
          <div className="card-header flex-wrap gap-2">
            <div>
              <h3 className="text-sm font-bold text-white">Validated Sentinel-2 & U-Net Evidence Visualization</h3>
              <p className="text-xs text-dark-400">Historical Phase I / G2 ResNet34 U-Net outputs (not live YOLOv8 detections)</p>
            </div>
            <div className="flex items-center gap-1.5 flex-wrap">
              {[
                { key: 'loss_0008_overlay', label: 'LOSS-0008 Overlay' },
                { key: 'temporal_change', label: 'Temporal Change' },
                { key: '2020_rgb', label: '2020 RGB' },
                { key: '2021_rgb', label: '2021 RGB' },
              ].map(opt => (
                <button key={opt.key} onClick={() => setVizLayer(opt.key)}
                  className={`px-2 py-1 rounded text-xs font-semibold border ${vizLayer === opt.key ? 'bg-forest-950 border-forest-700 text-forest-400' : 'bg-dark-700 border-dark-600 text-dark-400'}`}>
                  {opt.label}
                </button>
              ))}
              <button onClick={() => setZoom(z => Math.min(z + 0.25, 2))} className="p-1.5 bg-dark-700 rounded hover:bg-dark-600 text-dark-300">
                <ZoomIn className="w-3.5 h-3.5" />
              </button>
              <button onClick={() => setZoom(z => Math.max(z - 0.25, 0.5))} className="p-1.5 bg-dark-700 rounded hover:bg-dark-600 text-dark-300">
                <ZoomOut className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
          <div className="relative bg-dark-900 rounded-lg overflow-hidden" style={{ height: 360 }}>
            <div style={{ transform: `scale(${zoom})`, transformOrigin: 'top left', width: (100/zoom)+'%', height: (100/zoom)+'%' }}>
              <img
                src={resolveSatelliteLayerUrl(vizLayer)}
                alt={`Validated Sentinel-2 ${vizLayer}`}
                className="w-full h-full object-contain bg-dark-900"
                style={{ height: 360 }}
              />
            </div>
            <div className="absolute bottom-2 left-2 bg-dark-900/85 px-2 py-1 rounded text-xs text-dark-300">
              Zoom: {Math.round(zoom * 100)}% · Phase I/G2 ({validated.candidateId}: {validated.classification})
            </div>
          </div>
        </div>
      )}

      {!IS_PUBLIC_DATA_MODE && (
        <div className="flex gap-2 flex-wrap">
          {detections.map(d => (
            <button key={d.id} onClick={() => setSel(d)}
              className={`px-4 py-2 rounded-lg text-sm font-semibold border transition-all ${sel?.id === d.id ? 'bg-red-950 border-red-700 text-red-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}`}>
              {d.id}
            </button>
          ))}
        </div>
      )}

      {det && (
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
          <div className="xl:col-span-2 space-y-4">
            {/* Status Banner */}
            <div className="p-4 bg-red-950/50 border border-red-800 rounded-xl glow-red">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-10 h-10 rounded-lg bg-red-900/60 border border-red-800 flex items-center justify-center flex-shrink-0">
                  <AlertTriangle className="w-5 h-5 text-red-400" />
                </div>
                <div>
                  <div className="text-lg font-black text-red-400 tracking-wide">DEFORESTATION DETECTED</div>
                  <div className="text-xs text-dark-400">ID: {det.id} · {det.detectionDate ? new Date(det.detectionDate).toLocaleString('en-IN') : 'N/A'}</div>
                </div>
                <div className="ml-auto badge-success">Confidence: {det.confidence}%</div>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {[
                  { label: 'Deforestation Ratio', value: det.deforestationRatio + '%', color: 'text-red-400' },
                  { label: 'Affected Area', value: det.affectedArea + ' ha', color: 'text-orange-400' },
                  { label: 'AI Confidence', value: det.confidence + '%', color: 'text-forest-400' },
                  { label: 'AI Architecture', value: det.aiModel, color: 'text-purple-400' },
                ].map(item => (
                  <div key={item.label} className="bg-dark-800/70 rounded-lg p-3">
                    <div className="text-xs text-dark-400 mb-1">{item.label}</div>
                    <div className={`text-lg font-black ${item.color}`}>{item.value}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Validated U-Net / Sentinel-2 Evidence Visualization */}
            <div className="card">
              <div className="card-header flex-wrap gap-2">
                <div>
                  <h3 className="text-sm font-bold text-white">Validated Sentinel-2 & U-Net Evidence Visualization</h3>
                  <p className="text-xs text-dark-400">Historical Phase I / G2 ResNet34 U-Net outputs (not live YOLOv8 detections)</p>
                </div>
                <div className="flex items-center gap-1.5 flex-wrap">
                  {[
                    { key: 'loss_0008_overlay', label: 'LOSS-0008 Overlay' },
                    { key: 'temporal_change', label: 'Temporal Change' },
                    { key: '2020_rgb', label: '2020 RGB' },
                    { key: '2021_rgb', label: '2021 RGB' },
                  ].map(opt => (
                    <button key={opt.key} onClick={() => setVizLayer(opt.key)}
                      className={`px-2 py-1 rounded text-xs font-semibold border ${vizLayer === opt.key ? 'bg-forest-950 border-forest-700 text-forest-400' : 'bg-dark-700 border-dark-600 text-dark-400'}`}>
                      {opt.label}
                    </button>
                  ))}
                  <button onClick={() => setZoom(z => Math.min(z + 0.25, 2))} className="p-1.5 bg-dark-700 rounded hover:bg-dark-600 text-dark-300">
                    <ZoomIn className="w-3.5 h-3.5" />
                  </button>
                  <button onClick={() => setZoom(z => Math.max(z - 0.25, 0.5))} className="p-1.5 bg-dark-700 rounded hover:bg-dark-600 text-dark-300">
                    <ZoomOut className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
              <div className="relative bg-dark-900 rounded-lg overflow-hidden" style={{ height: 360 }}>
                <div style={{ transform: `scale(${zoom})`, transformOrigin: 'top left', width: (100/zoom)+'%', height: (100/zoom)+'%' }}>
                  {validated ? (
                    <img
                      src={resolveSatelliteLayerUrl(vizLayer)}
                      alt={`Validated Sentinel-2 ${vizLayer}`}
                      className="w-full h-full object-contain bg-dark-900"
                      style={{ height: 360 }}
                    />
                  ) : (
                    <div className="w-full bg-dark-900 border border-dark-700 flex items-center justify-center text-xs text-dark-400 px-4 text-center" style={{ height: 360 }}>
                      Validated Phase I / G2 Sentinel-2 evidence unavailable. Demo sample ({det.id}) has no live YOLOv8 raster attached.
                    </div>
                  )}
                </div>
                <div className="absolute bottom-2 left-2 bg-dark-900/85 px-2 py-1 rounded text-xs text-dark-300">
                  Zoom: {Math.round(zoom * 100)}% · {validated ? `Phase I/G2 (${validated.candidateId}: ${validated.classification})` : `Demo ${det.id}`}
                </div>
              </div>
              <div className="mt-3 text-xs text-dark-400">
                Demo YOLOv8 sample ({det.id}) metadata shown in side panel; no live YOLOv8 raster is attached to demo records.
              </div>
            </div>
          </div>

          {/* Right Panel */}
          <div className="space-y-4">
            {/* Ratio Viz */}
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-4">Deforestation Ratio</h3>
              <div className="flex justify-center mb-4">
                <div className="relative w-36 h-36">
                  <svg className="w-36 h-36 -rotate-90" viewBox="0 0 120 120">
                    <circle cx="60" cy="60" r="50" fill="none" stroke="#052e16" strokeWidth="12" />
                    <circle cx="60" cy="60" r="50" fill="none" stroke="#ef4444" strokeWidth="12"
                      strokeDasharray={`${2 * Math.PI * 50 * det.deforestationRatio / 100} ${2 * Math.PI * 50}`}
                      className="transition-all duration-1000" />
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-2xl font-black text-red-400">{det.deforestationRatio}%</span>
                    <span className="text-xs text-dark-500">Forest Loss</span>
                  </div>
                </div>
              </div>
              <div className="space-y-2">
                {[
                  { label: 'Previous Forest Area', value: det.previousForestArea + ' ha', color: 'text-forest-400', bg: 'bg-forest-950' },
                  { label: 'Current Forest Area', value: det.currentForestArea + ' ha', color: 'text-yellow-400', bg: 'bg-yellow-950' },
                  { label: 'Detected Loss', value: det.affectedArea + ' ha', color: 'text-red-400', bg: 'bg-red-950' },
                ].map(item => (
                  <div key={item.label} className={`flex justify-between items-center px-3 py-2 ${item.bg} rounded-lg`}>
                    <span className="text-xs text-dark-400">{item.label}</span>
                    <span className={`text-sm font-bold ${item.color}`}>{item.value}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Details */}
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-3">Detection Details</h3>
              <div className="space-y-1.5 text-xs">
                {[
                  { label: 'Detection Date', value: det.detectionDate ? new Date(det.detectionDate).toLocaleDateString('en-IN') : 'N/A' },
                  { label: 'Satellite', value: det.satellite },
                  { label: 'Scene ID', value: det.sceneId ? (det.sceneId.length > 22 ? det.sceneId.slice(0, 22) + '...' : det.sceneId) : 'N/A' },
                  { label: 'AI Model', value: det.aiModel },
                  { label: 'Model Version', value: det.modelVersion },
                  { label: 'Alert Status', value: 'Alert Sent ✓' },
                ].map(item => (
                  <div key={item.label} className="flex justify-between py-1.5 border-b border-dark-700">
                    <span className="text-dark-400">{item.label}</span>
                    <span className="text-white font-medium">{item.value}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="card">
              <h3 className="text-sm font-bold text-white mb-2">Location</h3>
              <div className="flex items-start gap-2">
                <MapPin className="w-4 h-4 text-red-400 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="text-sm font-semibold text-white">{area?.name}</div>
                  <div className="text-xs text-dark-400">{area?.location}</div>
                  <div className="text-xs font-mono text-forest-400 mt-1">{det.coordinates.lat}°N, {det.coordinates.lng}°E</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
