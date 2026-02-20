import React, { useState, useEffect } from 'react';
import { userAPI, dataAPI } from '../services/api';
import './SettingsPage.css';

function SettingsPage({ user, setUser }) {
    const [difficulties, setDifficulties] = useState([]);
    const [topics, setTopics] = useState([]);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState({ type: '', text: '' });

    // Form state
    const [selectedDifficulty, setSelectedDifficulty] = useState(null);
    const [selectedTopics, setSelectedTopics] = useState([]);
    const [profileData, setProfileData] = useState({
        first_name: '',
        last_name: '',
        age_group: '',
    });

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        try {
            const [difficultiesRes, topicsRes, profileRes] = await Promise.all([
                dataAPI.getDifficulties(),
                dataAPI.getTopics(),
                userAPI.getProfile(),
            ]);

            setDifficulties(difficultiesRes.data);
            setTopics(topicsRes.data);

            const profile = profileRes.data;
            setProfileData({
                first_name: profile.first_name || '',
                last_name: profile.last_name || '',
                age_group: profile.age_group || '',
            });
            setSelectedDifficulty(profile.current_difficulty);

            // Get user's selected topics
            const progressRes = await userAPI.getProgress();
            const userTopicIds = progressRes.data.progress?.map(p => p.topic) || [];
            setSelectedTopics(userTopicIds);
        } catch (err) {
            console.error('Error fetching data:', err);
            setMessage({ type: 'error', text: 'Failed to load settings' });
        } finally {
            setLoading(false);
        }
    };

    const handleProfileChange = (e) => {
        setProfileData({
            ...profileData,
            [e.target.name]: e.target.value,
        });
    };

    const handleTopicToggle = (topicId) => {
        setSelectedTopics(prev => {
            if (prev.includes(topicId)) {
                return prev.filter(id => id !== topicId);
            } else {
                return [...prev, topicId];
            }
        });
    };

    const handleSave = async () => {
        if (selectedTopics.length === 0) {
            setMessage({ type: 'error', text: 'Please select at least one topic' });
            return;
        }

        setSaving(true);
        setMessage({ type: '', text: '' });

        try {
            // Update profile
            const profileResponse = await userAPI.updateProfile(profileData);

            // Update difficulty
            if (selectedDifficulty) {
                await userAPI.changeDifficulty(selectedDifficulty);
            }

            // Update topics
            await userAPI.changeTopics(selectedTopics);

            setUser(prev => ({
                ...prev,
                ...profileResponse.data,
                current_difficulty: selectedDifficulty,
            }));

            setMessage({ type: 'success', text: 'Settings saved successfully!' });
        } catch (err) {
            setMessage({ type: 'error', text: 'Failed to save settings' });
        } finally {
            setSaving(false);
        }
    };

    const getDifficultyColor = (name) => {
        if (name === 'Easy') return '#4CAF50';
        if (name === 'Medium') return '#2196F3';
        if (name === 'Hard') return '#FF5722';
        return '#9C27B0';
    };

    const getTopicColor = (name) => {
        const colors = {
            'Science': '#4CAF50',
            'Technology': '#607D8B',
            'Engineering': '#FF9800',
            'Mathematics': '#455A64',
        };
        return colors[name] || '#9C27B0';
    };

    if (loading) {
        return (
            <div className="settings-page">
                <div className="loading-container">
                    <div className="spinner"></div>
                    <p>Loading settings...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="settings-page">
            <div className="settings-container">
                {/* Header */}
                <div className="settings-header">
                    <div className="header-left">
                        <div className="logo-small">
                            <img src="/mets-logo.png" alt="METS" onError={(e) => {
                                e.target.style.display = 'none';
                            }} />
                        </div>
                        <div className="header-text">
                            <h1>Welcome, {user?.first_name || 'User'}</h1>
                            <p>{new Date().toLocaleDateString('en-US', { weekday: 'short', day: '2-digit', month: 'long', year: 'numeric' })}</p>
                        </div>
                    </div>
                    <div className="header-avatar">
                        {user?.first_name?.charAt(0) || 'U'}
                    </div>
                </div>

                {/* Banner */}
                <div className="settings-banner"></div>

                {/* Profile Section */}
                <div className="profile-section">
                    <div className="profile-avatar-large">
                        {user?.first_name?.charAt(0) || 'U'}
                    </div>
                    <div className="profile-info">
                        <h2>{user?.first_name} {user?.last_name}</h2>
                        <p>{user?.email}</p>
                    </div>
                    <button className="btn btn-purple">Edit</button>
                </div>

                {message.text && (
                    <div className={`alert alert-${message.type}`}>
                        {message.type === 'success' ? '✓' : '⚠'} {message.text}
                    </div>
                )}

                {/* Form Fields */}
                <div className="settings-form">
                    <div className="form-row">
                        <div className="form-group">
                            <label>First Name</label>
                            <input
                                type="text"
                                name="first_name"
                                className="form-control"
                                placeholder="Your First Name"
                                value={profileData.first_name}
                                onChange={handleProfileChange}
                            />
                        </div>
                        <div className="form-group">
                            <label>Last Name</label>
                            <input
                                type="text"
                                name="last_name"
                                className="form-control"
                                placeholder="Your Last Name"
                                value={profileData.last_name}
                                onChange={handleProfileChange}
                            />
                        </div>
                    </div>

                    <div className="form-row">
                        <div className="form-group">
                            <label>Password</label>
                            <input
                                type="password"
                                className="form-control"
                                placeholder="Current Password"
                                disabled
                            />
                        </div>
                        <div className="form-group">
                            <label>Email</label>
                            <input
                                type="email"
                                className="form-control"
                                placeholder="Your Email"
                                value={user?.email || ''}
                                disabled
                            />
                        </div>
                    </div>

                    {/* Difficulty Level */}
                    <div className="settings-section">
                        <h3 className="section-title">Change Difficulty Level</h3>
                        <div className="difficulty-buttons">
                            {difficulties.map(diff => (
                                <button
                                    key={diff.id}
                                    className={`difficulty-btn ${selectedDifficulty === diff.id ? 'selected' : ''}`}
                                    style={{
                                        background: selectedDifficulty === diff.id ? getDifficultyColor(diff.name) : 'transparent',
                                        borderColor: getDifficultyColor(diff.name),
                                        color: selectedDifficulty === diff.id ? 'white' : getDifficultyColor(diff.name),
                                    }}
                                    onClick={() => setSelectedDifficulty(diff.id)}
                                >
                                    {diff.name}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Topics */}
                    <div className="settings-section">
                        <h3 className="section-title">Change Interested Topics</h3>
                        <div className="topic-buttons">
                            {topics.map(topic => (
                                <button
                                    key={topic.id}
                                    className={`topic-btn ${selectedTopics.includes(topic.id) ? 'selected' : ''}`}
                                    style={{
                                        background: selectedTopics.includes(topic.id) ? getTopicColor(topic.name) : 'transparent',
                                        borderColor: getTopicColor(topic.name),
                                        color: selectedTopics.includes(topic.id) ? 'white' : getTopicColor(topic.name),
                                    }}
                                    onClick={() => handleTopicToggle(topic.id)}
                                >
                                    {topic.name}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Action Buttons */}
                    <div className="settings-actions">
                        <button className="btn btn-gray">Cancel</button>
                        <button
                            className="btn btn-yellow"
                            onClick={handleSave}
                            disabled={saving}
                        >
                            {saving ? 'Saving...' : 'SAVE'}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default SettingsPage;