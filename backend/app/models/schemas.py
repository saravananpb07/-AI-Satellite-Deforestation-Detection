"""Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, EmailStr


# ── Shared / Primitives ───────────────────────────────────────────────────────

class Coordinates(BaseModel):
    lat: float
    lng: float


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float
    confidence: float
    label: str = "Deforestation"


# ── Forest Area ───────────────────────────────────────────────────────────────

class ForestAreaCreate(BaseModel):
    name: str
    location: str
    latitude: float
    longitude: float
    total_area: float
    monitoring_status: str = "active"
    satellite: str = "Sentinel-2"


class ForestAreaUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    monitoring_status: Optional[str] = None
    satellite: Optional[str] = None


class ForestAreaResponse(BaseModel):
    id: str
    name: str
    location: str
    coordinates: Coordinates
    forestArea: float
    monitoringStatus: str
    lastScan: Optional[datetime] = None
    lastChange: Optional[datetime] = None
    status: str
    deforestation: Optional[float] = None
    affectedArea: Optional[float] = None
    satellite: str
    alertId: Optional[str] = None

    class Config:
        from_attributes = True


# ── Satellite Scene ───────────────────────────────────────────────────────────

class SatelliteSceneResponse(BaseModel):
    id: str
    satellite: str
    sceneId: str
    acquisitionDate: datetime
    cloudCoverage: float
    resolution: str
    location: Optional[str] = None
    coordinates: Coordinates
    processingStatus: str
    previousSceneId: Optional[str] = None
    previousDate: Optional[datetime] = None
    forestAreaId: Optional[str] = None
    previousImageUrl: Optional[str] = None
    currentImageUrl: Optional[str] = None

    class Config:
        from_attributes = True


# ── Detection ─────────────────────────────────────────────────────────────────

class DetectionResponse(BaseModel):
    id: str
    alertId: Optional[str] = None
    forestAreaId: str
    detectionDate: datetime
    satellite: str
    sceneId: Optional[str] = None
    previousSceneId: Optional[str] = None
    coordinates: Coordinates
    deforestationRatio: float
    affectedArea: float
    totalForestArea: float
    previousForestArea: float
    currentForestArea: float
    confidence: float
    aiModel: str
    modelVersion: str
    boundingBoxes: List[BoundingBox] = []
    status: str

    class Config:
        from_attributes = True


class DetectionComparisonResponse(BaseModel):
    detectionId: str
    previousImage: Optional[str] = None
    currentImage: Optional[str] = None
    changeImage: Optional[str] = None
    detectionMap: Optional[str] = None
    coordinates: Coordinates
    previousDate: Optional[datetime] = None
    currentDate: Optional[datetime] = None
    deforestationRatio: float
    affectedArea: float
    boundingBoxes: List[BoundingBox] = []


class AnalyzeRequest(BaseModel):
    scene_id: str
    forest_area_id: str
    image_url: Optional[str] = None


class AnalyzeResponse(BaseModel):
    jobId: str
    status: str
    detection: Optional[DetectionResponse] = None
    message: str = ""


# ── Evidence ──────────────────────────────────────────────────────────────────

class EncryptionInfo(BaseModel):
    algorithm: str
    status: str
    keyId: Optional[str] = None


class SignatureInfo(BaseModel):
    status: str
    algorithm: str
    integrity: str
    sourceAuthenticated: bool
    tamperingDetected: bool
    signatureHash: Optional[str] = None


class EvidenceResponse(BaseModel):
    id: str
    alertId: Optional[str] = None
    detectionId: Optional[str] = None
    generatedAt: datetime
    previousImage: Optional[str] = None
    currentImage: Optional[str] = None
    changeImage: Optional[str] = None
    detectionMap: Optional[str] = None
    location: Optional[str] = None
    coordinates: Coordinates
    deforestationRatio: float
    affectedArea: float
    timestamp: datetime
    satellite: Optional[str] = None
    previousSceneDate: Optional[datetime] = None
    currentSceneDate: Optional[datetime] = None
    changePercentage: float
    packageStatus: str
    encrypted: bool
    signed: bool
    evidenceSource: Optional[str] = None

    class Config:
        from_attributes = True


# ── Alert ─────────────────────────────────────────────────────────────────────

class AlertResponse(BaseModel):
    id: str
    detectionId: str
    forestAreaId: Optional[str] = None
    timestamp: datetime
    location: Optional[str] = None
    coordinates: Coordinates
    satellite: Optional[str] = None
    deforestationRatio: float
    affectedArea: float
    confidence: float
    status: str
    deliveryStatus: str
    recipient: Optional[str] = None
    recipientEmail: Optional[str] = None
    encryption: EncryptionInfo
    signature: SignatureInfo
    evidenceId: Optional[str] = None
    sentAt: Optional[datetime] = None

    class Config:
        from_attributes = True


# ── Security ──────────────────────────────────────────────────────────────────

class VerifySignatureResponse(BaseModel):
    alertId: str
    signatureValid: bool
    integrityVerified: bool
    sourceAuthenticated: bool
    tamperingDetected: bool
    verifiedAt: datetime
    algorithm: str = "RSA-4096"
    message: str = ""


class SignEvidenceResponse(BaseModel):
    evidenceId: str
    signed: bool
    signatureHash: str
    algorithm: str
    signedAt: datetime


# ── System ────────────────────────────────────────────────────────────────────

class ComponentStatus(BaseModel):
    id: str
    name: str
    status: str
    uptime: float


class SystemStatusResponse(BaseModel):
    overall: str
    lastUpdated: datetime
    components: List[ComponentStatus]


class ActivityResponse(BaseModel):
    id: str
    type: str
    description: str
    timestamp: datetime
    status: str
    details: Optional[str] = None

    class Config:
        from_attributes = True


class NotificationResponse(BaseModel):
    id: str
    type: str
    message: str
    timestamp: datetime
    read: bool
    alertId: Optional[str] = None

    class Config:
        from_attributes = True


# ── Dashboard ─────────────────────────────────────────────────────────────────

class DashboardStatsResponse(BaseModel):
    monitoredAreas: int
    satelliteScenesProcessed: int
    deforestationDetected: int
    activeAlerts: int
    totalAffectedArea: float
    averageConfidence: float


class DashboardResponse(BaseModel):
    stats: DashboardStatsResponse
    recentDetections: List[DetectionResponse] = []
    recentAlerts: List[AlertResponse] = []
    systemStatus: SystemStatusResponse
    recentActivity: List[ActivityResponse] = []


# ── AI Model ──────────────────────────────────────────────────────────────────

class MonthlyDetection(BaseModel):
    month: str
    detections: int


class ConfidenceRange(BaseModel):
    range: str
    count: int


class ModelMetrics(BaseModel):
    precision: float
    recall: float
    mAP: float
    f1Score: float
    averageInferenceTime: float


class ModelStatusResponse(BaseModel):
    name: str
    architecture: str
    version: str
    status: str
    lastTrainedDate: Optional[datetime] = None
    totalImagesProcessed: int
    deforestationEventsDetected: int
    averageConfidence: float
    metrics: ModelMetrics
    monthlyDetections: List[MonthlyDetection] = []
    confidenceDistribution: List[ConfidenceRange] = []


# ── Demo ─────────────────────────────────────────────────────────────────────

class DemoStep(BaseModel):
    step: int
    type: str
    description: str
    status: str
    timestamp: datetime
    details: Optional[str] = None


class DemoRunResponse(BaseModel):
    jobId: str
    status: str
    steps: List[DemoStep] = []
    detectionId: Optional[str] = None
    alertId: Optional[str] = None
    evidenceId: Optional[str] = None
    message: str


# ── Generic ───────────────────────────────────────────────────────────────────

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None


class SuccessResponse(BaseModel):
    success: bool = True
    message: str = ""
    data: Optional[Any] = None
