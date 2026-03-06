import uvicorn
import cv2
import numpy as np
import base64
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from cv_engine import enhancement, measurement, inscriptions, sculptures, coins, manuscripts

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def read_imagefile(file) -> np.ndarray:
    image = np.frombuffer(file, np.uint8)
    return cv2.imdecode(image, cv2.IMREAD_COLOR)

def encode_image(image_array):
    if image_array is None: return None
    _, buffer = cv2.imencode('.jpg', image_array)
    return f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"

# --- Endpoints ---

@app.post("/inscriptions")
async def analyze_inscription(file: UploadFile = File(...), ref_width: float = Form(100.0), unit: str = Form("mm")):
    image = read_imagefile(await file.read())
    
    # Run specialized pipeline
    result = inscriptions.process_inscription(image)
    
    # Calculate real-world metrics using the provided reference width (in any unit)
    dims = measurement.measure_dimensions(image, ref_width, mask=result.get("mask"))
    
    metrics_with_unit = {**result["metrics"], **dims, "unit": unit}
    
    return {
        "processed_image": encode_image(result["processed_image"]),
        "depth_map": encode_image(result.get("depth_map")),
        "data": metrics_with_unit
    }

@app.post("/sculptures")
async def analyze_sculpture(file: UploadFile = File(...), ref_width: float = Form(100.0), unit: str = Form("mm")):
    image = read_imagefile(await file.read())
    
    # compute pixel-to-unit scale from reference width
    pixel_ratio = ref_width / image.shape[1]
    result = sculptures.process_sculpture(image, scale=pixel_ratio)
    
    dims = measurement.measure_dimensions(image, ref_width, mask=result.get("mask"))
    
    metrics_with_unit = {**result["metrics"], **dims, "unit": unit}
    
    return {
        "processed_image": encode_image(result["processed_image"]),
        "depth_map": encode_image(result.get("depth_map")),
        "data": metrics_with_unit
    }

@app.post("/coins")
async def analyze_coin(file: UploadFile = File(...), ref_width: float = Form(50.0), unit: str = Form("mm")):
    image = read_imagefile(await file.read())
    
    result = coins.process_coin(image)
    
    # For coins, if diameter_px is found, we can be more specific
    # But we stick to ref_width for consistency (width of image)
    dims = measurement.measure_dimensions(image, ref_width)
    
    # Calculate real coin diameter in the same units as ref_width
    img_width_px = image.shape[1]
    coin_dia_px = result["metrics"]["diameter_pixels"]
    coin_dia_real = (coin_dia_px / img_width_px) * ref_width
    
    metrics_with_unit = {**result["metrics"], "estimated_diameter": float(round(coin_dia_real, 2)), "unit": unit}
    
    return {
        "processed_image": encode_image(result["processed_image"]),
        "depth_map": encode_image(result.get("detail_map")), # Use detail map as depth/relief
        "data": metrics_with_unit
    }

@app.post("/manuscripts")
async def analyze_manuscript(file: UploadFile = File(...), ref_width: float = Form(200.0), unit: str = Form("mm")):
    image = read_imagefile(await file.read())
    
    result = manuscripts.process_manuscript(image)
    
    metrics_with_unit = {**result["metrics"], "unit": unit}
    
    return {
        "processed_image": encode_image(result["processed_image"]),
        "data": metrics_with_unit
    }

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
