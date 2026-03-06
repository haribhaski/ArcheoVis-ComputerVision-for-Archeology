import React, { useState } from 'react';
import Sidebar from './components/Sidebar';
import Canvas from './components/Canvas';
import { uploadImage } from './api';
import './App.css';

function App() {
    const [mode, setMode] = useState('inscriptions');
    const [originalImage, setOriginalImage] = useState(null);
    const [imageFile, setImageFile] = useState(null);
    const [processedImage, setProcessedImage] = useState(null);
    const [depthMap, setDepthMap] = useState(null);
    const [resultData, setResultData] = useState(null);
    const [processing, setProcessing] = useState(false);
    const [refWidth, setRefWidth] = useState(100);
    const [unit, setUnit] = useState('mm');

    const handleImageUpload = (e) => {
        const file = e.target.files[0];
        if (file) {
            setOriginalImage(URL.createObjectURL(file));
            setImageFile(file);
            setProcessedImage(null);
            setDepthMap(null);
            setResultData(null);
        }
    };

    const handleProcess = async () => {
        if (!imageFile) {
            alert("Please upload an image first!");
            return;
        }

        setProcessing(true);
        try {
            const result = await uploadImage(imageFile, mode, refWidth, unit);
            if (result.processed_image) setProcessedImage(result.processed_image);
            if (result.depth_map) setDepthMap(result.depth_map);
            if (result.data) setResultData(result.data);
        } catch (error) {
            console.error("Processing failed:", error);
            alert("Processing failed. Check backend console.");
        } finally {
            setProcessing(false);
        }
    };

    return (
        <div className="app-container" style={{ display: 'flex', height: '100vh', background: 'var(--bg-dark)', color: 'white' }}>
            <Sidebar
                mode={mode}
                setMode={setMode}
                onProcess={handleProcess}
                processing={processing}
                refWidth={refWidth}
                setRefWidth={setRefWidth}
                unit={unit}
                setUnit={setUnit}
            />

            <div className="main-content" style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
                <header style={{ padding: '20px 24px', borderBottom: '1px solid var(--border-color)', background: 'rgba(26, 31, 58, 0.4)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <label style={{ display: 'flex', alignItems: 'center', gap: '10px', cursor: 'pointer', padding: '10px 16px', background: 'rgba(251, 191, 36, 0.1)', border: '2px dashed var(--accent-gold)', borderRadius: '8px', color: 'var(--text-primary)', fontWeight: '500', transition: 'all 0.2s' }}>
                            📁 Upload Image
                            <input
                                type="file"
                                accept="image/*"
                                onChange={handleImageUpload}
                                style={{ display: 'none' }}
                            />
                        </label>
                        {originalImage && <span style={{ color: 'var(--accent-blue)', fontSize: '0.9rem' }}>✓ Image loaded</span>}
                    </div>
                </header>

                <Canvas
                    originalImage={originalImage}
                    processedImage={processedImage}
                    depthMap={depthMap}
                    resultData={resultData}
                />
            </div>
        </div>
    );
}

export default App;
