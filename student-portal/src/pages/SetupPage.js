import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { userAPI, dataAPI } from '../services/api';
import './SetupPage.css';

function SetupPage({ user, onSetupComplete }) {
    const navigate = useNavigate();
    const [step, setStep] = useState(1);
    const [difficulties, setDifficulties] = useState([]);
    const [topics, setTopics] = useState([]);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState('');

    const [selectedDifficulty, setSelectedDifficulty] = useState(null);
    const [selectedAge, setSelectedAge] = useState('');
    const [selectedTopics, setSelectedTopics] = useState([]);

    const ageGroups = [
        { value: '7-9', label: '7-9', color: '#FCD365' },
        { value: '10-12', label: '10-12', color: '#6AA8DF' },
        { value: '13-15', label: '13-15', color: '#95D075' },
        { value: '16-18', label: '16-18', color: '#FF8C61' },
        { value: '19+', label: '19+', color: '#FFC1D2' },
    ];

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        try {
            const [difficultiesRes, topicsRes] = await Promise.all([
                dataAPI.getDifficulties(),
                dataAPI.getTopics(),
            ]);
            setDifficulties(difficultiesRes.data);
            setTopics(topicsRes.data);
        } catch (err) {
            setError('Failed to load data');
        } finally {
            setLoading(false);
        }
    };

    const handleBack = () => { if (step > 1) setStep(step - 1); };

    const handleDifficultySelect = (diffId) => {
        setSelectedDifficulty(diffId);
        setTimeout(() => setStep(2), 300);
    };

    const handleAgeSelect = (age) => {
        setSelectedAge(age);
        setTimeout(() => setStep(3), 300);
    };

    const handleTopicToggle = (topicId) => {
        setSelectedTopics(prev =>
            prev.includes(topicId) ? prev.filter(id => id !== topicId) : [...prev, topicId]
        );
    };

    const handleStartQuiz = async () => {
        if (selectedTopics.length === 0) return setError('Please select at least one topic');
        setSaving(true);
        setError('');
        try {
            const response = await userAPI.setup({
                difficulty_id: selectedDifficulty,
                age_group: selectedAge,
                topic_ids: selectedTopics,
            });
            onSetupComplete(response.data.user);
            navigate('/dashboard');
        } catch (err) {
            setError('Failed to save settings. Please try again.');
        } finally {
            setSaving(false);
        }
    };

    const getDifficultyColor = (name) => {
        if (name.toLowerCase() === 'easy') return '#95D075';
        if (name.toLowerCase() === 'medium') return '#6AA8DF';
        if (name.toLowerCase() === 'hard') return '#FF8C61';
        return '#ccc';
    };

    // Added specific tints for your topic cards based on your mockup
    const getTopicTint = (name) => {
        if (name.toLowerCase().includes('science')) return { bg: 'rgba(150, 150, 255, 0.3)', text: '#6A0DAD' };
        if (name.toLowerCase().includes('math')) return { bg: 'rgba(255, 230, 150, 0.3)', text: '#8B008B' };
        if (name.toLowerCase().includes('engineering')) return { bg: 'rgba(150, 255, 150, 0.3)', text: '#8B008B' };
        if (name.toLowerCase().includes('tech')) return { bg: 'rgba(255, 150, 150, 0.3)', text: '#8B008B' };
        return { bg: 'rgba(255, 255, 255, 0.25)', text: '#333' };
    };

    if (loading) return <div className="setup-page"><div className="spinner"></div></div>;

    return (
        <div className="setup-page">
            <div className="setup-container">
                {step > 1 && (
                    <button className="back-button" onClick={handleBack}>
                        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
                    </button>
                )}

                {error && <div className="setup-error">{error}</div>}

                {/* Step 1: Difficulty */}
                {step === 1 && (
                    <div className="setup-content">
                        <h1 className="setup-title text-black">Select Your Difficulty level</h1>
                        <div className="cards-row difficulty-row">
                            {difficulties.map(diff => (
                                <div
                                    key={diff.id}
                                    className={`glass-card difficulty-card ${selectedDifficulty === diff.id ? 'selected' : ''}`}
                                    onClick={() => handleDifficultySelect(diff.id)}
                                >
                                    <button
                                        className="level-btn"
                                        style={{ backgroundColor: getDifficultyColor(diff.name) }}
                                    >
                                        {diff.name.toUpperCase()}
                                    </button>
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {/* Step 2: Age */}
                {step === 2 && (
                    <div className="setup-content">
                        <h1 className="setup-title text-orange">Select Your Age</h1>
                        <div className="age-row">
                            {ageGroups.map(age => (
                                <button
                                    key={age.value}
                                    className={`age-pill ${selectedAge === age.value ? 'selected' : ''}`}
                                    style={{ backgroundColor: age.color }}
                                    onClick={() => handleAgeSelect(age.value)}
                                >
                                    {age.label}
                                </button>
                            ))}
                        </div>
                    </div>
                )}

                {/* Step 3: Topics */}
                {step === 3 && (
                    <div className="setup-content">
                        <h1 className="setup-title text-orange">Pick Your Topics</h1>
                        <div className="cards-row topics-row">
                            {topics.map(topic => {
                                const isSelected = selectedTopics.includes(topic.id);
                                const tint = getTopicTint(topic.name);
                                return (
                                    <div
                                        key={topic.id}
                                        className={`glass-card topic-card ${isSelected ? 'selected' : ''}`}
                                        style={{ backgroundColor: tint.bg }}
                                        onClick={() => handleTopicToggle(topic.id)}
                                    >
                                        <span className="topic-text" style={{ color: tint.text }}>{topic.name}</span>
                                    </div>
                                );
                            })}
                        </div>
                        <button
                            className="start-quiz-btn"
                            onClick={handleStartQuiz}
                            disabled={saving || selectedTopics.length === 0}
                        >
                            {saving ? 'Saving...' : 'Start QUIZ'}
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
}

export default SetupPage;