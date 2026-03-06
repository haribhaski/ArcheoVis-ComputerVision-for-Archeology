import cv2
import numpy as np
from . import enhancement

def process_manuscript(image):
    """
    Pipeline for Palm-leaf Manuscripts:
    1. Enhance Contrast (CLAHE).
    2. Ridge Detection (Frangi-like) or Adaptive Thresholding for Text.
    3. Crack/Damage detection.
    """
    # 1. Enhance
    img_clahe = enhancement.apply_clahe(image, clip_limit=4.0)
    gray = cv2.cvtColor(img_clahe, cv2.COLOR_BGR2GRAY)
    
    # 2. Text Segmentation (Niblack/Sauvola is robust for aged documents)
    # Using Adaptive Gaussian here as standard OpenCV implementation
    binary_text = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                        cv2.THRESH_BINARY_INV, 15, 10)
                                        
    # 3. Clean up noise
    kernel = np.ones((2,2), np.uint8)
    binary_text = cv2.morphologyEx(binary_text, cv2.MORPH_OPEN, kernel)
    
    # 4. Crack Detection (using Hessian Eigenvalues assumption or simple edge density)
    # Cracks are often long, thin, connected components that break text flow.
    # For now, we'll return the high-contrast text segmentation which is the primary need.
    
    # Visualization: Text in Green
    annotated = image.copy()
    
    # Create Green Text Overlay
    green_layer = np.zeros_like(image)
    green_layer[:] = (0, 255, 0)
    
    # Blend
    mask_inv = cv2.bitwise_not(binary_text)
    
    # Areas where text is present -> Green
    # We use addWeighted to make it look like highlighter
    res = cv2.bitwise_and(green_layer, green_layer, mask=binary_text)
    final = cv2.addWeighted(annotated, 0.7, res, 0.3, 0) # Subtle highlight
    
    return {
        "processed_image": final,
        "binary_mask": binary_text,
        "metrics": {
            "readable_area_ratio": float(round(np.sum(binary_text > 0) / binary_text.size, 3))
        }
    }
