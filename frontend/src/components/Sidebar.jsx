import React from 'react';

export default function Sidebar({ mode, setMode, onProcess, processing, refWidth, setRefWidth, unit, setUnit }) {
    const tools = [
        { id: 'inscriptions', label: 'Stone Inscriptions', icon: '📝' },
        { id: 'sculptures', label: 'Sculptures', icon: '🗿' },
        { id: 'coins', label: 'Old Coins', icon: '🪙' },
        { id: 'manuscripts', label: 'Manuscripts', icon: '📜' },
    ];

    return (
        <div className="sidebar">
            <div className="brand">
                <h2>ArcheoVis</h2>
                <p>Digital Heritage<br />Documentation</p>
            </div>

            <div style={{ borderTop: '1px solid var(--border-color)', borderBottom: '1px solid var(--border-color)', paddingTop: '12px', paddingBottom: '12px' }}>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: '600', marginBottom: '12px', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                    Analysis Mode
                </p>
                <div className="tools-list" style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    {tools.map(tool => (
                        <button
                            key={tool.id}
                            className={`btn-secondary ${mode === tool.id ? 'active' : ''}`}
                            onClick={() => setMode(tool.id)}
                            style={{
                                display: 'flex',
                                alignItems: 'center',
                                gap: '10px',
                                fontSize: '0.95rem'
                            }}
                        >
                            <span style={{ fontSize: '1.1rem' }}>{tool.icon}</span>
                            {tool.label}
                        </button>
                    ))}
                </div>
            </div>

            <div className="action-panel glass-panel">
                <div style={{ marginBottom: '16px' }}>
                    <label style={{ display: 'block', fontSize: '0.85rem', marginBottom: '8px', color: 'var(--text-secondary)', fontWeight: '600', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                        Reference Width (cm)
                    </label>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <input
                            type="number"
                            value={refWidth}
                            onChange={(e) => setRefWidth(e.target.value)}
                            style={{
                                flex: 1,
                                padding: '10px 12px',
                                background: 'rgba(51, 65, 85, 0.5)',
                                border: '1px solid var(--border-color)',
                                borderRadius: '8px',
                                color: 'var(--text-primary)',
                                fontSize: '0.9rem',
                                fontWeight: '500'
                            }}
                        />
                    </div>
                    <small style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '6px', display: 'block' }}>
                        Specify the reference width in centimeters for accurate calibration
                    </small>
                </div>

                <button
                    className="btn-primary"
                    style={{ width: '100%' }}
                    onClick={onProcess}
                    disabled={processing}
                >
                    {processing ? '⏳ Analyzing...' : '▶ Run Analysis'}
                </button>
            </div>
        </div>
    );
}
