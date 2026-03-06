# ArcheoVis: Digital Epigraphy and Artifact Analysis

## 1. Project Overview & Methodology
The ArcheoVis project is an advanced computer vision application tailored for archaeological artifact analysis. It provides dedicated pipelines to digitally examine four distinct artifact categories: Stone Inscriptions, Sculptures, Coins, and Palm-leaf Manuscripts. 

The core technological approach emphasizes **non-destructive digital analysis**. Instead of relying on manual physical measurements or subjective human assessment, ArcheoVis utilizes deterministic image processing, algorithmic segmentation, and Shape-from-Shading (SfS) techniques. This provides archaeologists with objective, reproducible, and quantified data directly from standard 2D photographs.

The project is built on a modern stack:
*   **Backend framework**: FastAPI (Python) for asynchronous, high-performance API endpoints.
*   **Computer Vision Engine**: OpenCV (`cv2`) and NumPy for matrix-level image manipulation and analytical algorithms.

---

## 2. Stone Inscriptions Pipeline (`/inscriptions`)
This pipeline addresses the challenge of digital epigraphy—extracting and measuring carved text from weathered stone surfaces.

### How it works
1.  **Illumination Normalization:** The input image undergoes normalization to mitigate uneven lighting or shadows on the stone surface.
2.  **Contrast Enhancement:** Contrast Limited Adaptive Histogram Equalization (CLAHE) is applied to locally boost the contrast between the text carvings and the stone face.
3.  **Segmentation:** Adaptive Gaussian Thresholding is used to binarize the image and isolate the carved text strokes from the background stone texture.
4.  **Stroke Width Estimation:** A Distance Transform (`cv2.distanceTransform`) is applied to the binary text mask. By calculating the distance from every text pixel to the nearest non-text pixel, the algorithm mathematically estimates the average physical stroke width of the carvings.
5.  **Depth Map Generation:** A Shape-from-Shading approximation converts the grayscale image into a continuous "heatmap," visualizing the physical depth of the inscriptions based on captured shadows.

### Output Generation & Specifications
*   **Output Views:**
    *   **Processed Image:** The original image returned with the segmented text electronically highlighted in bright red.
    *   **Depth Map:** A color-coded heatmap isolating depth variances.
*   **Data Specifications:**
    *   `avg_stroke_width_px`: The mathematically derived average width of the carved text.
    *   `text_area_ratio`: The percentage of the stone surface covered by text.

---

## 3. Sculptures Pipeline (`/sculptures`)
This pipeline focuses on the accurate segmentation, dimension measurement, and era estimation of 3D statues captured in 2D.

### How it works
1.  **Algorithmic Segmentation (GrabCut):** The system uses OpenCV's GrabCut algorithm. By automatically initializing the image borders as "definite background," it iteratively processes standard background/foreground color models to slice the sculpture cleanly out of the image.
2.  **Fallback Aggregation:** To ensure high accuracy, the system cross-references the GrabCut mask with Otsu thresholding and Adaptive thresholding masks. It fuses these predictions and selects the largest connected component to ensure the entire statue is captured seamlessly without disjointed background noise.
3.  **Detailed Measurement:** Given a single reference width (e.g., the known width of the image in mm), the algorithm calculates a real-world pixel-to-unit ratio. By computing the bounding box of the generated mask, it extracts exact physical dimensions of the object.
4.  **Face Detection:** Using Haar Cascades (`haarcascade_frontalface_default`), the engine sweeps the segmented sculpture area to locate facial features. If found, it measures the physical dimensions of the face separately.
5.  **Relief Analysis and Era Estimation:** The system generates a grayscale depth approximation and calculates its Laplacian gradient (sharpness). Sharper, deeper relief indicates better preservation (labeled "Newer"), whereas softer, lower gradients suggest significant weathering (labeled "Moderately worn" or "New/Ancient").
6.  **Volumetric Index:** Integrating the depth pixel values across the segmented mask area produces a relative volumetric index of the sculpture.

### Output Generation & Specifications
*   **Output Views:**
    *   **Processed Image:** Displays the isolated sculpture with bounding boxes drawn highlighting the entire artifact and explicitly isolating the facial region.
    *   **Depth Map:** Visualizes the 3D surface relief.
*   **Data Specifications:**
    *   `bbox_width_real_cm` & `bbox_height_real_cm`: The total physical width and height of the sculpture.
    *   `face_width_real_cm` & `face_height_real_cm`: Real-world dimensions of the sculpture's face.
    *   `relative_volume_index`: Estimated physical volume.
    *   `relief_sharpness`: Numeric value representing surface degradation.
    *   `age_estimate`: Categorical classification based on wear.

---

## 4. Coins Pipeline (`/coins`)
This pipeline specializes in identifying ancient numismatic artifacts, accurately mapping their irregular boundaries, and extracting faded embossing patterns.

### How it works
1.  **Shape-Agnostic Segmentation:** Recognizing that ancient coins are rarely perfectly circular, the system uses Otsu thresholding coupled with morphological cleanup (opening/closing). This traces the exact, potentially fractured outline of the coin rather than attempting to fit a perfect circle.
2.  **Detail Embossing:** The isolated coin region undergoes high-pass filtering. The algorithm fuses Laplacian edge detection and Sobel gradient magnitudes. 
3.  **Masked Normalization:** The contrast of these detected gradients is stretched and normalized strictly within the boundaries of the coin. This prevents the dark background from skewing the contrast, ensuring maximum visibility of the coin's faded face.

### Output Generation & Specifications
*   **Output Views:**
    *   **Processed Image:** Shows the original image with a tight contour map hugging the coin's actual irregular shape, along with a standard bounding box.
    *   **Detail Map:** A high-contrast ("Inferno" colormap) output that drastically enhances faded engravings, making illegible coins readable.
*   **Data Specifications:**
    *   `diameter_pixels`: The equivalent diameter if the irregular area were mathematically forced into a perfect circle.
    *   `estimated_diameter`: Uses the provided `ref_width` to automatically output the real-world diameter in the requested measurement unit.

---

## 5. Palm-leaf Manuscripts Pipeline (`/manuscripts`)
This pipeline addresses flat, organic, deeply weathered literary artifacts where ink has faded into the background material.

### How it works
1.  **Contrast Equalization:** Standard CLAHE with an aggressive clipping limit (4.0) is utilized to separate the faded dark ink from the darkened, aged palm-leaf background.
2.  **Adaptive Text Thresholding:** The system passes the enhanced image through an Adaptive Gaussian Mean threshold. Unlike global thresholding where half the text might disappear due to lighting gradients, this calculates localized thresholds. It ensures text in shadows is extracted just as accurately as text in brightly lit areas.
3.  **Noise Clean-up:** A small morphological opening kernel is run across the output to erase salt-and-pepper noise without destroying fine script tails.

### Output Generation & Specifications
*   **Output Views:**
    *   **Processed Image:** A blended overlay where the exact text isolated by the algorithm is painted completely green, simulating a "digital highlighter" over the original manuscript to dramatically improve readability for translation.
*   **Data Specifications:**
    *   `readable_area_ratio`: Calculates the exact proportion of legible text vs blank or completely destroyed manuscript area.
