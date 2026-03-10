import React, { useState, useEffect } from 'react';
import { userAPI } from '../services/api';
import './StudyGoals.css';

function StudyGoals() {
    const [goals, setGoals] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showForm, setShowForm] = useState(false);
    const [formData, setFormData] = useState({
        goal_type: 'daily',
        target_questions: 10,
        target_minutes: 30,
        target_accuracy: 70
    });

    useEffect(() => {
        fetchGoals();
    }, []);

    const fetchGoals = async () => {
        try {
            const response = await userAPI.getGoals();
            setGoals(response.data.goals || []);
        } catch (err) {
            console.error('Error fetching goals:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleCreateGoal = async () => {
        try {
            await userAPI.createGoal(formData);
            setShowForm(false);
            fetchGoals();
        } catch (err) {
            console.error('Error creating goal:', err);
        }
    };

    const handleDeleteGoal = async (goalId) => {
        if (window.confirm('Are you sure you want to delete this goal?')) {
            try {
                await userAPI.deleteGoal(goalId);
                fetchGoals();
            } catch (err) {
                console.error('Error deleting goal:', err);
            }
        }
    };

    const getProgressColor = (progress) => {
        if (progress >= 100) return '#4CAF50';
        if (progress >= 50) return '#FF9800';
        return '#F44336';
    };

    if (loading) return <div className="study-goals loading">Loading goals...</div>;

    return (
        <div className="study-goals">
            <div className="goals-header">
                <h3>📎 Study Goals</h3>
                <button className="btn-add-goal" onClick={() => setShowForm(!showForm)}>
                    {showForm ? 'Cancel' : '+ Add Goal'}
                </button>
            </div>

            {showForm && (
                <div className="goal-form">
                    <div className="form-row">
                        <label>Goal Type</label>
                        <select
                            value={formData.goal_type}
                            onChange={(e) => setFormData({...formData, goal_type: e.target.value})}
                        >
                            <option value="daily">Daily</option>
                            <option value="weekly">Weekly</option>
                        </select>
                    </div>
                    <div className="form-row">
                        <label>Target Questions</label>
                        <input
                            type="number"
                            value={formData.target_questions}
                            onChange={(e) => setFormData({...formData, target_questions: parseInt(e.target.value)})}
                            min="1"
                        />
                    </div>
                    <div className="form-row">
                        <label>Target Minutes</label>
                        <input
                            type="number"
                            value={formData.target_minutes}
                            onChange={(e) => setFormData({...formData, target_minutes: parseInt(e.target.value)})}
                            min="1"
                        />
                    </div>
                    <div className="form-row">
                        <label>Target Accuracy (%)</label>
                        <input
                            type="number"
                            value={formData.target_accuracy}
                            onChange={(e) => setFormData({...formData, target_accuracy: parseInt(e.target.value)})}
                            min="1"
                            max="100"
                        />
                    </div>
                    <button className="btn-save-goal" onClick={handleCreateGoal}>
                        Create Goal
                    </button>
                </div>
            )}

            {goals.length === 0 && !showForm && (
                <div className="no-goals">
                    <p>No goals set yet. Create one to track your progress!</p>
                </div>
            )}

            <div className="goals-list">
                {goals.map(goal => (
                    <div key={goal.id} className={`goal-card ${goal.progress.all_goals_met ? 'completed' : ''}`}>
                        <div className="goal-header">
                            <span className="goal-type">{goal.goal_type === 'daily' ? '📅 Daily' : '📆 Weekly'} Goal</span>
                            <button className="btn-delete-goal" onClick={() => handleDeleteGoal(goal.id)}>×</button>
                        </div>

                        {/* Questions Progress */}
                        <div className="progress-item">
                            <div className="progress-label">
                                <span>📝 Questions</span>
                                <span>{goal.progress.questions_completed} / {goal.target_questions}</span>
                            </div>
                            <div className="progress-bar">
                                <div
                                    className="progress-fill"
                                    style={{
                                        width: `${goal.progress.questions_progress}%`,
                                        backgroundColor: getProgressColor(goal.progress.questions_progress)
                                    }}
                                ></div>
                            </div>
                        </div>

                        {/* Time Progress */}
                        <div className="progress-item">
                            <div className="progress-label">
                                <span>⏱️ Time</span>
                                <span>{goal.progress.minutes_completed} / {goal.target_minutes} min</span>
                            </div>
                            <div className="progress-bar">
                                <div
                                    className="progress-fill"
                                    style={{
                                        width: `${goal.progress.minutes_progress}%`,
                                        backgroundColor: getProgressColor(goal.progress.minutes_progress)
                                    }}
                                ></div>
                            </div>
                        </div>

                        {/* Accuracy Progress */}
                        <div className="progress-item">
                            <div className="progress-label">
                                <span>🎯 Accuracy</span>
                                <span>{goal.progress.current_accuracy}% / {goal.target_accuracy}%</span>
                            </div>
                            <div className="accuracy-status">
                                {goal.progress.accuracy_met ? (
                                    <span className="met">✅ Target met!</span>
                                ) : (
                                    <span className="not-met">❌ Below target</span>
                                )}
                            </div>
                        </div>

                        {goal.progress.all_goals_met && (
                            <div className="goal-complete-badge">🎉 All Goals Met!</div>
                        )}
                    </div>
                ))}
            </div>
        </div>
    );
}

export default StudyGoals;
