import cv2
import numpy as np

def _segment_coin_region(image):
    """
    Segment the coin from background without assuming shape.
    Uses Otsu + corner heuristic, with optional GrabCut-style border=background.
    Returns binary mask of the main foreground object (coin).
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Otsu threshold
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    # Assume corners are background: if corners are bright, object is dark
    corners = np.concatenate([
        binary[0:20, 0:20].ravel(),
        binary[0:20, -20:].ravel(),
        binary[-20:, 0:20].ravel(),
        binary[-20:, -20:].ravel()
    ])
    if np.mean(corners) > 127:
        binary = cv2.bitwise_not(binary)

    # Morphological cleanup
    kernel = np.ones((5, 5), np.uint8)
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

    # Keep largest connected component (the coin)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    if num_labels <= 1:
        return binary
    sizes = stats[1:, cv2.CC_STAT_AREA]
    largest_id = np.argmax(sizes) + 1
    mask = np.zeros_like(binary)
    mask[labels == largest_id] = 255
    return mask


def _equivalent_diameter(area):
    """Diameter of a circle with the same area (for scale/reference)."""
    if area <= 0:
        return 0.0
    return 2.0 * np.sqrt(area / np.pi)


def process_coin(image):
    """
    Pipeline for Old Coins (any shape):
    1. Segment coin from background (shape-agnostic: contours, not circles).
    2. Use largest contour as coin boundary; measure bbox and equivalent diameter.
    3. Embossing enhancement (high-pass) on the coin region.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    annotated = image.copy()

    # 1. Segment coin region (any shape)
    mask = _segment_coin_region(image)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        # Fallback: use full image as "coin" so we still get detail map
        mask = np.ones_like(gray) * 255
        diameter_px = int(min(gray.shape[:2]))
        bbox_w, bbox_h = gray.shape[1], gray.shape[0]
        area_px = gray.size
    else:
        # Largest contour = coin (works for circle, oval, irregular)
        coin_contour = max(contours, key=cv2.contourArea)
        area_px = cv2.contourArea(coin_contour)
        if area_px < 100:
            mask = np.ones_like(gray) * 255
            diameter_px = int(min(gray.shape[:2]))
            bbox_w, bbox_h = gray.shape[1], gray.shape[0]
            area_px = gray.shape[0] * gray.shape[1]
        else:
            # Draw contour (actual shape) and bounding box
            cv2.drawContours(annotated, [coin_contour], -1, (0, 255, 0), 2)
            x, y, bbox_w, bbox_h = cv2.boundingRect(coin_contour)
            cv2.rectangle(annotated, (x, y), (x + bbox_w, y + bbox_h), (0, 0, 255), 2)
            # Fill mask with contour for embossing
            mask = np.zeros_like(gray)
            cv2.drawContours(mask, [coin_contour], -1, 255, -1)
            diameter_px = int(round(_equivalent_diameter(area_px)))

    # 2. Detail / "depth-like" map (traditional CV): boost contrast inside coin mask
    # Use edge/relief strength + per-mask normalization + CLAHE so the mapped part is clear.
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Relief strength: combine Laplacian and gradient magnitude (more robust across lighting)
    lap = cv2.Laplacian(blurred, cv2.CV_32F, ksize=3)
    lap = cv2.convertScaleAbs(lap)
    gx = cv2.Sobel(blurred, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(blurred, cv2.CV_32F, 0, 1, ksize=3)
    grad = cv2.magnitude(gx, gy)
    grad = cv2.convertScaleAbs(grad)

    relief = cv2.addWeighted(lap, 0.6, grad, 0.4, 0)

    # Masked normalization: normalize based on coin pixels only (prevents \"all dark\" maps)
    coin_pixels = relief[mask > 0]
    if coin_pixels.size > 0:
        lo = int(np.percentile(coin_pixels, 5))
        hi = int(np.percentile(coin_pixels, 98))
        if hi <= lo:
            hi = lo + 1
        relief_norm = np.clip((relief.astype(np.float32) - lo) * (255.0 / (hi - lo)), 0, 255).astype(np.uint8)
    else:
        relief_norm = cv2.normalize(relief, None, 0, 255, cv2.NORM_MINMAX)

    # Local contrast enhancement (CLAHE) on the coin region
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    relief_clahe = clahe.apply(relief_norm)

    # Zero out background so heatmap focuses on coin only
    relief_masked = cv2.bitwise_and(relief_clahe, relief_clahe, mask=mask)

    # High-contrast colormap for clearer viewing
    detail_map = cv2.applyColorMap(relief_masked, cv2.COLORMAP_INFERNO)

    return {
        "processed_image": annotated,
        "detail_map": detail_map,
        "metrics": {
            "diameter_pixels": diameter_px,
            "area_pixels": int(area_px),
            "bbox_width_px": int(bbox_w),
            "bbox_height_px": int(bbox_h),
        }
    }
