# ArcheoVis: Palm-leaf Manuscripts Pipeline (`/manuscripts`)

This pipeline addresses the specific photometric challenges of flat, organic, deeply weathered digital documents where ancient ink has often faded and blended entirely into the deteriorated background material.

## 1. Technical Methodology (How it Works)

The pipeline focuses on radical contrast separation between text strokes and organic interference:

1.  **Aggressive Contrast Equalization**: The system engages standard Contrast Limited Adaptive Histogram Equalization (CLAHE) but utilizes an unusually aggressive clipping limit (4.0). This separates the extremely faint, faded dark ink values from the darkened, aged palm-leaf or parchment background.
2.  **Adaptive Text Thresholding**: The system passes the contrast-enhanced image through an Adaptive Gaussian Mean threshold map. Unlike global image thresholding (where half the manuscript's text might disappear due to lighting gradients across an uneven page), Gaussian Mean calculates localized thresholds for tiny distinct blocks of the image. This guarantees that text sitting in a dark shadow is extracted just as accurately as text sitting under a bright photographic lamp.
3.  **Morphological Noise Eradication**: Because high-end contrast separation generates "salt and pepper" artifacting out of organic textures of the leaf, a small morphological opening kernel is run across the thresholded output. This effectively deletes background static noise without destroying the fine tails and loops of the recognized ancient script.

## 2. Output Generation & Data Specifications

The system outputs a radically clarified view of the document to accelerate human translation and preservation mapping:

### Visual Outputs Generated:
*   **Processed Image**: Rather than returning a completely black and white file, the pipeline returns a blended color overlay. The exact text strokes isolated by the algorithm are painted completely neon green and superimposed back over the original full-color manuscript. This acts as a perfect "digital highlighter," drastically improving readability while maintaining the context of the underlying artifact's condition.

### Extracted Specifications (Metrics returned in JSON):
*   `readable_area_ratio`: Calculates the exact, mathematical proportion of legible text that the algorithm successfully extracted versus the blank, faded, or completely destroyed surface area of the manuscript. This gives conservators immediate, quantified metrics on document decay.
