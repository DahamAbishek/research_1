import React, { useState, useEffect } from 'react';
import { adminAPI } from '../services/api';
import './SettingsPage.css';

function SettingsPage() {
    const [settings, setSettings] = useState({
        milestone_size: 10,
        upgrade_threshold: 80,
        downgrade_threshold: 50,
    });
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState({ type: '', text: '' });

    useEffect(() => {
        fetchSettings();
    }, []);

    const fetchSettings = async () => {
        try {
            const response = await adminAPI.getSettings();
            const settingsData = {};
            response.data.forEach(setting => {
                settingsData[setting.setting_key] = parseInt(setting.setting_value) || setting.setting_value;
            });
            setSettings(prev => ({ ...prev, ...settingsData }));
        } catch (err) {
            console.error('Failed to load settings:', err);
            setMessage({ type: 'error', text: 'Failed to load settings' });
        } finally {
            setLoading(false);
        }
    };

    const handleChange = (e) => {
        const { name, value } = e.target;
        setSettings(prev => ({
            ...prev,
            [name]: parseInt(value) || value,
        }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSaving(true);
        setMessage({ type: '', text: '' });

        try {
            await adminAPI.updateSettings(settings);
            setMessage({ type: 'success', text: 'Settings saved successfully!' });
        } catch (err) {
            setMessage({ type: 'error', text: 'Failed to save settings' });
            console.error(err);
        } finally {
            setSaving(false);
        }
    };

    if (loading) {
        return (
            <div className="loading-container">
                <div className="spinner"></div>
                <p>Loading settings...</p>
            </div>
        );
    }

    return (
        <div className="settings-page">
            <div className="page-header">
                <h1>⚙️ Settings</h1>
                <p>Configure platform settings</p>
            </div>

            {message.text && (
                <div className={`alert alert-${message.type}`}>
                    {message.type === 'success' ? '✓' : '⚠'} {message.text}
                </div>
            )}

            <form onSubmit={handleSubmit}>
                {/* Adaptive Algorithm Settings */}
                <div className="card settings-card">
                    <div className="card-header">
                        <h3 className="card-title">🎯 Adaptive Algorithm Settings</h3>
                    </div>
                    <div className="settings-content">
                        <p className="settings-description">
                            Configure how the adaptive learning algorithm adjusts difficulty based on student performance.
                        </p>

                        <div className="setting-item">
                            <div className="setting-info">
                                <label>Milestone Size</label>
                                <p className="setting-help">
                                    Number of questions in each milestone before evaluating performance.
                                </p>
                            </div>
                            <div className="setting-control">
                                <input
                                    type="number"
                                    name="milestone_size"
                                    className="form-control"
                                    value={settings.milestone_size}
                                    onChange={handleChange}
                                    min="5"
                                    max="50"
                                />
                                <span className="setting-unit">questions</span>
                            </div>
                        </div>

                        <div className="setting-item">
                            <div className="setting-info">
                                <label>Upgrade Threshold</label>
                                <p className="setting-help">
                                    Minimum score percentage required to recommend moving to a harder difficulty.
                                </p>
                            </div>
                            <div className="setting-control">
                                <input
                                    type="number"
                                    name="upgrade_threshold"
                                    className="form-control"
                                    value={settings.upgrade_threshold}
                                    onChange={handleChange}
                                    min="50"
                                    max="100"
                                />
                                <span className="setting-unit">%</span>
                            </div>
                        </div>

                        <div className="setting-item">
                            <div className="setting-info">
                                <label>Downgrade Threshold</label>
                                <p className="setting-help">
                                    Score percentage below which students are recommended to move to an easier difficulty.
                                </p>
                            </div>
                            <div className="setting-control">
                                <input
                                    type="number"
                                    name="downgrade_threshold"
                                    className="form-control"
                                    value={settings.downgrade_threshold}
                                    onChange={handleChange}
                                    min="0"
                                    max="70"
                                />
                                <span className="setting-unit">%</span>
                            </div>
                        </div>

                        {/* Visual Explanation */}
                        <div className="threshold-visual">
                            <h4>How it works:</h4>
                            <div className="threshold-bar">
                                <div
                                    className="threshold-section downgrade"
                                    style={{ width: `${settings.downgrade_threshold}%` }}
                                >
                                    <span>⬇️ Suggest Easier</span>
                                    <span>0-{settings.downgrade_threshold}%</span>
                                </div>
                                <div
                                    className="threshold-section stay"
                                    style={{ width: `${settings.upgrade_threshold - settings.downgrade_threshold}%` }}
                                >
                                    <span>➡️ Stay Same</span>
                                    <span>{settings.downgrade_threshold}-{settings.upgrade_threshold}%</span>
                                </div>
                                <div
                                    className="threshold-section upgrade"
                                    style={{ width: `${100 - settings.upgrade_threshold}%` }}
                                >
                                    <span>⬆️ Suggest Harder</span>
                                    <span>{settings.upgrade_threshold}-100%</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Points Settings */}
                <div className="card settings-card">
                    <div className="card-header">
                        <h3 className="card-title">🏆 Points & Rewards</h3>
                    </div>
                    <div className="settings-content">
                        <div className="info-box">
                            <h4>Current Point Multipliers:</h4>
                            <ul>
                                <li><span className="badge badge-success">Easy</span> 1.0x base points</li>
                                <li><span className="badge badge-warning">Medium</span> 1.5x base points</li>
                                <li><span className="badge badge-danger">Hard</span> 2.0x base points</li>
                            </ul>
                            <p className="info-note">
                                Base points per question: <strong>4 points</strong>
                            </p>
                        </div>

                        <div className="info-box">
                            <h4>Badge Thresholds:</h4>
                            <ul>
                                <li>🌱 <strong>Beginner:</strong> 0 - 99 points</li>
                                <li>📚 <strong>Learner:</strong> 100 - 499 points</li>
                                <li>⭐ <strong>Achiever:</strong> 500 - 999 points</li>
                                <li>🎓 <strong>Scholar:</strong> 1,000 - 2,499 points</li>
                                <li>🏆 <strong>Expert:</strong> 2,500 - 4,999 points</li>
                                <li>👑 <strong>Master:</strong> 5,000+ points</li>
                            </ul>
                        </div>
                    </div>
                </div>

                <div className="form-actions">
                    <button type="submit" className="btn btn-primary btn-lg" disabled={saving}>
                        {saving ? 'Saving...' : '💾 Save Settings'}
                    </button>
                </div>
            </form>
        </div>
    );
}

export default SettingsPage;