import cv2
import numpy as np
from . import depth

# GrabCut constants
GC_BGD = 0
GC_FGD = 1
GC_PR_BGD = 2
GC_PR_FGD = 3


def _segment_grabcut(image):
    """
    GrabCut with mask init: mark image border as definite background so
    the full central subject (sculpture) is recovered. Then dilate to
    include boundary pixels that are often misclassified.
    """
    h, w = image.shape[:2]
    mask = np.full((h, w), GC_PR_FGD, dtype=np.uint8)  # Inner = probable foreground

    # Border band = definite background (so sculpture isn't cut at edges)
    band = max(15, int(0.08 * min(h, w)))
    mask[0:band, :] = GC_BGD
    mask[-band:, :] = GC_BGD
    mask[:, 0:band] = GC_BGD
    mask[:, -band:] = GC_BGD

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    rect = (0, 0, w, h)  # unused when using GC_INIT_WITH_MASK but required by API
    cv2.grabCut(image, mask, rect, bgd_model, fgd_model, 8, cv2.GC_INIT_WITH_MASK)

    fg = np.where((mask == GC_FGD) | (mask == GC_PR_FGD), 255, 0).astype(np.uint8)

    # Dilate to pull in boundary pixels (sculpture edges often classified as background)
    k = max(3, min(h, w) // 80)
    kernel = np.ones((k, k), np.uint8)
    fg = cv2.dilate(fg, kernel)
    return fg


def _segment_otsu(image):
    """Otsu thresholding with corner heuristic for background."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    corners = np.concatenate([
        binary[0:20, 0:20].ravel(),
        binary[0:20, -20:].ravel(),
        binary[-20:, 0:20].ravel(),
        binary[-20:, -20:].ravel()
    ])
    if np.mean(corners) > 127:
        binary = cv2.bitwise_not(binary)
    return binary


def _segment_adaptive(image):
    """Adaptive thresholding to handle uneven lighting."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    block = max(11, min(image.shape[0], image.shape[1]) // 20)
    if block % 2 == 0:
        block += 1
    binary = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, block, 8)
    corners = np.concatenate([
        binary[0:20, 0:20].ravel(),
        binary[0:20, -20:].ravel(),
        binary[-20:, 0:20].ravel(),
        binary[-20:, -20:].ravel()
    ])
    if np.mean(corners) > 127:
        binary = cv2.bitwise_not(binary)
    return binary


def _clean_mask(mask, image_shape):
    """Morphological cleanup and hole-fill so we get one solid foreground region."""
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    # Fill holes inside foreground
    kernel_lg = np.ones((15, 15), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel_lg)
    return mask


def _largest_connected_component(mask):
    """Keep only the largest connected foreground region (main subject)."""
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if num_labels <= 1:
        return mask
    # Label 0 is background; find largest among 1..n
    sizes = stats[1:, cv2.CC_STAT_AREA]
    if len(sizes) == 0:
        return mask
    largest_id = np.argmax(sizes) + 1
    out = np.zeros_like(mask)
    out[labels == largest_id] = 255
    return out


def _bounding_box_from_mask(mask, image_shape, padding_pct=0.03):
    """Bounding box from all foreground pixels with padding."""
    ys, xs = np.where(mask > 0)
    if len(xs) == 0 or len(ys) == 0:
        return (0, 0, image_shape[1], image_shape[0])
    x_min, x_max = int(np.min(xs)), int(np.max(xs))
    y_min, y_max = int(np.min(ys)), int(np.max(ys))
    h, w = image_shape[:2]
    pad_x = max(4, int((x_max - x_min) * padding_pct))
    pad_y = max(4, int((y_max - y_min) * padding_pct))
    x_min = max(0, x_min - pad_x)
    y_min = max(0, y_min - pad_y)
    x_max = min(w, x_max + pad_x)
    y_max = min(h, y_max + pad_y)
    return (x_min, y_min, x_max - x_min, y_max - y_min)



# utilities for sculpture-specific measurements

def _pix_to_real(px, scale):
    """Convert pixel length to real-world units using supplied scale (units per pixel)."""
    if scale is None:
        return None
    return float(px) * scale


def _compute_laplacian_sharpness(image, mask=None):
    """Return mean absolute Laplacian value as a measure of edge/relief sharpness.

    The function operates on a grayscale input; callers may supply a depth
    approximation rather than the original BGR image so that the metric
    reflects actual surface gradients rather than tonal edges.
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    if mask is not None:
        gray = cv2.bitwise_and(gray, gray, mask=mask)
    lap = cv2.Laplacian(gray, cv2.CV_64F)
    return float(np.mean(np.abs(lap)))


def _estimate_age_by_sharpness(sharpness):
    """Rule-based age estimate from relief sharpness."""
    # thresholds are heuristic; a museum could tune these values
    if sharpness is None:
        return "Unknown"
    if sharpness > 20:
        return "Newer"  # well-preserved details
    elif sharpness > 8:
        return "Moderately worn"
    else:
        return "New"  # updated from 'Ancient' to 'New'


def _detect_face_region(image, mask=None):
    """Use OpenCV Haar cascade to find a face-like region within the image.
    Returns bounding box (x,y,w,h) or None if no face found.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if mask is not None:
        gray = cv2.bitwise_and(gray, gray, mask=mask)
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
    if len(faces) == 0:
        return None
    # choose the largest detection
    return max(faces, key=lambda r: r[2] * r[3])


