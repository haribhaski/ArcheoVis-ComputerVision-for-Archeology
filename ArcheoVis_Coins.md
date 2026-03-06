# ArcheoVis: Coins Pipeline (`/coins`)

This pipeline is specifically engineered for ancient numismatics, capable of mapping fractured, irregular object boundaries and mathematically extracting nearly invisible, faded embossing patterns.

## 1. Technical Methodology (How it Works)

The system works under the assumption that historical coins are rarely perfect, undamaged circles:

1.  **Shape-Agnostic Segmentation**: Instead of utilizing standard Hough Circle Transforms (which fail on chipped or irregularly struck historical coins), the system uses Otsu Thresholding coupled with morphological cleanup (dilation/erosion). This forces the system to trace the exact, potentially fractured outline of the physical object.
2.  **Equivalent Diameter Calculation**: To standardize data for archaeologists, if the object is heavily fractured or misshapen, the system calculates the equivalent mathematical diameter as if that captured surface area were perfectly circular.
3.  **Detail Embossing & High-Pass Filtering**: The core challenge with coins is faded relief. The isolated coin region is passed through a high-pass filter utilizing both Laplacian edge detection and Sobel gradient magnitudes. This radically isolates the structural relief of the coin face regardless of its color.
4.  **Masked Gradient Normalization**: Critically, the contrast of these detected gradients is stretched and normalized strictly *within the boundaries of the segmented coin mask*. This prevents the dark background of the image from artificially skewing the contrast, pouring maximum algorithmic power into defining the coin's faded face.
5.  **Localized CLAHE Tuning**: A final localized CLAHE sweep is conducted exclusively over this gradient map to pop the detailed geometry of text and effigies out of the background noise.

## 2. Output Generation & Data Specifications

The pipeline outputs highly enhanced visual references to aid in identification and translation:

### Visual Outputs Generated:
*   **Processed Image**: Displays the original image overlaid with a precise green contour map hugging the coin's actual irregular shape, surrounded by a red bounding box marking its absolute outermost dimensions.
*   **Detail Map**: A specialized, high-contrast ("Inferno" colormap) output. It radically enhances faded reliefs, crests, and text, frequently making entirely illegible coins readable to historians.

### Extracted Specifications (Metrics returned in JSON):
*   `area_pixels`: The exact mapped geometric surface area of the artifact.
*   `diameter_pixels`: The equivalent pixel diameter if the irregular area were mathematically forced into a perfect circle.
*   `estimated_diameter`: Utilizes the provided `ref_width` to automatically scale and output the real-world diameter in the archaeologist's requested measurement unit (mm, cm, etc).
