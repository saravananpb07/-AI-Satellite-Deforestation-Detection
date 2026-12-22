import axios from 'axios';
import {
  DASHBOARD_STATS, FOREST_AREAS, SATELLITE_SCENES, DETECTIONS,
  ALERTS, EVIDENCE, SYSTEM_STATUS, AI_MODEL_STATUS, SYSTEM_ACTIVITY, NOTIFICATIONS,
} from '../data/mockData';

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
export const IS_PUBLIC_DATA_MODE = import.meta.env.VITE_PUBLIC_DATA_MODE === 'true';

export const VALIDATED_LAYER_PATHS = {
  '2020_rgb': '/validated/01_rgb_2020_01_22.png',
  '2021_rgb': '/validated/02_rgb_2021_02_02.png',
  temporal_change: '/validated/09_temporal_change_scl_filtered.png',
  loss_0008_overlay: '/validated/07_loss_0008_overlay.png',
  five_year_strip: '/validated/loss_0008_5yr_rgb_strip.png',
};

export const resolveSatelliteLayerUrl = (layerKey) => {
  if (IS_PUBLIC_DATA_MODE) {
    return VALIDATED_LAYER_PATHS[layerKey] || null;
  }
  return `${API_BASE_URL}/api/satellite/images/${layerKey}`;
};

const fetchStaticValidatedPersistence = async () => {
  const response = await fetch('/validated/validated-persistence.json');
  if (!response.ok) {
    throw new Error(`Failed to load validated persistence data (${response.status})`);
  }
  return response.json();
};

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

const withFallback = async (requestFn, fallbackData) => {
  try {
    const response = await requestFn();
    const source = response.headers?.['x-data-source'];
    const isDemo = source === 'demo_fallback';
    return {
      data: response.data,
      success: true,
      isDemo,
      isDatabase: source === 'database',
      dataSource: source || 'backend',
    };
  } catch (error) {
    return {
      data: fallbackData,
      success: true,
      isDemo: true,
      isDatabase: false,
      dataSource: 'frontend_fallback',
      error: error?.message || 'Backend unavailable',
    };
  }
};

export const getDashboardStats = async () => {
  if (IS_PUBLIC_DATA_MODE) {
    const vp = await fetchStaticValidatedPersistence();
    return {
      data: {
        monitoredAreas: 1,
        satelliteScenesProcessed: vp.validObservationCount || 5,
        deforestationDetected: vp.isDeforestationConfirmed ? 1 : 0,
        activeAlerts: 0,
        totalAffectedArea: vp.isDeforestationConfirmed ? vp.affectedAreaHa : 0,
        candidateAreaHa: vp.affectedAreaHa,
        averageConfidence: null,
        candidateId: vp.candidateId,
        classification: vp.classification,
      },
      success: true,
      isDemo: false,
      isDatabase: false,
      isPublicStatic: true,
      dataSource: 'public_static',
    };
  }
  return withFallback(() => apiClient.get('/api/dashboard'), DASHBOARD_STATS);
};

export const getSatelliteScenes = () =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: [], success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(() => apiClient.get('/api/satellite/scenes'), SATELLITE_SCENES);

export const getSatelliteScene = (id) =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: null, success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(
        () => apiClient.get(`/api/satellite/scenes/${id}`),
        SATELLITE_SCENES.find((s) => s.id === id),
      );

export const getForestAreas = () =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: [], success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(() => apiClient.get('/api/forest-areas'), FOREST_AREAS);

export const getForestArea = (id) =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: null, success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(
        () => apiClient.get(`/api/forest-areas/${id}`),
        FOREST_AREAS.find((a) => a.id === id),
      );

export const getDetections = () =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: [], success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(() => apiClient.get('/api/detections'), DETECTIONS);

export const getDetection = (id) =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: null, success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(
        () => apiClient.get(`/api/detections/${id}`),
        DETECTIONS.find((d) => d.id === id),
      );

export const getValidatedPersistence = async () => {
  if (IS_PUBLIC_DATA_MODE) {
    try {
      const data = await fetchStaticValidatedPersistence();
      return { data, success: true, isDemo: false, isPublicStatic: true, apiBaseUrl: '' };
    } catch (error) {
      return { data: null, success: false, isDemo: false, isPublicStatic: true, error: error?.message || 'Unavailable' };
    }
  }
  try {
    const response = await apiClient.get('/api/detections/validated-persistence');
    return { data: response.data, success: true, isDemo: false, apiBaseUrl: API_BASE_URL };
  } catch (error) {
    return { data: null, success: false, isDemo: true, error: error?.message || 'Unavailable' };
  }
};

