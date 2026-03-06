const API_URL = "/api"; // Relative path due to proxy

export const uploadImage = async (file, endpoint, refWidth, unit, formData = new FormData()) => {
    formData.append("file", file);
    formData.append("ref_width", refWidth);
    formData.append("unit", unit);

    try {
        const response = await fetch(`${API_URL}/${endpoint}`, {
            method: "POST",
            body: formData,
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error("API Error:", error);
        throw error;
    }
};
