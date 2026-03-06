import cv2
import numpy as np

def normalize_illumination(image):
    """
    Corrects uneven lighting using background estimation (division method).
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
        
    # Estimate background: Large Gaussian blur removes details, keeps lighting
    kernel_size = 51  # Adjust based on image resolution
    background = cv2.GaussianBlur(gray, (kernel_size, kernel_size), 0)
    
    # Avoid division by zero
    background[background == 0] = 1
    
    # Division: (Original / Background) * 255
    # This flattens the lighting
    normalized = (gray.astype(float) / background.astype(float)) * 255
    normalized = np.clip(normalized, 0, 255).astype(np.uint8)
    
    return normalized

def apply_clahe(image, clip_limit=3.0, grid_size=(8,8)):
    """Applies Contrast Limited Adaptive Histogram Equalization."""
    if len(image.shape) == 3:
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=grid_size)
        cl = clahe.apply(l)
        limg = cv2.merge((cl,a,b))
        return cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
    else:
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=grid_size)
        return clahe.apply(image)

def apply_gamma(image, gamma=1.0):
    """Applies Gamma Correction."""
    invGamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** invGamma) * 255
        for i in np.arange(0, 256)]).astype("uint8")
    return cv2.LUT(image, table)
