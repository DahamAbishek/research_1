import React, { useState, useEffect } from 'react';
import { userAPI, dataAPI } from '../services/api';
import './SettingsPage.css';

function SettingsPage({ user, setUser }) {
    const [difficulties, setDifficulties] = useState([]);
    const [topics, setTopics] = useState([]);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);

    // UI States
    const [isEditing, setIsEditing] = useState(false);
    const [toastMessage, setToastMessage] = useState('');

    // Form state
    const [selectedDifficulty, setSelectedDifficulty] = useState(null);
    const [selectedTopics, setSelectedTopics] = useState([]);
    const [profileData, setProfileData] = useState({
        first_name: '',
        last_name: '',
        email: '',
    });

    // Password state
    const [passwordData, setPasswordData] = useState({
        current_password: '',
        new_password: '',
        confirm_password: '',
    });
    const [showPasswords, setShowPasswords] = useState({
        current: false,
        new: false,
        confirm: false,
    });

    // Backup state for cancelling
    const [originalData, setOriginalData] = useState(null);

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
            const fetchedProfile = {
                first_name: profile.first_name || '',
                last_name: profile.last_name || '',
                email: user?.email || profile.email || '',
            };

            setProfileData(fetchedProfile);
            setSelectedDifficulty(profile.current_difficulty);

            const progressRes = await userAPI.getProgress();
            const userTopicIds = progressRes.data.progress?.map(p => p.topic) || [];
            setSelectedTopics(userTopicIds);

            // Save original state for cancel button
            setOriginalData({
                profile: fetchedProfile,
                difficulty: profile.current_difficulty,
                topics: userTopicIds
            });

        } catch (err) {
            console.error('Error fetching data:', err);
            showToast('Failed to load settings');
        } finally {
            setLoading(false);
        }
    };

    const handleEditClick = () => {
        setIsEditing(true);
    };

    const handleCancel = () => {
        // Revert to original data
        if (originalData) {
            setProfileData(originalData.profile);
            setSelectedDifficulty(originalData.difficulty);
            setSelectedTopics(originalData.topics);
        }
        // Clear password fields
        setPasswordData({
            current_password: '',
            new_password: '',
            confirm_password: '',
        });
        setIsEditing(false);
    };

    const handleProfileChange = (e) => {
        setProfileData({
            ...profileData,
            [e.target.name]: e.target.value,
        });
    };

    const handlePasswordChange = (e) => {
        setPasswordData({
            ...passwordData,
            [e.target.name]: e.target.value,
        });
    };

    const togglePasswordVisibility = (field) => {
        setShowPasswords({
            ...showPasswords,
            [field]: !showPasswords[field],
        });
    };

    const handleDifficultyClick = (diffId) => {
        if (!isEditing) return;
        setSelectedDifficulty(diffId);
    };

    const handleTopicToggle = (topicId) => {
        if (!isEditing) return;
        setSelectedTopics(prev => {
            if (prev.includes(topicId)) return prev.filter(id => id !== topicId);
            return [...prev, topicId];
        });
    };

    const showToast = (message, isError = false) => {
        setToastMessage({ text: message, isError });
        setTimeout(() => setToastMessage(''), 3000);
    };

    const validatePassword = () => {
        // Only validate if user is trying to change password
        if (!passwordData.new_password && !passwordData.current_password) {
            return true; // No password change requested
        }

        if (!passwordData.current_password) {
            showToast('Please enter your current password', true);
            return false;
        }

        if (!passwordData.new_password) {
            showToast('Please enter a new password', true);
            return false;
        }

        if (passwordData.new_password.length < 6) {
            showToast('New password must be at least 6 characters', true);
            return false;
        }

        if (passwordData.new_password !== passwordData.confirm_password) {
            showToast('New passwords do not match', true);
            return false;
        }

        return true;
    };

    const handleSave = async () => {
        if (selectedTopics.length === 0) {
            showToast('Please select at least one topic', true);
            return;
        }

        if (!validatePassword()) {
            return;
        }

        setSaving(true);
        try {
            // Update profile
            const profileResponse = await userAPI.updateProfile(profileData);

            // Update password if provided
            if (passwordData.new_password && passwordData.current_password) {
                try {
                    await userAPI.changePassword({
                        current_password: passwordData.current_password,
                        new_password: passwordData.new_password,
                    });
                    showToast('Password updated successfully!');
                } catch (passwordErr) {
                    console.error('Password change error:', passwordErr);
                    const errorMsg = passwordErr.response?.data?.error || 'Failed to change password';
                    showToast(errorMsg, true);
                    setSaving(false);
                    return;
                }
            }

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

            // Update backup data
            setOriginalData({
                profile: profileData,
                difficulty: selectedDifficulty,
                topics: selectedTopics
            });

            // Clear password fields
            setPasswordData({
                current_password: '',
                new_password: '',
                confirm_password: '',
            });

            setIsEditing(false);
            showToast('Settings saved successfully!');
        } catch (err) {
            console.error('Save error:', err);
            showToast('Failed to save settings', true);
        } finally {
            setSaving(false);
        }
    };

    // Date formatter for header
    const currentDate = new Date().toLocaleDateString('en-GB', {
        weekday: 'short', day: '2-digit', month: 'long', year: 'numeric'
    });

    if (loading) return <div className="settings-page"><div className="spinner"></div></div>;

    return (
        <div className="settings-page">

            {/* Toast Notification */}
            {toastMessage && (
                <div className={`toast-notification ${toastMessage.isError ? 'toast-error' : 'toast-success'}`}>
                    {toastMessage.text || toastMessage}
                </div>
            )}

            <div className="settings-header">
                <h1>Welcome, {user?.first_name || 'User'}</h1>
                <p>{currentDate}</p>
            </div>

            {/* The Edit Mode Class triggers the blue border */}
            <div className={`settings-card ${isEditing ? 'edit-mode' : ''}`}>
                <div className="card-banner"></div>

                <div className="card-content">
                    {/* Profile Header Block */}
                    <div className="profile-header-block">
                        <div className="profile-info-left">
                            <div className="avatar-circle">
                                {profileData.first_name.charAt(0) || 'U'}
                            </div>
                            <div className="profile-names">
                                <h2>{profileData.first_name} {profileData.last_name}</h2>
                                <p>{profileData.email}</p>
                            </div>
                        </div>
                        {!isEditing && (
                            <button className="btn-edit" onClick={handleEditClick}>
                                Edit
                            </button>
                        )}
                    </div>

                    {/* Profile Inputs Grid */}
                    <div className="form-grid">
                        <div className="form-group">
                            <label>First Name</label>
                            <input
                                type="text"
                                name="first_name"
                                value={profileData.first_name}
                                onChange={handleProfileChange}
                                disabled={!isEditing}
                                placeholder="Your First Name"
                            />
                        </div>
                        <div className="form-group">
                            <label>Last Name</label>
                            <input
                                type="text"
                                name="last_name"
                                value={profileData.last_name}
                                onChange={handleProfileChange}
                                disabled={!isEditing}
                                placeholder="Your Last Name"
                            />
                        </div>
                        <div className="form-group">
                            <label>Email</label>
                            <input
                                type="email"
                                name="email"
                                value={profileData.email}
                                disabled={true}
                                placeholder="Your Email"
                            />
                        </div>
                    </div>

                    {/* Password Section - Only show when editing */}
                    {isEditing && (
                        <div className="password-section">
                            <h4 className="section-title">Change Password</h4>
                            <p className="section-subtitle">Leave blank if you don't want to change your password</p>

                            <div className="form-grid">
                                <div className="form-group">
                                    <label>Current Password</label>
                                    <div className="password-input-wrapper">
                                        <input
                                            type={showPasswords.current ? 'text' : 'password'}
                                            name="current_password"
                                            value={passwordData.current_password}
                                            onChange={handlePasswordChange}
                                            placeholder="Enter current password"
                                        />
                                        <button
                                            type="button"
                                            className="toggle-password"
                                            onClick={() => togglePasswordVisibility('current')}
                                        >
                                            {showPasswords.current ? '👁️' : '👁️‍🗨️'}
                                        </button>
                                    </div>
                                </div>
                                <div className="form-group">
                                    <label>New Password</label>
                                    <div className="password-input-wrapper">
                                        <input
                                            type={showPasswords.new ? 'text' : 'password'}
                                            name="new_password"
                                            value={passwordData.new_password}
                                            onChange={handlePasswordChange}
                                            placeholder="Enter new password"
                                        />
                                        <button
                                            type="button"
                                            className="toggle-password"
                                            onClick={() => togglePasswordVisibility('new')}
                                        >
                                            {showPasswords.new ? '👁️' : '👁️‍🗨️'}
                                        </button>
                                    </div>
                                </div>
                                <div className="form-group">
                                    <label>Confirm New Password</label>
                                    <div className="password-input-wrapper">
                                        <input
                                            type={showPasswords.confirm ? 'text' : 'password'}
                                            name="confirm_password"
                                            value={passwordData.confirm_password}
                                            onChange={handlePasswordChange}
                                            placeholder="Confirm new password"
                                        />
                                        <button
                                            type="button"
                                            className="toggle-password"
                                            onClick={() => togglePasswordVisibility('confirm')}
                                        >
                                            {showPasswords.confirm ? '👁️' : '👁️‍🗨️'}
                                        </button>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Tags Section */}
                    <div className="tags-section">
                        <h4 className="tags-title">Change Difficulty Level</h4>
                        <div className="tags-row">
                            {difficulties.map(diff => {
                                const isSelected = selectedDifficulty === diff.id;
                                return (
                                    <button
                                        key={diff.id}
                                        className={`tag-btn diff-${diff.name.toLowerCase()} ${!isEditing ? 'disabled-tag' : ''} ${isSelected ? 'selected' : ''}`}
                                        onClick={() => handleDifficultyClick(diff.id)}
                                        disabled={!isEditing}
                                    >
                                        {diff.name}
                                    </button>
                                );
                            })}
                        </div>
                    </div>

                    <div className="tags-section">
                        <h4 className="tags-title">Change Interested Topics</h4>
                        <div className="tags-row">
                            {topics.map(topic => {
                                const isSelected = selectedTopics.includes(topic.id);
                                return (
                                    <button
                                        key={topic.id}
                                        className={`tag-btn topic-tag ${!isEditing ? 'disabled-tag' : ''} ${isSelected ? 'selected' : ''}`}
                                        onClick={() => handleTopicToggle(topic.id)}
                                        disabled={!isEditing}
                                    >
                                        {topic.name}
                                    </button>
                                );
                            })}
                        </div>
                    </div>

                    {/* Save / Cancel Buttons */}
                    {isEditing && (
                        <div className="action-buttons">
                            <button className="btn-cancel" onClick={handleCancel} disabled={saving}>
                                Cancel
                            </button>
                            <button className="btn-save" onClick={handleSave} disabled={saving}>
                                {saving ? 'SAVING...' : 'SAVE'}
                            </button>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

export default SettingsPage;