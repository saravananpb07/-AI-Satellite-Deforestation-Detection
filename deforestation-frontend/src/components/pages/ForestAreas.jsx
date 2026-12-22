import { useState, useEffect } from 'react';
import { TreePine, MapPin, CheckCircle2, Search, AlertTriangle, Eye } from 'lucide-react';
import { FOREST_AREAS } from '../../data/mockData';
import { getForestAreas, IS_PUBLIC_DATA_MODE } from '../../services/api';

const statusCfg = {
  normal: { label: 'Normal', color: 'text-forest-400', bg: 'bg-forest-950', border: 'border-forest-900', dot: 'bg-forest-400' },
  monitoring: { label: 'Monitoring', color: 'text-yellow-400', bg: 'bg-yellow-950', border: 'border-yellow-900', dot: 'bg-yellow-400' },
  deforestation_detected: { label: 'Deforestation Detected', color: 'text-red-400', bg: 'bg-red-950', border: 'border-red-900', dot: 'bg-red-400' },
};

export default function ForestAreas() {
  const [areas, setAreas] = useState(IS_PUBLIC_DATA_MODE ? [] : FOREST_AREAS);
  const [studyCandidate, setStudyCandidate] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isDemoData, setIsDemoData] = useState(!IS_PUBLIC_DATA_MODE);
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    let active = true;
    if (IS_PUBLIC_DATA_MODE) {
      fetch('/validated/validated-persistence.json')
        .then((res) => {
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          return res.json();
        })
        .then((data) => {
          if (active) setStudyCandidate(data);
        })
        .catch((err) => {
          if (active) setError(err?.message || 'Failed to load validated study candidate');
        })
        .finally(() => {
          if (active) setLoading(false);
        });
      return () => { active = false; };
    }
    getForestAreas()
      .then((res) => {
        if (!active) return;
        setAreas(Array.isArray(res?.data) ? res.data : []);
        setIsDemoData(Boolean(res?.isDemo));
        if (res?.isDemo && res?.error) setError(res.error);
      })
      .catch((err) => {
        if (active) setError(err?.message || 'Failed to load forest areas');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    if (IS_PUBLIC_DATA_MODE) {
    return (
      <div className="space-y-5 animate-fade-in">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-xl font-bold text-white">Study Areas &amp; Candidates</h2>
            <p className="text-xs text-dark-400">1 validated study candidate (not a monitored operational forest region)</p>
          </div>
          <span className="badge-success">Public Genuine Mode</span>
        </div>

        {loading && <div className="card text-xs text-dark-400">Loading validated study candidate...</div>}
        {error && <div className="card border-red-800 text-xs text-red-400">Unable to load validated study candidate ({error}).</div>}

        {studyCandidate && (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            <div className="card border-yellow-900">
              <div className="flex items-start justify-between mb-3 gap-2">
                <div className="flex items-center gap-2">
                  <div className="w-9 h-9 rounded-lg bg-yellow-950 border border-yellow-900 flex items-center justify-center flex-shrink-0">
                    <TreePine className="w-4 h-4 text-yellow-400" />
                  </div>
                  <div>
                    <div className="text-xs text-dark-400 font-mono">{studyCandidate.candidateId}</div>
                    <div className="text-sm font-bold text-white leading-tight">Validated Study Candidate</div>
                    <div className="text-xs text-dark-400">Sentinel-2 L2A (Not Operational Region)</div>
                  </div>
                </div>
                <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-yellow-950 border border-yellow-900 text-yellow-400 flex-shrink-0">
                  {studyCandidate.classification}
                </span>
              </div>

              <div className="space-y-1.5 text-xs">
                <div className="flex items-center gap-1.5 text-dark-400">
                  <MapPin className="w-3 h-3 flex-shrink-0" />
                  <span className="font-mono text-white">
                    {studyCandidate.coordinates.lat}°N, {studyCandidate.coordinates.lng}°E
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-2 pt-2 border-t border-dark-700">
                  <div>
                    <span className="text-dark-500">Candidate Area</span>
                    <div className="text-white font-semibold">{studyCandidate.affectedAreaHa} ha</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Observation Count</span>
                    <div className="text-blue-400 font-semibold">{studyCandidate.validObservationCount}</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Persistent Non-Forest</span>
                    <div className="text-forest-400 font-semibold">
                      {studyCandidate.persistentNonForestPixels} / {studyCandidate.totalCandidatePixels} px
                    </div>
                  </div>
                  <div>
                    <span className="text-dark-500">Confirmed Deforestation</span>
                    <div className="text-forest-400 font-semibold">
                      {studyCandidate.isDeforestationConfirmed ? 'Yes' : 'No'}
                    </div>
                  </div>
                </div>

                <div className="pt-2 border-t border-dark-700 flex items-center gap-1 text-yellow-400">
                  <AlertTriangle className="w-3 h-3 flex-shrink-0" />
                  <span>Classification: {studyCandidate.classification}</span>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    );
  }

  return () => { active = false; };
  }, []);

  const filtered = areas.filter(a => {
    const s = (a.name || '').toLowerCase().includes(search.toLowerCase()) || (a.location || '').toLowerCase().includes(search.toLowerCase());
    const f = filter === 'all' || a.status === filter;
    return s && f;
  });

  if (IS_PUBLIC_DATA_MODE) {
    return (
      <div className="space-y-5 animate-fade-in">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-xl font-bold text-white">Study Areas &amp; Candidates</h2>
            <p className="text-xs text-dark-400">1 validated study candidate (not a monitored operational forest region)</p>
          </div>
          <span className="badge-success">Public Genuine Mode</span>
        </div>

        {loading && <div className="card text-xs text-dark-400">Loading validated study candidate...</div>}
        {error && <div className="card border-red-800 text-xs text-red-400">Unable to load validated study candidate ({error}).</div>}

        {studyCandidate && (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            <div className="card border-yellow-900">
              <div className="flex items-start justify-between mb-3 gap-2">
                <div className="flex items-center gap-2">
                  <div className="w-9 h-9 rounded-lg bg-yellow-950 border border-yellow-900 flex items-center justify-center flex-shrink-0">
                    <TreePine className="w-4 h-4 text-yellow-400" />
                  </div>
                  <div>
                    <div className="text-xs text-dark-400 font-mono">{studyCandidate.candidateId}</div>
                    <div className="text-sm font-bold text-white leading-tight">Validated Study Candidate</div>
                    <div className="text-xs text-dark-400">Sentinel-2 L2A (Not Operational Region)</div>
                  </div>
                </div>
                <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-yellow-950 border border-yellow-900 text-yellow-400 flex-shrink-0">
                  {studyCandidate.classification}
                </span>
              </div>

              <div className="space-y-1.5 text-xs">
                <div className="flex items-center gap-1.5 text-dark-400">
                  <MapPin className="w-3 h-3 flex-shrink-0" />
                  <span className="font-mono text-white">
                    {studyCandidate.coordinates.lat}°N, {studyCandidate.coordinates.lng}°E
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-2 pt-2 border-t border-dark-700">
                  <div>
                    <span className="text-dark-500">Candidate Area</span>
                    <div className="text-white font-semibold">{studyCandidate.affectedAreaHa} ha</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Observation Count</span>
                    <div className="text-blue-400 font-semibold">{studyCandidate.validObservationCount}</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Persistent Non-Forest</span>
                    <div className="text-forest-400 font-semibold">
                      {studyCandidate.persistentNonForestPixels} / {studyCandidate.totalCandidatePixels} px
                    </div>
                  </div>
                  <div>
                    <span className="text-dark-500">Confirmed Deforestation</span>
                    <div className="text-forest-400 font-semibold">
                      {studyCandidate.isDeforestationConfirmed ? 'Yes' : 'No'}
                    </div>
                  </div>
                </div>

                <div className="pt-2 border-t border-dark-700 flex items-center gap-1 text-yellow-400">
                  <AlertTriangle className="w-3 h-3 flex-shrink-0" />
                  <span>Classification: {studyCandidate.classification}</span>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h2 className="text-xl font-bold text-white">Forest Areas</h2>
          <p className="text-xs text-dark-400">{areas.length} monitored regions across Southern India</p>
        </div>
        <span className={isDemoData ? 'badge-warning' : 'badge-info'}>{isDemoData ? 'Demo Fallback' : 'Live Database'}</span>
      </div>

      {loading && <div className="card text-xs text-dark-400">Loading monitored forest areas from backend...</div>}
      {error && <div className="card border-yellow-800 text-xs text-yellow-400">Backend unreachable ({error}) — showing demo fallback data.</div>}
      {!loading && filtered.length === 0 && <div className="card text-xs text-dark-400">No forest areas match your filter.</div>}

      <div className="flex gap-3 flex-wrap items-center">
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-dark-400" />
          <input type="text" placeholder="Search by name or location..." value={search} onChange={e => setSearch(e.target.value)}
            className="w-full bg-dark-700 border border-dark-600 rounded-lg pl-9 pr-4 py-2 text-sm text-white placeholder-dark-500 focus:outline-none focus:border-forest-700" />
        </div>
        {['all', 'normal', 'monitoring', 'deforestation_detected'].map(f => (
          <button key={f} onClick={() => setFilter(f)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${filter === f ? 'bg-forest-950 border-forest-700 text-forest-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}`}>
            {f === 'all' ? 'All Areas' : f.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {filtered.map(area => {
          const cfg = statusCfg[area.status] || statusCfg.normal;
          if (IS_PUBLIC_DATA_MODE) {
    return (
      <div className="space-y-5 animate-fade-in">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-xl font-bold text-white">Study Areas &amp; Candidates</h2>
            <p className="text-xs text-dark-400">1 validated study candidate (not a monitored operational forest region)</p>
          </div>
          <span className="badge-success">Public Genuine Mode</span>
        </div>

        {loading && <div className="card text-xs text-dark-400">Loading validated study candidate...</div>}
        {error && <div className="card border-red-800 text-xs text-red-400">Unable to load validated study candidate ({error}).</div>}

        {studyCandidate && (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            <div className="card border-yellow-900">
              <div className="flex items-start justify-between mb-3 gap-2">
                <div className="flex items-center gap-2">
                  <div className="w-9 h-9 rounded-lg bg-yellow-950 border border-yellow-900 flex items-center justify-center flex-shrink-0">
                    <TreePine className="w-4 h-4 text-yellow-400" />
                  </div>
                  <div>
                    <div className="text-xs text-dark-400 font-mono">{studyCandidate.candidateId}</div>
                    <div className="text-sm font-bold text-white leading-tight">Validated Study Candidate</div>
                    <div className="text-xs text-dark-400">Sentinel-2 L2A (Not Operational Region)</div>
                  </div>
                </div>
                <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-yellow-950 border border-yellow-900 text-yellow-400 flex-shrink-0">
                  {studyCandidate.classification}
                </span>
              </div>

              <div className="space-y-1.5 text-xs">
                <div className="flex items-center gap-1.5 text-dark-400">
                  <MapPin className="w-3 h-3 flex-shrink-0" />
                  <span className="font-mono text-white">
                    {studyCandidate.coordinates.lat}°N, {studyCandidate.coordinates.lng}°E
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-2 pt-2 border-t border-dark-700">
                  <div>
                    <span className="text-dark-500">Candidate Area</span>
                    <div className="text-white font-semibold">{studyCandidate.affectedAreaHa} ha</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Observation Count</span>
                    <div className="text-blue-400 font-semibold">{studyCandidate.validObservationCount}</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Persistent Non-Forest</span>
                    <div className="text-forest-400 font-semibold">
                      {studyCandidate.persistentNonForestPixels} / {studyCandidate.totalCandidatePixels} px
                    </div>
                  </div>
                  <div>
                    <span className="text-dark-500">Confirmed Deforestation</span>
                    <div className="text-forest-400 font-semibold">
                      {studyCandidate.isDeforestationConfirmed ? 'Yes' : 'No'}
                    </div>
                  </div>
                </div>

                <div className="pt-2 border-t border-dark-700 flex items-center gap-1 text-yellow-400">
                  <AlertTriangle className="w-3 h-3 flex-shrink-0" />
                  <span>Classification: {studyCandidate.classification}</span>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    );
  }

  return (
            <div key={area.id} className={`card ${cfg.border} hover:shadow-lg transition-all cursor-pointer group`}>
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-2">
                  <div className={`w-9 h-9 rounded-lg ${cfg.bg} border ${cfg.border} flex items-center justify-center flex-shrink-0`}>
                    <TreePine className={`w-4 h-4 ${cfg.color}`} />
                  </div>
                  <div>
                    <div className="text-xs text-dark-500 font-mono">{area.id}</div>
                    <div className="text-sm font-bold text-white leading-tight">{area.name.split(' - ')[0]}</div>
                    {area.name.includes(' - ') && <div className="text-xs text-dark-400">{area.name.split(' - ')[1]}</div>}
                  </div>
                </div>
                <div className={`flex items-center gap-1 px-2 py-0.5 rounded-full ${cfg.bg} border ${cfg.border} flex-shrink-0`}>
                  <div className={`w-1.5 h-1.5 rounded-full ${cfg.dot} pulse-dot`} />
                  <span className={`text-xs font-semibold ${cfg.color}`}>{cfg.label}</span>
                </div>
              </div>

              <div className="space-y-1.5 text-xs">
                <div className="flex items-center gap-1.5 text-dark-400">
                  <MapPin className="w-3 h-3 flex-shrink-0" />{area.location}
                </div>
                <div className="font-mono text-dark-500">{area.coordinates.lat}°N, {area.coordinates.lng}°E</div>

                <div className="grid grid-cols-2 gap-2 pt-2 border-t border-dark-700">
                  <div>
                    <span className="text-dark-500">Forest Area</span>
                    <div className="text-white font-semibold">{area.forestArea} ha</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Satellite</span>
                    <div className="text-blue-400 font-semibold">{area.satellite}</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Last Scan</span>
                    <div className="text-white">{area.lastScan ? new Date(area.lastScan).toLocaleDateString('en-IN') : 'N/A'}</div>
                  </div>
                  <div>
                    <span className="text-dark-500">Monitoring</span>
                    <div className="text-forest-400 font-semibold capitalize">{area.monitoringStatus}</div>
                  </div>
                </div>

                {area.deforestation ? (
                  <div className="pt-2 border-t border-dark-700 flex items-center justify-between">
                    <div className="flex items-center gap-1 text-red-400">
                      <AlertTriangle className="w-3 h-3" />
                      <span className="font-semibold">Deforestation: {area.deforestation}%</span>
                    </div>
                    <span className="text-orange-400 font-semibold">{area.affectedArea} ha</span>
                  </div>
                ) : (
                  <div className="pt-2 border-t border-dark-700 flex items-center gap-1 text-forest-500">
                    <CheckCircle2 className="w-3 h-3" />
                    <span>No significant change detected</span>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
