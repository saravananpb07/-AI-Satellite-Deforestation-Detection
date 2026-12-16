# AI Satellite Deforestation Detection — Frontend

This directory contains the React-based frontend for an academic AI-powered satellite deforestation detection prototype.

The application provides a dashboard interface for exploring forest monitoring information, satellite observations, detection results and evidence records.

## Technologies

- React
- Vite
- JavaScript
- Tailwind CSS
- CSS
- REST API integration

## Main interface sections

- Dashboard
- Deforestation Detection
- Satellite Monitoring
- Forest Areas
- Alerts
- Evidence
- Security Verification
- AI Model
- System Activity
- Settings

## Setup

Install Node.js and npm.

From the frontend directory, install dependencies:

```powershell
npm install
```

## Run the development server

```powershell
npm run dev
```

Vite will display the local development address in the terminal.

## Backend connection

The frontend communicates with the FastAPI backend through the API service:

`src/services/api.js`

Start the backend separately and configure the frontend API base URL as required by the local development environment.

Backend API documentation:

`http://127.0.0.1:8000/docs`

## Project scope

This frontend is part of an academic prototype and demonstration. Some interface elements may use demonstration or fallback data depending on backend availability and configuration.

It is not a production forest-monitoring service.