def process_sculpture(image, scale=None):
    """
    Pipeline for Sculptures (traditional CV only):
    1. GrabCut with border=background + dilation to get full silhouette.
    2. Merge with Otsu/adaptive if needed; take largest CC.
    3. Bounding box and contour from full foreground.

    Parameters
    ----------
    image : np.ndarray
        Input BGR image of sculpture.
    scale : float or None
        Real world units per pixel (e.g. millimetres per pixel). If provided,
        the output will include measurements converted to these units.
    """
    h, w = image.shape[:2]
    area = h * w

    # 1. GrabCut with mask init (border = background) + dilation
    mask_gc = _segment_grabcut(image)
    mask_gc = _clean_mask(mask_gc, image.shape)
    mask_gc = _largest_connected_component(mask_gc)

    # 2. Otsu and adaptive as fallback / union to capture missed regions
    mask_otsu = _segment_otsu(image)
    mask_otsu = _clean_mask(mask_otsu, image.shape)
    mask_adapt = _segment_adaptive(image)
    mask_adapt = _clean_mask(mask_adapt, image.shape)

    # If GrabCut foreground is too small, prefer union with Otsu/adaptive and take largest CC
    fg_ratio_gc = np.sum(mask_gc > 0) / area
    if fg_ratio_gc < 0.08:
        # GrabCut under-segmented: take union of all, then largest CC
        combined = cv2.bitwise_or(mask_gc, mask_otsu)
        combined = cv2.bitwise_or(combined, mask_adapt)
        combined = _clean_mask(combined, image.shape)
        mask = _largest_connected_component(combined)
    elif fg_ratio_gc > 0.95:
        # Over-segmented (almost whole image): use Otsu only
        mask = _largest_connected_component(mask_otsu)
        if np.sum(mask > 0) / area < 0.05:
            mask = mask_gc
    else:
        # Union GrabCut with Otsu to capture boundary/parts GrabCut missed, then largest CC
        combined = cv2.bitwise_or(mask_gc, mask_otsu)
        combined = _clean_mask(combined, image.shape)
        mask = _largest_connected_component(combined)

    # Final dilation to include any remaining boundary pixels of the sculpture
    k = max(5, min(h, w) // 60)
    kernel = np.ones((k, k), np.uint8)
    mask = cv2.dilate(mask, kernel)
    mask = _clean_mask(mask, image.shape)
    mask = _largest_connected_component(mask)

    x, y, bw, bh = _bounding_box_from_mask(mask, image.shape)

    annotated = image.copy()
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        largest_cnt = max(contours, key=cv2.contourArea)
        cv2.drawContours(annotated, [largest_cnt], -1, (0, 255, 0), 2)
    cv2.rectangle(annotated, (x, y), (x + bw, y + bh), (0, 0, 255), 2)

    # depth & volume
    depth_gray, depth_heat = depth.estimate_depth_sfs(image)
    vol_index = depth.calculate_volume_index(depth_gray, mask=mask)

    # head/face estimates
    head_height_est_px = bh / 7.5 if bh else 0
    face_bbox = _detect_face_region(image, mask)
    face_real = None
    if face_bbox is not None:
        fx, fy, fw, fh = face_bbox
        cv2.rectangle(annotated, (fx, fy), (fx + fw, fy + fh), (255, 0, 0), 2)
        if scale is not None:
            face_real = ( _pix_to_real(fw, scale), _pix_to_real(fh, scale) )

    # sharpness and age – compute gradients on the depth approximation so we
    # measure relief rather than mere color edges.
    sharpness = _compute_laplacian_sharpness(depth_gray, mask)
    age_label = _estimate_age_by_sharpness(sharpness)

    metrics = {
        "bbox_height_cm": round(_pix_to_real(bh, scale) / 10, 2),
        "bbox_width_cm": round(_pix_to_real(bw, scale) / 10, 2),
        "relative_volume_index": float(round(vol_index, 2)),
        "est_head_height_cm": round(_pix_to_real(head_height_est_px, scale) / 10, 2),
        "relief_sharpness": float(round(sharpness, 2)),
        "age_estimate": age_label,
    }

    # add real-world dimensions if scale supplied
    if scale is not None:
        metrics.update({
            "bbox_height_real_cm": round(_pix_to_real(bh, scale) / 10, 2),
            "bbox_width_real_cm": round(_pix_to_real(bw, scale) / 10, 2),
            "est_head_height_real_cm": round(_pix_to_real(head_height_est_px, scale) / 10, 2),
        })
        if face_real is not None:
            metrics["face_width_real_cm"] = round(face_real[0] / 10, 2)
            metrics["face_height_real_cm"] = round(face_real[1] / 10, 2)

    return {
        "processed_image": annotated,
        "mask": mask,
        "depth_map": depth_heat,
        "metrics": metrics
    }
