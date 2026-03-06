# ArcheoVis: Stone Inscriptions Pipeline (`/inscriptions`)

This pipeline addresses the distinct challenge of digital epigraphy—extracting and precisely measuring carved text from weathered or damaged stone surfaces.

## 1. Technical Methodology (How it Works)

The pipeline processes input images through a sequence of computer vision algorithms to digitally isolate the text:

1.  **Illumination Normalization**: The immediate challenge with stone is that uneven lighting or natural shadows can obscure carvings. The input image undergoes normalization to mathematically flatten out sweeping lighting gradients across the stone surface.
2.  **Contrast Enhancement (CLAHE)**: Contrast Limited Adaptive Histogram Equalization is applied. This locally boosts the contrast between the text carvings (which are typically slightly darker due to miniature shadows) and the surrounding stone face, without blowing out the highlights of the whole image.
3.  **Adaptive Segmentation**: Adaptive Gaussian Thresholding (`cv2.adaptiveThreshold`) binarizes the image. By calculating thresholds on small, localized blocks of the image rather than a single global value, the algorithm successfully segments text strokes even if one half of the stone is in sunlight and the other is in deep shadow.
4.  **Stroke Width Estimation**: A Distance Transform (`cv2.distanceTransform`) is run against the binary text mask. The algorithm measures the exact mathematical distance from every text pixel to the nearest non-text pixel. Averaging these distances provides a mathematically rigorous estimation of the physical stroke width of the carvings.
5.  **Relief/Depth Mapping**: To understand the 3D nature of the carvings, a Shape-from-Shading (SfS) approximation converts the grayscale tonal values into a heat map, treating dark shadows as deeper physical relief.

## 2. Output Generation & Data Specifications

The API concludes by returning processed views and highly specific, quantified metadata:

### Visual Outputs Generated:
*   **Processed Image**: Computes the original stone image but electronically highlights the segmented text mask in bright red. This provides the archaeologist with a crystal-clear "Digitized" view of the epigraphy.
*   **Depth Map**: Outputs a color-coded heatmap (using OpenCV's Jet colormap) isolating and visualizing the depth variances the algorithm detected in the stone face.

### Extracted Specifications (Metrics returned in JSON):
*   `avg_stroke_width_px`: The mathematically derived average width of the carved letters across the entire analyzed surface.
*   `text_area_ratio`: Calculates exactly what percentage of the stone's surface is covered by carvings versus blank stone.