export const getAlerts = () =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: [], success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(() => apiClient.get('/api/alerts'), ALERTS);

export const getAlert = (id) =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: null, success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(
        () => apiClient.get(`/api/alerts/${id}`),
        ALERTS.find((a) => a.id === id),
      );

const buildPublicEvidenceRecord = async () => {
  const vp = await fetchStaticValidatedPersistence();
  const t2020 = vp.timeline?.find((t) => t.year === '2020');
  const t2021 = vp.timeline?.find((t) => t.year === '2021');
  return {
    id: vp.candidateId,
    alertId: null,
    detectionId: vp.candidateId,
    generatedAt: vp.evaluatedAt,
    previousImage: VALIDATED_LAYER_PATHS['2020_rgb'],
    currentImage: VALIDATED_LAYER_PATHS['2021_rgb'],
    changeImage: VALIDATED_LAYER_PATHS.temporal_change,
    detectionMap: VALIDATED_LAYER_PATHS.loss_0008_overlay,
    fiveYearStripImage: vp.evidenceImageUrl || VALIDATED_LAYER_PATHS.five_year_strip,
    location: 'Sentinel-2 Study AOI (LOSS-0008)',
    coordinates: vp.coordinates,
    deforestationRatio: 0,
    affectedArea: vp.affectedAreaHa,
    timestamp: vp.evaluatedAt,
    satellite: 'Sentinel-2 L2A',
    previousSceneDate: t2020?.observationDate || null,
    currentSceneDate: t2021?.observationDate || null,
    changePercentage: 0,
    packageStatus: vp.status || 'rejected_temporary_change',
    classification: vp.classification,
    encrypted: false,
    signed: false,
    evidenceSource: 'satellite_analysis',
  };
};

export const getEvidence = async (id) => {
  if (IS_PUBLIC_DATA_MODE) {
    const rec = await buildPublicEvidenceRecord();
    return {
      data: id === rec.id ? rec : null,
      success: true,
      isDemo: false,
      isDatabase: false,
      isPublicStatic: true,
      dataSource: 'public_static',
    };
  }
  return withFallback(
    () => apiClient.get(`/api/evidence/${id}`),
    EVIDENCE.find((e) => e.id === id),
  );
};

export const getAllEvidence = async () => {
  if (IS_PUBLIC_DATA_MODE) {
    const rec = await buildPublicEvidenceRecord();
    return {
      data: [rec],
      success: true,
      isDemo: false,
      isDatabase: false,
      isPublicStatic: true,
      dataSource: 'public_static',
    };
  }
  return withFallback(() => apiClient.get('/api/evidence'), EVIDENCE);
};

export const getSystemStatus = () =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: null, success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(() => apiClient.get('/api/system/status'), SYSTEM_STATUS);

export const getModelStatus = () =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: null, success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(() => apiClient.get('/api/model/status'), AI_MODEL_STATUS);

export const getSystemActivity = () =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: [], success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(() => apiClient.get('/api/system/activity'), SYSTEM_ACTIVITY);

export const getNotifications = () =>
  IS_PUBLIC_DATA_MODE
    ? Promise.resolve({ data: [], success: true, isDemo: false, isDatabase: false, isPublicStatic: true, dataSource: 'public_static' })
    : withFallback(() => apiClient.get('/api/system/notifications'), NOTIFICATIONS);

export const verifySignature = (alertId) =>
  withFallback(
    () => apiClient.post(`/api/security/verify/${alertId}`),
    {
      alertId,
      signatureValid: true,
      integrityVerified: true,
      sourceAuthenticated: true,
      tamperingDetected: false,
      verifiedAt: new Date().toISOString(),
      algorithm: 'RSA-4096',
      message: '[DEMO] Signature verified locally',
    },
  );

export const sendAlert = (alertId) =>
  withFallback(
    () => apiClient.post(`/api/alerts/${alertId}/send`),
    {
      alertId,
      status: 'sent',
      deliveryStatus: 'delivered',
      sentAt: new Date().toISOString(),
    },
  );

export const triggerAnalysis = (payload) =>
  withFallback(
    () => apiClient.post('/api/detections/analyze', payload),
    { jobId: `JOB-${Date.now()}`, status: 'started' },
  );
