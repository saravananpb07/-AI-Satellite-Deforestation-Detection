# Project Assessment and Execution Roadmap

Date: 2026-12-06

## Current state

### Existing architecture

- Backend is the existing FastAPI application under `backend/app`, with async SQLAlchemy persistence, route modules, services, model loading, security helpers, and alert/evidence routes.
- Frontend is the existing React/Vite project in `deforestation-frontend`. Preserve it; do not create a second app.
- Existing AI assets include YOLO weights, a temporal-change checkpoint, and a separately trained static ResNet34 U-Net. The runtime model loader loads YOLO and the temporal model; it does not load the U-Net checkpoint.
- The V2 U-Net dataset is `dataset_v2_spatial_buffer_256px`, with 1,540 train patches, 484 validation patches, and 92 spatial-buffer exclusions. The split report records zero train/validation patch-ID overlap and zero training patches intersecting the validation region/buffer.
- Frozen `normalization.json` remains the training normalization. No change was made.

### Checkpoint and thermal status

- `best.pt`: epoch 26; recorded validation IoU 0.8181279787206266.
- `last.pt`: epoch 27; recorded validation IoU 0.8058811373993237; next epoch would be 28.
- Both payloads remain format v2, match the V2 run configuration fingerprint, and have previously passed model-state loading and the V2 restore path.
- Training was not started. The RTX 4050 was last observed at 59°C, 36% utilization, and 955 MiB used. No training process was present.
- NVIDIA process attribution is limited in this WDDM configuration; `nvidia-smi pmon` is unsupported. Visible processes include DWM and Windows/UI processes. `CC40.exe` is still running; the supplied file-properties image shows its embedded signer as CLEVO CO, consistent with an OEM utility, but the process path is inaccessible and its GPU contribution is unverified.
- AcerSense is a user-operated manual temperature monitor. No automatic CPU temperature monitor is available to this agent; no CPU temperature is claimed as observed in this assessment. Training remains paused until GPU usage is understood/acceptable and the user is ready to monitor AcerSense continuously.

### Functional implementation versus demo/placeholder behavior

- Copernicus integration exists in `app/services/satellite_service.py` using client-credentials OAuth and OData/Processing API calls. Earlier Stage 2A work documented HTTP 401 on individual asset downloads. No external request was made in this assessment. Landsat acquisition is not implemented in the inspected service.
- `app/services/preprocessing_service.py` is placeholder logic: cloud handling is a scene-level percentage threshold, normalization/resize return the original path, and output metadata reports a fixed 640×640 RGB result. It does not implement aligned per-pixel cloud/shadow masking.
- Static U-Net training and checkpointing exist in `ai_training/unet_forest`, but the application model loader does not use this checkpoint.
- Temporal Siamese model code, a training script, and a checkpoint exist. Runtime inference checks CRS/transform/shape equality for temporal pairs, but currently rescales stored inputs by 1/10000 and does not apply the static U-Net frozen normalization. Temporal output is not combined with a static forest mask.
- `change_detection_service.py` currently subtracts caller-provided area values; it is not a geospatial pixel-area implementation. Pipeline output must remain “suspected forest-cover change,” not proof of illegal activity.
- The pipeline can proceed from a detected result to evidence creation and alert delivery without a human-review approval gate. Real notification delivery is marked TODO; mock delivery can report a simulated delivery.
- Evidence code implements AES-256-GCM and RSA-4096 signing helpers, but the generated ciphertext is not persisted (`encrypted_file_path=None`), and the signing helper can auto-create an unencrypted development private key. This is not a production-ready evidence custody/key-management workflow.
- The frontend API service currently returns local mock data for its exported data functions; its `USE_MOCK` constant does not switch those calls to backend requests. Demo examples must not be presented as real detections.

## Phased roadmap

### Phase A — Assessment (completed)

- Focused review of existing backend, frontend, AI, evidence, and data-flow modules.
- Checkpoint payload/config review and spatial split tests.
- No application, dataset, normalization, or checkpoint changes.

### Phase B — Model completion (next)

