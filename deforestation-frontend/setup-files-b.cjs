const fs = require('fs');
const path = require('path');

const base = __dirname;

function write(relPath, content) {
  const fullPath = path.join(base, relPath);
  const dir = path.dirname(fullPath);
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(fullPath, content, 'utf8');
  console.log('Written:', relPath);
}

// ============ src/services/api.js ============
write('src/services/api.js', `import {
  DASHBOARD_STATS, FOREST_AREAS, SATELLITE_SCENES, DETECTIONS,
  ALERTS, EVIDENCE, SYSTEM_STATUS, AI_MODEL_STATUS, SYSTEM_ACTIVITY, NOTIFICATIONS,
} from '../data/mockData';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const USE_MOCK = true;

const delay = (ms) => new Promise((r) => setTimeout(r, ms));

const mock = async (data, ms = 300) => { await delay(ms); return { data, success: true }; };

export const getDashboardStats = () => mock(DASHBOARD_STATS);
export const getSatelliteScenes = () => mock(SATELLITE_SCENES);
export const getSatelliteScene = (id) => mock(SATELLITE_SCENES.find(s => s.id === id));
export const getForestAreas = () => mock(FOREST_AREAS);
export const getForestArea = (id) => mock(FOREST_AREAS.find(a => a.id === id));
export const getDetections = () => mock(DETECTIONS);
export const getDetection = (id) => mock(DETECTIONS.find(d => d.id === id));
export const getAlerts = () => mock(ALERTS);
export const getAlert = (id) => mock(ALERTS.find(a => a.id === id));
export const getEvidence = (id) => mock(EVIDENCE.find(e => e.id === id));
export const getAllEvidence = () => mock(EVIDENCE);
export const getSystemStatus = () => mock(SYSTEM_STATUS);
export const getModelStatus = () => mock(AI_MODEL_STATUS);
export const getSystemActivity = () => mock(SYSTEM_ACTIVITY);
export const getNotifications = () => mock(NOTIFICATIONS);

export const verifySignature = async (alertId) => {
  await delay(1500);
  const alert = ALERTS.find(a => a.id === alertId);
  return { data: { alertId, signatureValid: true, integrityVerified: true, sourceAuthenticated: true, tamperingDetected: false, verifiedAt: new Date().toISOString() }, success: true };
};

export const sendAlert = async (alertId) => {
  await delay(2000);
  return { data: { alertId, status: 'sent', deliveryStatus: 'delivered', sentAt: new Date().toISOString() }, success: true };
};

export const triggerAnalysis = async (payload) => {
  await delay(2000);
  return { data: { jobId: \`JOB-\${Date.now()}\`, status: 'started' }, success: true };
};
`);

