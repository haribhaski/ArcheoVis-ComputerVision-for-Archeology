import cv2
import numpy as np
from . import enhancement, depth

def process_inscription(image):
    """
    Pipeline for Stone Inscriptions:
    1. Illumination Normalization (remove shadow).
    2. Adaptive Thresholding (segment text).
    3. Stroke Width Estimation (Distance Transform).
    """
    # 1. Enhance
    normalized = enhancement.normalize_illumination(image)
    clahe_img = enhancement.apply_clahe(normalized)
    
    # 2. Binarization (Adaptive Thresholding) to isolate text
    # Block size = 25, C = 10 (tuned generically)
    binary = cv2.adaptiveThreshold(clahe_img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY_INV, 25, 10)
                                   
    # 3. Stroke Width Estimation
    # Distance Transform: Distance of every binary pixel to nearest zero pixel
    dist_transform = cv2.distanceTransform(binary, cv2.DIST_L2, 5)
    # Average width ~ 2 * Average Distance
    avg_half_width = np.mean(dist_transform[binary > 0]) if np.any(binary > 0) else 0
    avg_stroke_width_px = avg_half_width * 2
    
    # 4. Depth Map (on original)
    depth_gray, depth_heat = depth.estimate_depth_sfs(image)
    
    # Highlight text in final output
    # Overlay binary mask on original for clear "Digitized" view
    # Convert binary to BGR
    binary_color = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
    # Make text Red
    binary_color[:, :, 0] = 0 # Blue channel 0
    binary_color[:, :, 1] = 0 # Green channel 0
    binary_color[:, :, 2] = 255 # Red channel max
    
    # Blend: Where binary is white (text), show Red. Else show original.
    # mask needs to be 3 channels
    mask_3c = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
    result_img = np.where(mask_3c > 0, binary_color, image)
    
    return {
        "processed_image": result_img,
        "mask": binary,
        "depth_map": depth_heat,
        "metrics": {
            "avg_stroke_width_px": float(round(avg_stroke_width_px, 2)),
            "text_area_ratio": float(round(np.sum(binary > 0) / binary.size, 3))
        }
    }
