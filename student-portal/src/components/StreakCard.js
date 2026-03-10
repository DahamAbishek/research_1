import React, { useState, useEffect } from 'react';
import { userAPI } from '../services/api';
import './StreakCard.css';

function StreakCard() {
    const [streak, setStreak] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchStreak();
    }, []);

    const fetchStreak = async () => {
        try {
            const response = await userAPI.getStreak();
            setStreak(response.data);
        } catch (err) {
            console.error('Error fetching streak:', err);
        } finally {
            setLoading(false);
        }
    };

    if (loading) return <div className="streak-card loading">Loading...</div>;

    return (
        <div className="streak-card">
            <div className="streak-icon">🔥</div>
            <div className="streak-info">
                <div className="streak-current">
                    <span className="streak-number">{streak?.current_streak || 0}</span>
                    <span className="streak-label">Day Streak</span>
                </div>
                <div className="streak-best">
                    Best: {streak?.longest_streak || 0} days
                </div>
                {streak?.is_active_today && (
                    <div className="streak-active">✅ Active today!</div>
                )}
                {!streak?.is_active_today && streak?.current_streak > 0 && (
                    <div className="streak-warning">⚠️ Answer a question to keep your streak!</div>
                )}
            </div>
        </div>
    );
}

export default StreakCard;