// ============ src/data/mockData.js ============
write('src/data/mockData.js', `export const FOREST_AREAS = [
  { id: 'FA-001', name: 'Nilgiri Biosphere Reserve - Zone A', location: 'Tamil Nadu, India', coordinates: { lat: 11.4916, lng: 76.7337 }, forestArea: 124.5, monitoringStatus: 'active', lastScan: '2026-09-23T08:15:00Z', lastChange: '2026-09-20T10:32:00Z', status: 'deforestation_detected', deforestation: 18.7, affectedArea: 23.3, satellite: 'Sentinel-2', alertId: 'DF-2026-001' },
  { id: 'FA-002', name: 'Western Ghats Corridor - Sector 7', location: 'Kerala, India', coordinates: { lat: 10.8505, lng: 76.2711 }, forestArea: 289.2, monitoringStatus: 'active', lastScan: '2026-09-23T09:45:00Z', lastChange: null, status: 'normal', deforestation: null, affectedArea: null, satellite: 'Landsat-9', alertId: null },
  { id: 'FA-003', name: 'Anamalai Tiger Reserve - Buffer Zone', location: 'Tamil Nadu, India', coordinates: { lat: 10.5672, lng: 76.9347 }, forestArea: 178.6, monitoringStatus: 'active', lastScan: '2026-09-23T11:20:00Z', lastChange: '2026-09-22T14:10:00Z', status: 'monitoring', deforestation: null, affectedArea: null, satellite: 'Sentinel-2', alertId: null },
  { id: 'FA-004', name: 'Mudumalai National Park - East Zone', location: 'Tamil Nadu, India', coordinates: { lat: 11.5624, lng: 76.6284 }, forestArea: 203.4, monitoringStatus: 'active', lastScan: '2026-09-23T07:30:00Z', lastChange: '2026-09-19T09:45:00Z', status: 'deforestation_detected', deforestation: 7.3, affectedArea: 14.8, satellite: 'Landsat-8', alertId: 'DF-2026-002' },
  { id: 'FA-005', name: 'Silent Valley National Park', location: 'Kerala, India', coordinates: { lat: 11.078, lng: 76.456 }, forestArea: 152.8, monitoringStatus: 'active', lastScan: '2026-09-23T10:05:00Z', lastChange: null, status: 'normal', deforestation: null, affectedArea: null, satellite: 'Sentinel-2', alertId: null },
  { id: 'FA-006', name: 'Agasthyamalai Biosphere Reserve', location: 'Tamil Nadu/Kerala, India', coordinates: { lat: 8.6279, lng: 77.2141 }, forestArea: 312.1, monitoringStatus: 'active', lastScan: '2026-09-23T06:50:00Z', lastChange: null, status: 'normal', deforestation: null, affectedArea: null, satellite: 'Landsat-9', alertId: null },
];

export const SATELLITE_SCENES = [
  { id: 'S2-001', satellite: 'Sentinel-2', sceneId: 'S2A_MSIL2A_20260923T051751', acquisitionDate: '2026-09-23T05:17:51Z', cloudCoverage: 8.2, resolution: '10m', location: 'Nilgiri Biosphere Reserve - Zone A', coordinates: { lat: 11.4916, lng: 76.7337 }, processingStatus: 'completed', previousSceneId: 'S2A_MSIL2A_20260913T051751', previousDate: '2026-09-13T05:17:51Z', forestAreaId: 'FA-001' },
  { id: 'L9-001', satellite: 'Landsat-9', sceneId: 'LC09_L2SP_144051_20260923', acquisitionDate: '2026-09-23T09:44:00Z', cloudCoverage: 4.1, resolution: '30m', location: 'Western Ghats Corridor - Sector 7', coordinates: { lat: 10.8505, lng: 76.2711 }, processingStatus: 'completed', previousSceneId: 'LC09_L2SP_144051_20260907', previousDate: '2026-09-07T09:44:00Z', forestAreaId: 'FA-002' },
  { id: 'L8-001', satellite: 'Landsat-8', sceneId: 'LC08_L2SP_144052_20260922', acquisitionDate: '2026-09-22T09:41:00Z', cloudCoverage: 12.5, resolution: '30m', location: 'Mudumalai National Park - East Zone', coordinates: { lat: 11.5624, lng: 76.6284 }, processingStatus: 'completed', previousSceneId: 'LC08_L2SP_144052_20260906', previousDate: '2026-09-06T09:41:00Z', forestAreaId: 'FA-004' },
];

export const DETECTIONS = [
  { id: 'DT-2026-001', alertId: 'DF-2026-001', forestAreaId: 'FA-001', detectionDate: '2026-09-23T14:32:15Z', satellite: 'Sentinel-2', sceneId: 'S2A_MSIL2A_20260923T051751', previousSceneId: 'S2A_MSIL2A_20260913T051751', coordinates: { lat: 11.4916, lng: 76.7337 }, deforestationRatio: 18.7, affectedArea: 23.3, totalForestArea: 124.5, previousForestArea: 124.5, currentForestArea: 101.2, confidence: 94.2, aiModel: 'CNN + YOLOv8', modelVersion: 'v1.0', boundingBoxes: [ { x: 152, y: 89, width: 210, height: 180, confidence: 96.1, label: 'Deforestation' }, { x: 380, y: 220, width: 140, height: 120, confidence: 92.4, label: 'Deforestation' }, { x: 55, y: 310, width: 95, height: 85, confidence: 89.7, label: 'Deforestation' } ], status: 'alert_sent' },
  { id: 'DT-2026-002', alertId: 'DF-2026-002', forestAreaId: 'FA-004', detectionDate: '2026-09-23T07:58:00Z', satellite: 'Landsat-8', sceneId: 'LC08_L2SP_144052_20260922', previousSceneId: 'LC08_L2SP_144052_20260906', coordinates: { lat: 11.5624, lng: 76.6284 }, deforestationRatio: 7.3, affectedArea: 14.8, totalForestArea: 203.4, previousForestArea: 203.4, currentForestArea: 188.6, confidence: 91.8, aiModel: 'CNN + YOLOv8', modelVersion: 'v1.0', boundingBoxes: [ { x: 190, y: 130, width: 160, height: 130, confidence: 93.2, label: 'Deforestation' }, { x: 320, y: 280, width: 110, height: 95, confidence: 88.5, label: 'Deforestation' } ], status: 'alert_sent' },
];

export const ALERTS = [
  { id: 'DF-2026-001', detectionId: 'DT-2026-001', forestAreaId: 'FA-001', timestamp: '2026-09-23T14:32:15Z', location: 'Nilgiri Biosphere Reserve - Zone A', coordinates: { lat: 11.4916, lng: 76.7337 }, satellite: 'Sentinel-2', deforestationRatio: 18.7, affectedArea: 23.3, confidence: 94.2, status: 'sent', deliveryStatus: 'delivered', recipient: 'Tamil Nadu Forest Department', recipientEmail: 'alerts@tnforest.gov.in', encryption: { algorithm: 'AES-256', status: 'encrypted', keyId: 'KEY-2026-0923-001' }, signature: { status: 'valid', algorithm: 'RSA-4096', integrity: 'verified', sourceAuthenticated: true, tamperingDetected: false, signatureHash: 'a7f3c91e2b84d5f6e9c1a2b3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2' }, evidenceId: 'EV-2026-001', sentAt: '2026-09-23T14:32:45Z' },
  { id: 'DF-2026-002', detectionId: 'DT-2026-002', forestAreaId: 'FA-004', timestamp: '2026-09-23T08:10:00Z', location: 'Mudumalai National Park - East Zone', coordinates: { lat: 11.5624, lng: 76.6284 }, satellite: 'Landsat-8', deforestationRatio: 7.3, affectedArea: 14.8, confidence: 91.8, status: 'sent', deliveryStatus: 'delivered', recipient: 'Tamil Nadu Forest Department', recipientEmail: 'alerts@tnforest.gov.in', encryption: { algorithm: 'AES-256', status: 'encrypted', keyId: 'KEY-2026-0923-002' }, signature: { status: 'valid', algorithm: 'RSA-4096', integrity: 'verified', sourceAuthenticated: true, tamperingDetected: false, signatureHash: 'b8e4d02f3c95e6f7g0h1i2j3k4l5m6n7o8p9q0r1s2t3u4v5w6x7y8z9a0b1c2' }, evidenceId: 'EV-2026-002', sentAt: '2026-09-23T08:10:30Z' },
];

export const EVIDENCE = [
  { id: 'EV-2026-001', alertId: 'DF-2026-001', generatedAt: '2026-09-23T14:32:20Z', previousImage: 'https://images.unsplash.com/photo-1440342359743-84fcb8c21f21?w=600&h=400&fit=crop&q=80', currentImage: 'https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?w=600&h=400&fit=crop&q=80', changeImage: 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&h=400&fit=crop&q=80', detectionMap: 'https://images.unsplash.com/photo-1476610182048-b716b8518aae?w=600&h=400&fit=crop&q=80', location: 'Nilgiri Biosphere Reserve - Zone A', coordinates: { lat: 11.4916, lng: 76.7337 }, deforestationRatio: 18.7, affectedArea: 23.3, timestamp: '2026-09-23T14:32:15Z', satellite: 'Sentinel-2', previousSceneDate: '2026-09-13T05:17:51Z', currentSceneDate: '2026-09-23T05:17:51Z', changePercentage: 18.7, packageStatus: 'generated', encrypted: true, signed: true },
  { id: 'EV-2026-002', alertId: 'DF-2026-002', generatedAt: '2026-09-23T08:10:05Z', previousImage: 'https://images.unsplash.com/photo-1448375240586-882707db888b?w=600&h=400&fit=crop&q=80', currentImage: 'https://images.unsplash.com/photo-1504701954957-2010ec3bcec1?w=600&h=400&fit=crop&q=80', changeImage: 'https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?w=600&h=400&fit=crop&q=80', detectionMap: 'https://images.unsplash.com/photo-1446329813274-7c9036bd9a1f?w=600&h=400&fit=crop&q=80', location: 'Mudumalai National Park - East Zone', coordinates: { lat: 11.5624, lng: 76.6284 }, deforestationRatio: 7.3, affectedArea: 14.8, timestamp: '2026-09-23T08:10:00Z', satellite: 'Landsat-8', previousSceneDate: '2026-09-06T09:41:00Z', currentSceneDate: '2026-09-22T09:41:00Z', changePercentage: 7.3, packageStatus: 'generated', encrypted: true, signed: true },
];

export const SYSTEM_STATUS = {
  overall: 'operational',
  lastUpdated: '2026-09-23T21:15:00Z',
  components: [
    { id: 'satellite', name: 'Satellite Data Acquisition', status: 'online', uptime: 99.8 },
    { id: 'preprocessing', name: 'Preprocessing Engine', status: 'active', uptime: 99.9 },
    { id: 'ai_engine', name: 'AI Detection Engine', status: 'active', uptime: 99.7 },
    { id: 'database', name: 'Database', status: 'connected', uptime: 100.0 },
    { id: 'alert_engine', name: 'Alert Engine', status: 'active', uptime: 99.6 },
    { id: 'encryption', name: 'Encryption Module', status: 'active', uptime: 100.0 },
    { id: 'digital_signature', name: 'Digital Signature', status: 'active', uptime: 100.0 },
    { id: 'authority_comm', name: 'Authority Communication', status: 'connected', uptime: 98.9 },
  ],
};

export const AI_MODEL_STATUS = {
  name: 'CNN + YOLOv8 Deforestation Detector', architecture: 'CNN + YOLOv8', version: 'v1.0', status: 'active', lastTrainedDate: '2026-07-15T00:00:00Z', totalImagesProcessed: 2486, deforestationEventsDetected: 37, averageConfidence: 94.7,
  metrics: { precision: 96.2, recall: 93.8, mAP: 94.7, f1Score: 95.0, averageInferenceTime: 2.3 },
  monthlyDetections: [ { month: 'Mar', detections: 4 }, { month: 'Apr', detections: 3 }, { month: 'May', detections: 5 }, { month: 'Jun', detections: 6 }, { month: 'Jul', detections: 4 }, { month: 'Aug', detections: 8 }, { month: 'Sep', detections: 7 } ],
  confidenceDistribution: [ { range: '85-89%', count: 5 }, { range: '90-92%', count: 10 }, { range: '93-95%', count: 15 }, { range: '96-98%', count: 7 } ],
};

export const SYSTEM_ACTIVITY = [
  { id: 'ACT-001', type: 'satellite_received', description: 'Sentinel-2 satellite image received', timestamp: '2026-09-23T05:17:51Z', status: 'completed', details: 'Scene ID: S2A_MSIL2A_20260923T051751, Cloud Coverage: 8.2%' },
  { id: 'ACT-002', type: 'preprocessing', description: 'Image preprocessing completed', timestamp: '2026-09-23T05:22:30Z', status: 'completed', details: 'Atmospheric correction, band alignment, normalization complete' },
  { id: 'ACT-003', type: 'ai_inference', description: 'AI inference started', timestamp: '2026-09-23T05:23:10Z', status: 'completed', details: 'CNN feature extraction initiated' },
  { id: 'ACT-004', type: 'yolo_detection', description: 'YOLOv8 detection completed', timestamp: '2026-09-23T05:23:12Z', status: 'completed', details: '3 deforestation regions detected' },
  { id: 'ACT-005', type: 'deforestation_detected', description: 'Deforestation detected', timestamp: '2026-09-23T05:23:13Z', status: 'completed', details: 'Location: 11.4916N, 76.7337E - Nilgiri Biosphere Reserve' },
  { id: 'ACT-006', type: 'ratio_calculated', description: 'Deforestation ratio calculated', timestamp: '2026-09-23T05:23:14Z', status: 'completed', details: 'Ratio: 18.7%, Affected Area: 23.3 ha' },
  { id: 'ACT-007', type: 'evidence_generated', description: 'Evidence package generated', timestamp: '2026-09-23T14:32:20Z', status: 'completed', details: 'Evidence ID: EV-2026-001 - Before/After images, location, metadata compiled' },
  { id: 'ACT-008', type: 'encryption', description: 'AES-256 encryption completed', timestamp: '2026-09-23T14:32:25Z', status: 'completed', details: 'Algorithm: AES-256-GCM, Key ID: KEY-2026-0923-001' },
  { id: 'ACT-009', type: 'signature_generated', description: 'Digital signature generated', timestamp: '2026-09-23T14:32:30Z', status: 'completed', details: 'Algorithm: RSA-4096, Signature verified' },
  { id: 'ACT-010', type: 'alert_sent', description: 'Alert sent to authority', timestamp: '2026-09-23T14:32:45Z', status: 'completed', details: 'Recipient: Tamil Nadu Forest Department - Delivered successfully' },
];

export const NOTIFICATIONS = [
  { id: 'N-001', type: 'critical', message: 'New deforestation detected in Nilgiri Biosphere Reserve - Zone A', timestamp: '2026-09-23T14:32:15Z', read: false, alertId: 'DF-2026-001' },
  { id: 'N-002', type: 'info', message: 'Sentinel-2 satellite image processing completed', timestamp: '2026-09-23T05:22:30Z', read: false, alertId: null },
  { id: 'N-003', type: 'success', message: 'Alert DF-2026-001 successfully delivered to Tamil Nadu Forest Department', timestamp: '2026-09-23T14:32:45Z', read: true, alertId: 'DF-2026-001' },
  { id: 'N-004', type: 'success', message: 'Digital signature for DF-2026-001 verified', timestamp: '2026-09-23T14:33:00Z', read: true, alertId: 'DF-2026-001' },
  { id: 'N-005', type: 'critical', message: 'New deforestation detected in Mudumalai National Park - East Zone', timestamp: '2026-09-23T07:58:00Z', read: true, alertId: 'DF-2026-002' },
  { id: 'N-006', type: 'info', message: 'Landsat-8 satellite image processing completed', timestamp: '2026-09-23T07:50:00Z', read: true, alertId: null },
  { id: 'N-007', type: 'success', message: 'Alert DF-2026-002 delivered to Tamil Nadu Forest Department', timestamp: '2026-09-23T08:10:30Z', read: true, alertId: 'DF-2026-002' },
];

export const DASHBOARD_STATS = {
  monitoredAreas: 128, satelliteScenesProcessed: 2486, deforestationDetected: 37,
  activeAlerts: 8, totalAffectedArea: 246.8, averageConfidence: 94.7,
};

export const DEMO_STEPS = [
  { id: 1, icon: 'Satellite', label: 'Satellite Data', description: 'New Sentinel-2 image received for Nilgiri Biosphere Reserve', duration: 1500, type: 'satellite_received' },
  { id: 2, icon: 'Cpu', label: 'Preprocessing', description: 'Atmospheric correction, band normalization and image alignment completed', duration: 1800, type: 'preprocessing' },
  { id: 3, icon: 'Brain', label: 'AI Analysis', description: 'CNN feature extraction and analysis in progress', duration: 2000, type: 'ai_inference' },
  { id: 4, icon: 'Search', label: 'YOLOv8 Detection', description: '3 deforestation regions detected with high confidence', duration: 1500, type: 'yolo_detection' },
  { id: 5, icon: 'TreePine', label: 'Deforestation Detected', description: 'Deforestation confirmed at 11.4916N, 76.7337E', duration: 1200, type: 'deforestation_detected' },
  { id: 6, icon: 'Calculator', label: 'Ratio Calculated', description: 'Deforestation ratio: 18.7%, Affected area: 23.3 ha', duration: 1000, type: 'ratio_calculated' },
  { id: 7, icon: 'FileStack', label: 'Evidence Generated', description: 'Before/After images, coordinates, metadata compiled', duration: 1500, type: 'evidence_generated' },
  { id: 8, icon: 'Lock', label: 'AES-256 Encryption', description: 'Evidence package encrypted using AES-256-GCM algorithm', duration: 1200, type: 'encryption' },
  { id: 9, icon: 'ShieldCheck', label: 'Digital Signature', description: 'RSA-4096 digital signature generated', duration: 1200, type: 'signature_generated' },
  { id: 10, icon: 'Send', label: 'Authority Alert', description: 'Encrypted alert delivered to Tamil Nadu Forest Department', duration: 1500, type: 'alert_sent' },
];
`);

console.log('=== Data and service files written! ===');
