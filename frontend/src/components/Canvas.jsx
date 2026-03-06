import React, { useState } from 'react';

export default function Canvas({ originalImage, processedImage, depthMap, resultData }) {
    const [viewMode, setViewMode] = useState('processed'); // 'processed' or 'depth'

    // Format metrics into a readable list (no overlay on image)
    const renderMetrics = () => {
        if (!resultData) return null;

        const metricsWithUnits = {
            'bbox_height_real': resultData.unit,
            'bbox_width_real': resultData.unit,
            'est_head_height_real': resultData.unit,
            'face_width_real': resultData.unit,
            'face_height_real': resultData.unit,
            'bbox_pixel_height': 'px',
            'bbox_pixel_width': 'px',
            'est_head_height_px': 'px',
            'image_width': 'px',
            'image_height': 'px',
            'relief_sharpness': 'unitless',
            'pixel_ratio': 'unitless',
            'relative_volume_index': 'unitless',
        };

        const items = Object.entries(resultData)
            .filter(([key]) => !['unit', 'age_estimate'].includes(key) && (typeof resultData[key] !== 'object' || resultData[key] === null))
            .map(([key, value]) => {
                if (typeof value === 'object' || value === null) return null;
                const label = key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
                const unit = metricsWithUnits[key] || '';
                let displayValue = value;
                if (typeof value === 'number' && value.toString().length > 10) {
                    displayValue = value.toFixed(2);
                }
                return (
                    <div key={key} style={{ display: 'flex', justifyContent: 'space-between', gap: '12px', padding: '6px 0', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                        <span style={{ color: '#94a3b8' }}>{label}:</span>
                        <span style={{ color: 'var(--accent-blue)', fontWeight: 'bold' }}>{displayValue} {unit !== 'unitless' && unit && key !== 'age_estimate' ? unit : ''}</span>
                    </div>
                );
            }).filter(Boolean);

        // Add Age Estimate as a special styled item
        if (resultData.age_estimate) {
            items.push(
                <div key="age_estimate" style={{ display: 'flex', justifyContent: 'space-between', gap: '12px', padding: '6px 0', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                    <span style={{ color: '#94a3b8' }}>Age Estimate:</span>
                    <span style={{ color: 'var(--accent-gold)', fontWeight: 'bold' }}>{resultData.age_estimate}</span>
                </div>
            );
        }
        return items;
    };

    return (
        <div className="workspace">
            {!originalImage ? (
                <div className="empty-state" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>
                    <div style={{ fontSize: '4rem', marginBottom: '20px' }}>🏺</div>
                    <h2>No Artifact Selected</h2>
                    <p>Upload a stone inscription, sculpture, coin <br />or manuscript to begin analysis.</p>
                </div>
            ) : (
                <div style={{
                    position: 'relative',
                    width: '90%',
                    height: '90%',
                    display: 'flex',
                    gap: '20px',
                    padding: '20px'
                }}>
                    {/* Original View */}
                    <div className="glass-panel" style={{ flex: 1, padding: '16px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                        <h4 style={{ margin: '0', fontSize: '1rem', fontWeight: '600', color: 'var(--text-secondary)' }}>Original Image</h4>
                        <div style={{ flex: 1, backgroundImage: `url(${originalImage})`, backgroundSize: 'contain', backgroundRepeat: 'no-repeat', backgroundPosition: 'center', borderRadius: '8px' }}></div>
                    </div>

                    {/* Result View */}
                    <div className="glass-panel" style={{ flex: 1, padding: '16px', display: 'flex', flexDirection: 'column', gap: '12px', minHeight: 0 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexShrink: 0 }}>
                            <h4 style={{ margin: '0', fontSize: '1rem', fontWeight: '600', color: 'var(--accent-gold)' }}>Analysis Result</h4>

                            {depthMap && (
                                <div style={{ display: 'flex', gap: '6px', background: 'rgba(51, 65, 85, 0.6)', padding: '4px', borderRadius: '6px', border: '1px solid var(--border-color)' }}>
                                    <button
                                        className="btn-toggle"
                                        onClick={() => setViewMode('processed')}
                                        style={{
                                            background: viewMode === 'processed' ? 'var(--accent-gold)' : 'transparent',
                                            color: viewMode === 'processed' ? 'black' : 'var(--text-secondary)',
                                            borderColor: viewMode === 'processed' ? 'var(--accent-gold)' : 'var(--border-color)'
                                        }}
                                    >
                                        Visual
                                    </button>
                                    <button
                                        className="btn-toggle"
                                        onClick={() => setViewMode('depth')}
                                        style={{
                                            background: viewMode === 'depth' ? 'var(--accent-gold)' : 'transparent',
                                            color: viewMode === 'depth' ? 'black' : 'var(--text-secondary)',
                                            borderColor: viewMode === 'depth' ? 'var(--accent-gold)' : 'var(--border-color)'
                                        }}
                                    >
                                        Depth Map
                                    </button>
                                </div>
                            )}
                        </div>

                        {(processedImage || depthMap) ? (
                            <>
                                {/* Output image: full area, no overlay — fully visible */}
                                <div style={{ flex: 1, minHeight: 200, overflow: 'hidden', borderRadius: '8px', background: 'rgba(15, 23, 42, 0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                    <img
                                        src={viewMode === 'processed' ? processedImage : (depthMap || processedImage)}
                                        style={{ maxWidth: '100%', maxHeight: '100%', objectFit: 'contain' }}
                                        alt="Result"
                                    />
                                </div>
                                {/* Metrics in a separate panel below the image so image stays fully visible */}
                                {resultData && (
                                    <div className="metrics-panel glass-panel" style={{
                                        flexShrink: 0,
                                        padding: '12px 16px',
                                        fontSize: '0.85rem',
                                        maxHeight: '180px',
                                        overflowY: 'auto'
                                    }}>
                                        <div style={{ fontWeight: '600', color: 'var(--text-secondary)', marginBottom: '8px', textTransform: 'uppercase', letterSpacing: '0.5px', fontSize: '0.75rem' }}>Metrics</div>
                                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))', gap: '8px 16px' }}>
                                            {renderMetrics()}
                                        </div>
                                    </div>
                                )}
                            </>
                        ) : (
                            <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#475569', flexDirection: 'column', gap: '8px' }}>
                                <div style={{ fontSize: '2.5rem' }}>⏳</div>
                                <span>Waiting for analysis...</span>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