1. Evaluate the epoch-26 best checkpoint on the existing V2 validation split using the frozen normalization; avoid the current evaluator wrapper's legacy dataset/run-directory defaults and report-writing side effect.
2. Keep training paused until the GPU baseline is acceptable and the user confirms active AcerSense monitoring. Before any resumed run, verify restore, create unique backups of both checkpoints, and preserve batch 2 / workers 0 / FP16.
3. Treat the static U-Net as forest-cover segmentation. Report precision, recall, Dice, IoU, and confusion counts; do not label it an event detector.
4. Audit temporal training data and existing checkpoint provenance before any further temporal training or runtime change.

### Phase C — Satellite integration

1. Preserve the existing Copernicus integration and real-mode behavior.
2. Address the documented authentication/download blocker only with explicit acquisition approval; do not use passwords or fabricate imagery.
3. Define a separate legitimate Landsat acquisition path and product/QA contract before claiming Landsat support.
4. Record source, item ID, date, CRS, resolution, and licensing for every acquired observation.

### Phase D — Preprocessing and radiometry

1. Replace placeholder image handling with validated raster reading, band-order checks, co-registration, nodata masks, and explicit source scale/offset handling.
2. Keep the existing training dataset path on its frozen normalization; resolve Stage 2H source-specific radiometry only for other sources.
3. Add aligned per-pixel cloud/shadow QA and distinguish invalid, cloudy, shadow, water, and clear pixels.
4. Confirm temporal-pair geometry and radiometry before inference.

### Phase E — Detection pipeline

1. Produce static forest masks for both dates.
2. Compare aligned masks and calculate geospatial area using the raster CRS/resolution and valid-pixel intersection.
3. Separate persistent forest, new loss, gain, and uncertain change; retain confidence and quality metadata.
4. Call results suspected forest-cover change, not illegal deforestation.

### Phase F — Backend integration

1. Integrate the selected static/temporal models through existing FastAPI service and route patterns.
2. Return real metadata, quality flags, masks/change products, dates, and uncertainty.
3. Add explicit human review/approval before alert delivery; preserve existing routes where practical.
4. Test failure modes for missing model, missing QA, non-aligned dates, no valid pixels, and external authentication errors.

### Phase G — Frontend integration

1. Wire existing React/Vite service calls to real API routes behind an explicit real/demo mode.
2. Label demo data visibly and prevent mock numbers/images from appearing as real evidence.
3. Show observations, before/after imagery, masks, suspected change estimates, confidence, and review status without redesigning the UI.

### Phase H — Security and alerting

1. Store ciphertext and manifests durably and verify decryption/integrity round trips.
2. Replace development key fallbacks and automatic private-key generation with an approved key-management process.
3. Verify signatures against managed public keys and record provenance.
4. Keep authority delivery disabled until a human approves a verified evidence package and recipient.

### Phase I — Final testing and readiness

1. Run focused unit tests, backend API/database integration checks, model-pipeline checks, and frontend production build.
2. Test against local/approved data only; no fabricated results.
3. Produce a final readiness report distinguishing implemented, demo-only, blocked, and verified functions.

## Current blockers and immediate priorities

1. **Thermal/GPU gate:** GPU utilization has remained elevated (36% at the latest check) with incomplete per-process attribution. Do not start training or GPU evaluation until current load is understood and acceptable. CPU thermals must be monitored manually in AcerSense by the user; no automatic CPU sensor is claimed.
2. **Safe model evaluation:** Existing evaluator defaults to the legacy `dataset` and run directory and writes `evaluation.json`; use an explicitly V2-bound, read-only evaluation path after the compute/thermal gate is satisfied.
3. **Truthful application output:** Replace or gate mock fallbacks, placeholder preprocessing, and unreviewed alerts before describing the system as operational for real deforestation monitoring.
4. **Scientific correctness:** Align radiometry and QA across sources, then ground temporal change estimates in co-registered forest masks and geospatial pixel area.
5. **Evidence custody:** Persist encrypted evidence and move development key behavior to managed keys before real authority use.

## Work performed in this assessment

- Checkpoint payload/config compatibility verified locally; no checkpoint writes.
- `unet_forest.test_spatial_split_v2`: **6 tests passed**.
- No network request, training, inference, package install, dataset/normalization change, or application-code change.
