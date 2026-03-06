# ArcheoVis - Digital Epigraphy & Iconography Tool

A Computer Vision system for archeologists to analyze stone inscriptions and sculptures using traditional image processing (OpenCV).

## Features
1.  **Image Enhancement**: Fixes lighting/contrast using CLAHE and Gamma correction.
2.  **Digital Epigraphy**: Segments text using MSER and generates Virtual Estampages.
3.  **Measurement**: Estimates stone dimensions using a reference object.
4.  **Iconography**: Analyzes sculpture proportions (Face/Body ratios) using skeletonization.
5.  **Volumetric Wear & Relief Sharpness**: Computes Laplacian gradients on the depth map to infer erosion; provides rule‑based "Newer/Ancient" labels and returns measurements in real-world units along with face dimensions when a scale is supplied.

## Setup Instructions

### 1. Backend (Python/FastAPI)
Navigate to `ArcheoVis/backend`:
```bash
cd backend
pip install -r requirements.txt
python app.py
```
The API will run at `http://localhost:8000`.

### 2. Frontend (React/Vite)
Navigate to `ArcheoVis/frontend`:
```bash
cd frontend
npm install
npm run dev
```
The app will run at `http://localhost:5173`.

## Usage
1.  Open the web app.
2.  Upload a photo of a stone inscription or sculpture.
3.  Select a tool from the sidebar (Enhancement, Epigraphy, etc.).
4.  Enter the width of a known object in the image (any units: mm, cm, inches) as the reference width.
5.  Click "Run".
