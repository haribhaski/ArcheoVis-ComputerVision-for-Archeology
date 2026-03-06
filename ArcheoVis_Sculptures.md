# ArcheoVis: Sculptures Pipeline (`/sculptures`)

This pipeline focuses on the accurate 2D-to-3D segmentation, precise physical dimension measurement, facial extraction, and algorithmic age estimation of historical statues and sculptures.

## 1. Technical Methodology (How it Works)

The engine utilizes an array of segmentations and cascade classifiers to fully map the subject:

1.  **Algorithmic Segmentation (GrabCut)**: The primary mechanism is OpenCV's GrabCut algorithm. The system automatically initializes the image's borders as "definite background". Iteratively processing color models, GrabCut slices the core subject (the sculpture) cleanly away from complex backgrounds.
2.  **Fallback Aggregation Strategy**: GrabCut alone can sometimes miscategorize edges. The system simultaneously runs Otsu Thresholding and Adaptive Thresholding. It fuses these output masks, selecting only the largest connected component to ensure the entire statue is captured seamlessly without disjointed background artifacts.
3.  **Physical Dimension Scaling**: The API accepts a `ref_width` (e.g., the known width of the image framework in mm or cm). It calculates a real-world pixel-to-unit ratio. By computing the outermost bounding box of the generated mask, it maps the exact physical dimensions of the object with no human intervention.
4.  **Targeted Face Detection**: Using Haar Cascades (`haarcascade_frontalface_default`), the engine sweeps specifically within the bounds of the segmented sculpture to locate facial topography. If found, it establishes a secondary bounding box to measure the physical dimensions of the face separately.
5.  **Age & Era Estimation (Relief Analysis)**: The system generates a grayscale depth approximation of the surface and calculates its Laplacian gradient (a measure of sharpness). Sharper, deeper relief returns high values indicating high preservation (classified as "Newer"). Softer gradients indicate significant weathering and aging (classified as "Moderately worn" or "New/Ancient").
6.  **Volumetric Estimation**: By mathematically integrating the pixel values of the depth map exclusively within the segmented mask boundary, the system produces a deterministic, relative physical volumetric index of the sculpture.

## 2. Output Generation & Data Specifications

The API returns comprehensive visual data alongside an array of physical and chronological metrics:

### Visual Outputs Generated:
*   **Processed Image**: The isolated sculpture is displayed in place. The system draws green bounding boxes highlighting the full extremity of the artifact, and separate blue bounding boxes explicitly isolating the detected facial region.
*   **Depth Map**: Visualizes the 3D surface relief of the sculpture using a localized heatmap.

### Extracted Specifications (Metrics returned in JSON):
*   `bbox_width_real_cm` & `bbox_height_real_cm`: The full, scaled physical width and height of the sculpture based on the reference unit.
*   `face_width_real_cm` & `face_height_real_cm`: The distinct real-world dimensions of just the statue's face.
*   `relative_volume_index`: A unitless index representing the estimated physical volume of the surface geometry.
*   `relief_sharpness`: A numeric Laplacian value representing surface degradation.
*   `age_estimate`: The categorical classification of the artifact ("Newer", "Moderately worn", "Ancient") based entirely on the mathematical wear calculated above.
