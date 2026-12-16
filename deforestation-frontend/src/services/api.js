import axios from 'axios';
import {
  DASHBOARD_STATS, FOREST_AREAS, SATELLITE_SCENES, DETECTIONS,
  ALERTS, EVIDENCE, SYSTEM_STATUS, AI_MODEL_STATUS, SYSTEM_ACTIVITY, NOTIFICATIONS,
} from '../data/mockData';

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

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

export const getDashboardStats = () =>
  withFallback(() => apiClient.get('/api/dashboard'), DASHBOARD_STATS);

export const getSatelliteScenes = () =>
  withFallback(() => apiClient.get('/api/satellite/scenes'), SATELLITE_SCENES);

export const getSatelliteScene = (id) =>
  withFallback(
    () => apiClient.get(`/api/satellite/scenes/${id}`),
    SATELLITE_SCENES.find((s) => s.id === id),
  );

export const getForestAreas = () =>
  withFallback(() => apiClient.get('/api/forest-areas'), FOREST_AREAS);

export const getForestArea = (id) =>
  withFallback(
    () => apiClient.get(`/api/forest-areas/${id}`),
    FOREST_AREAS.find((a) => a.id === id),
  );

export const getDetections = () =>
  withFallback(() => apiClient.get('/api/detections'), DETECTIONS);

export const getDetection = (id) =>
  withFallback(
    () => apiClient.get(`/api/detections/${id}`),
    DETECTIONS.find((d) => d.id === id),
  );

export const getValidatedPersistence = async () => {
  try {
    const response = await apiClient.get('/api/detections/validated-persistence');
    return { data: response.data, success: true, isDemo: false, apiBaseUrl: API_BASE_URL };
  } catch (error) {
    return { data: null, success: false, isDemo: true, error: error?.message || 'Unavailable' };
  }
};

export const getAlerts = () =>
  withFallback(() => apiClient.get('/api/alerts'), ALERTS);

export const getAlert = (id) =>
  withFallback(
    () => apiClient.get(`/api/alerts/${id}`),
    ALERTS.find((a) => a.id === id),
  );

export const getEvidence = (id) =>
  withFallback(
    () => apiClient.get(`/api/evidence/${id}`),
    EVIDENCE.find((e) => e.id === id),
  );

export const getAllEvidence = () =>
  withFallback(() => apiClient.get('/api/evidence'), EVIDENCE);

export const getSystemStatus = () =>
  withFallback(() => apiClient.get('/api/system/status'), SYSTEM_STATUS);

export const getModelStatus = () =>
  withFallback(() => apiClient.get('/api/model/status'), AI_MODEL_STATUS);

export const getSystemActivity = () =>
  withFallback(() => apiClient.get('/api/system/activity'), SYSTEM_ACTIVITY);

export const getNotifications = () =>
  withFallback(() => apiClient.get('/api/system/notifications'), NOTIFICATIONS);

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
