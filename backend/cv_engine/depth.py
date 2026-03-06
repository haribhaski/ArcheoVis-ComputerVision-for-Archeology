import cv2
import numpy as np

def estimate_depth_sfs(image):
    """
    Estimates a depth map using a simple "Dark-is-Deep" (Shape-from-Shading approximation)
    assumption, common for single-image relief estimation.
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image

    # Invert: Shadows/Dark areas are often deeper in inscriptions
    # For some objects (like white statues), this might need inversion logic toggle.
    # Assuming "carved in" text -> darker = deeper.
    # We invert pixel values so that darker (low value) becomes "deep" (low height)
    # Actually, standard depth maps: Brighter = Closer/Higher.
    # Deep groove = Dark. So simple grayscale is already a rough depth map.
    
    # 1. Denoise
    depth_map = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # 2. Normalize to 0-255
    depth_map = cv2.normalize(depth_map, None, 0, 255, cv2.NORM_MINMAX)
    
    # 3. Create a heatmap for visualization
    depth_heatmap = cv2.applyColorMap(depth_map, cv2.COLORMAP_JET)
    
    return depth_map, depth_heatmap

def calculate_volume_index(depth_map, mask=None):
    """
    Calculates a "Relative Volumetric Index" by integrating depth values.
    Deeper (darker) pixels contribute less to "material volume" if we assume
    brightness = height.
    
    Returns:
        float: A unitless index representing the estimated volume of the surface.
    """
    # Assuming Brighter = Higher surface.
    # Volume = Sum of pixel intensities.
    if mask is not None:
        valid_pixels = depth_map[mask > 0]
        volume = np.sum(valid_pixels)
    else:
        volume = np.sum(depth_map)
        
    # Scale down to avoid huge numbers
    return float(volume) / 1000.0
