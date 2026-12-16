"""SQLAlchemy ORM models for the deforestation detection system."""

import uuid
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    Boolean, Column, DateTime, Enum, Float, ForeignKey,
    Integer, String, Text, JSON, func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database.connection import Base


# ── Enum Types ────────────────────────────────────────────────────────────────

class SatelliteType(str, PyEnum):
    SENTINEL_2 = "Sentinel-2"
    LANDSAT_8 = "Landsat-8"
    LANDSAT_9 = "Landsat-9"


class ProcessingStatus(str, PyEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class MonitoringStatus(str, PyEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PAUSED = "paused"


class ForestStatus(str, PyEnum):
    NORMAL = "normal"
    MONITORING = "monitoring"
    DEFORESTATION_DETECTED = "deforestation_detected"


class AlertStatus(str, PyEnum):
    GENERATED = "generated"
    ENCRYPTED = "encrypted"
    SIGNED = "signed"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"


class ActivityType(str, PyEnum):
    SATELLITE_RECEIVED = "satellite_received"
    PREPROCESSING = "preprocessing"
    AI_INFERENCE = "ai_inference"
    YOLO_DETECTION = "yolo_detection"
    DEFORESTATION_DETECTED = "deforestation_detected"
    RATIO_CALCULATED = "ratio_calculated"
    EVIDENCE_GENERATED = "evidence_generated"
    ENCRYPTION = "encryption"
    SIGNATURE_GENERATED = "signature_generated"
    ALERT_SENT = "alert_sent"
    SIGNATURE_VERIFIED = "signature_verified"
    ERROR = "error"


# ── ORM Models ────────────────────────────────────────────────────────────────

class ForestArea(Base):
    __tablename__ = "forest_areas"

    id = Column(String(20), primary_key=True, default=lambda: f"FA-{uuid.uuid4().hex[:6].upper()}")
    name = Column(String(255), nullable=False, index=True)
    location = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    total_area = Column(Float, nullable=False, comment="Total forest area in hectares")
    monitoring_status = Column(Enum(MonitoringStatus), default=MonitoringStatus.ACTIVE)
    forest_status = Column(Enum(ForestStatus), default=ForestStatus.NORMAL)
    satellite = Column(Enum(SatelliteType), default=SatelliteType.SENTINEL_2)
    last_scan = Column(DateTime(timezone=True), nullable=True)
    last_change = Column(DateTime(timezone=True), nullable=True)
    deforestation_ratio = Column(Float, nullable=True)
    affected_area = Column(Float, nullable=True)
    alert_id = Column(String(30), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    satellite_scenes = relationship("SatelliteScene", back_populates="forest_area")
    detections = relationship("Detection", back_populates="forest_area")


class SatelliteScene(Base):
    __tablename__ = "satellite_scenes"

    id = Column(String(30), primary_key=True)
    scene_id = Column(String(100), nullable=False, unique=True, index=True)
    satellite = Column(Enum(SatelliteType), nullable=False)
    acquisition_date = Column(DateTime(timezone=True), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location = Column(String(255), nullable=True)
    cloud_coverage = Column(Float, default=0.0)
    resolution = Column(String(10), default="10m")
    image_path = Column(String(500), nullable=True)
    processing_status = Column(Enum(ProcessingStatus), default=ProcessingStatus.PENDING)
    previous_scene_id = Column(String(100), nullable=True)
    previous_date = Column(DateTime(timezone=True), nullable=True)
    forest_area_id = Column(String(20), ForeignKey("forest_areas.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    forest_area = relationship("ForestArea", back_populates="satellite_scenes")
    detections = relationship("Detection", back_populates="satellite_scene")


class Detection(Base):
    __tablename__ = "detections"

    id = Column(String(30), primary_key=True, default=lambda: f"DT-{datetime.now().year}-{uuid.uuid4().hex[:4].upper()}")
    forest_area_id = Column(String(20), ForeignKey("forest_areas.id"), nullable=False)
    satellite_scene_id = Column(String(30), ForeignKey("satellite_scenes.id"), nullable=True)
    alert_id = Column(String(30), nullable=True)
    detection_date = Column(DateTime(timezone=True), server_default=func.now())
    satellite = Column(Enum(SatelliteType), nullable=False)
    scene_id = Column(String(100), nullable=True)
    previous_scene_id = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    deforestation_ratio = Column(Float, nullable=False)
    affected_area = Column(Float, nullable=False)
    total_forest_area = Column(Float, nullable=False)
    previous_forest_area = Column(Float, nullable=False)
    current_forest_area = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    ai_model = Column(String(100), default="CNN + YOLOv8")
    model_version = Column(String(20), default="v1.0")
    bounding_boxes = Column(JSON, default=list)
    previous_image_url = Column(String(500), nullable=True)
    current_image_url = Column(String(500), nullable=True)
    change_image_url = Column(String(500), nullable=True)
    detection_map_url = Column(String(500), nullable=True)
    status = Column(String(50), default="detected")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    forest_area = relationship("ForestArea", back_populates="detections")
    satellite_scene = relationship("SatelliteScene", back_populates="detections")
    alert = relationship("Alert", back_populates="detection", uselist=False)
    evidence = relationship("Evidence", back_populates="detection", uselist=False)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(String(30), primary_key=True)
    detection_id = Column(String(30), ForeignKey("detections.id"), nullable=False)
    forest_area_id = Column(String(20), ForeignKey("forest_areas.id"), nullable=True)
    evidence_id = Column(String(30), nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    sent_at = Column(DateTime(timezone=True), nullable=True)
    location = Column(String(255), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    satellite = Column(Enum(SatelliteType), nullable=True)
    deforestation_ratio = Column(Float, nullable=False)
    affected_area = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    status = Column(Enum(AlertStatus), default=AlertStatus.GENERATED)
    delivery_status = Column(String(50), default="pending")
    recipient = Column(String(255), nullable=True)
    recipient_email = Column(String(255), nullable=True)
    encryption_algorithm = Column(String(50), default="AES-256-GCM")
    encryption_status = Column(String(50), default="pending")
    encryption_key_id = Column(String(100), nullable=True)
    signature_status = Column(String(50), default="pending")
    signature_algorithm = Column(String(50), default="RSA-4096")
    signature_hash = Column(String(256), nullable=True)
    signature_valid = Column(Boolean, nullable=True)
    integrity_verified = Column(Boolean, nullable=True)
    source_authenticated = Column(Boolean, nullable=True)
    tampering_detected = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    detection = relationship("Detection", back_populates="alert")


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(String(30), primary_key=True)
    alert_id = Column(String(30), ForeignKey("alerts.id"), nullable=True)
    detection_id = Column(String(30), ForeignKey("detections.id"), nullable=False)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    previous_image_url = Column(String(500), nullable=True)
    current_image_url = Column(String(500), nullable=True)
    change_image_url = Column(String(500), nullable=True)
    detection_map_url = Column(String(500), nullable=True)
    location = Column(String(255), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    deforestation_ratio = Column(Float, nullable=False)
    affected_area = Column(Float, nullable=False)
    satellite = Column(Enum(SatelliteType), nullable=True)
    previous_scene_date = Column(DateTime(timezone=True), nullable=True)
    current_scene_date = Column(DateTime(timezone=True), nullable=True)
    package_status = Column(String(50), default="generated")
    evidence_hash = Column(String(256), nullable=True)
    encrypted = Column(Boolean, default=False)
    encrypted_file_path = Column(String(500), nullable=True)
    signed = Column(Boolean, default=False)
    digital_signature = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    detection = relationship("Detection", back_populates="evidence")


class SystemActivity(Base):
    __tablename__ = "system_activity"

    id = Column(String(30), primary_key=True, default=lambda: f"ACT-{uuid.uuid4().hex[:8].upper()}")
    event_type = Column(Enum(ActivityType), nullable=False)
    description = Column(String(500), nullable=False)
    details = Column(Text, nullable=True)
    status = Column(String(50), default="completed")
    related_id = Column(String(50), nullable=True, comment="Related detection/alert/evidence ID")
    timestamp = Column(DateTime(timezone=True), server_default=func.now())


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String(30), primary_key=True, default=lambda: f"N-{uuid.uuid4().hex[:8].upper()}")
    type = Column(String(20), nullable=False)  # critical, warning, success, info
    message = Column(Text, nullable=False)
    read = Column(Boolean, default=False)
    alert_id = Column(String(30), nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())


class ModelStatus(Base):
    __tablename__ = "model_status"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    architecture = Column(String(100), nullable=False)
    version = Column(String(20), nullable=False)
    status = Column(String(50), default="active")
    total_images_processed = Column(Integer, default=0)
    deforestation_events_detected = Column(Integer, default=0)
    average_confidence = Column(Float, default=0.0)
    precision = Column(Float, nullable=True)
    recall = Column(Float, nullable=True)
    map_score = Column(Float, nullable=True)
    f1_score = Column(Float, nullable=True)
    average_inference_time = Column(Float, nullable=True)
    last_trained_date = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
