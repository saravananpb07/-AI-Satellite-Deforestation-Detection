# AI Satellite Deforestation Detection — Backend

This directory contains the FastAPI backend for an academic AI-powered satellite deforestation detection prototype.

The backend provides API endpoints, database connectivity, satellite-data workflows, detection services and evidence-security functionality.

## 1. Architecture

The backend is organized into the following components:

- `app/api/routes/` — REST API endpoints.
- `app/models/` — Database models and request/response schemas.
- `app/services/` — Application services and processing workflows.
- `app/ai/` — AI inference integration.
- `app/security/` — Encryption, hashing and digital-signature functionality.
- `app/config/` — Application configuration.

## 2. Technologies

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- PyTorch-based AI research workflows
- Satellite imagery processing
- AES-based evidence encryption and digital signatures

## 3. Setup

Run commands from the backend directory.

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
pip install -r requirements.txt
```

Create a local environment configuration by copying `.env.example` to `.env`.

Update the required settings for your local environment. Do not publish `.env` or private signing keys.

Configure the PostgreSQL connection and any required satellite-provider credentials locally.

## 4. Run the backend

From the backend directory:

```powershell
uvicorn app.main:app --reload
```

The interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## 5. AI model information

The project includes a separately maintained four-band ResNet34 U-Net forest-cover segmentation research workspace:

`ai_training/unet_forest/`

Its validated checkpoint is stored within that workspace.

The research checkpoint is separate from the model path expected by the backend. A compatible checkpoint and inference configuration are required before the backend can perform real model inference.

See the AI training documentation for model architecture, dataset preparation and validation details.

## 6. Evidence security

The backend includes functionality for protecting generated evidence using encryption and digital-signature mechanisms.

Private keys, local credentials and generated encrypted evidence files are excluded from the intended source-code upload.

## 7. Project scope and limitations

This is an academic prototype and demonstration project.

Satellite imagery, model predictions and temporal changes are experimental outputs. Seasonal vegetation changes, cloud contamination, reference-label limitations and image quality can affect results.

Predictions should not be treated as independently verified illegal deforestation or legal area measurements.