import cv2
import numpy as np

def measure_dimensions(image, reference_width, mask=None):
    """
    Calculates physical dimensions of the foreground object based on a reference width
    provided in arbitrary units. The unit (mm, cm, inches, etc.) is up to the caller.

    If a mask is supplied, measurements refer to the masked bounding box. Otherwise,
    the full image dimensions are used.
    """
    height_px, width_px = image.shape[:2]
    
    # units per pixel
    pixel_ratio = reference_width / width_px
    
    real_width = width_px * pixel_ratio
    real_height = height_px * pixel_ratio
    
    roi_dims = None
    
    if mask is not None:
        # Find bounding box of the non-zero mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            largest_cnt = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest_cnt)
            
            roi_width = w * pixel_ratio
            roi_height = h * pixel_ratio
            
            roi_dims = {
                "width": float(roi_width),
                "height": float(roi_height),
                "bbox": (int(x), int(y), int(w), int(h))
            }
            
    return {
        "image_width": float(real_width),
        "image_height": float(real_height),
        "pixel_ratio": float(pixel_ratio),
        "roi_dimensions": roi_dims
    }
