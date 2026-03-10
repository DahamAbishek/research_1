import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { adminAPI } from '../services/api';
import './UserDetailPage.css';

function UserDetailPage() {
    const { userId } = useParams();
    const navigate = useNavigate();
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        fetchUserDetail();
    }, [userId]);

    const fetchUserDetail = async () => {
        try {
            const response = await adminAPI.getUserDetail(userId);
            setData(response.data);
        } catch (err) {
            console.error('Error fetching user detail:', err);
            setError('Failed to load user details');
        } finally {
            setLoading(false);
        }
    };

    const getTrendIcon = (trend) => {
        switch (trend) {
            case 'improved': return '📈';
            case 'declined': return '📉';
            default: return '➡️';
        }
    };

    const getTrendColor = (trend) => {
        switch (trend) {
            case 'improved': return '#4CAF50';
            case 'declined': return '#F44336';
            default: return '#FF9800';
        }
    };

    if (loading) return <div className="user-detail-page loading">Loading...</div>;
    if (error) return <div className="user-detail-page error">{error}</div>;
    if (!data) return <div className="user-detail-page error">No data found</div>;

    const { user, current_month, previous_month, comparison, weekly_breakdown, topic_performance, difficulty_performance, milestone_history } = data;

    return (
        <div className="user-detail-page">
            <button className="btn-back" onClick={() => navigate(-1)}>← Back</button>

            {/* User Header */}
            <div className="user-header">
                <div className="user-avatar-large">
                    {user.first_name?.charAt(0) || user.username?.charAt(0) || 'U'}
                </div>
                <div className="user-info">
                    <h1>{user.first_name} {user.last_name}</h1>
                    <p className="user-email">{user.email}</p>
                    <div className="user-badges">
                        <span className="badge">{user.badge}</span>
                        <span className="points">{user.total_points} pts</span>
                        <span className="difficulty">{user.current_difficulty}</span>
                    </div>
                </div>
            </div>

            {/* Month Comparison */}
            <div className="comparison-section">
                <h2>📊 Monthly Progress Comparison</h2>

                <div className="comparison-cards">
                    {/* Previous Month */}
                    <div className="month-card previous">
                        <h3>{previous_month.month_name}</h3>
                        <div className="month-stats">
                            <div className="stat">
                                <span className="value">{previous_month.total_questions}</span>
                                <span className="label">Questions</span>
                            </div>
                            <div className="stat">
                                <span className="value">{previous_month.accuracy}%</span>
                                <span className="label">Accuracy</span>
                            </div>
                            <div className="stat">
                                <span className="value">{previous_month.time_spent_formatted}</span>
                                <span className="label">Time Spent</span>
                            </div>
                        </div>
                    </div>

                    {/* Trend Arrow */}
                    <div className="trend-indicator" style={{ color: getTrendColor(comparison.accuracy_trend) }}>
                        <span className="trend-icon">{getTrendIcon(comparison.accuracy_trend)}</span>
                        <span className="trend-value">
                            {comparison.accuracy_change > 0 ? '+' : ''}{comparison.accuracy_change}%
                        </span>
                        <span className="trend-label">{comparison.accuracy_trend}</span>
                    </div>

                    {/* Current Month */}
                    <div className="month-card current">
                        <h3>{current_month.month_name}</h3>
                        <div className="month-stats">
                            <div className="stat">
                                <span className="value">{current_month.total_questions}</span>
                                <span className="label">Questions</span>
                            </div>
                            <div className="stat">
                                <span className="value">{current_month.accuracy}%</span>
                                <span className="label">Accuracy</span>
                            </div>
                            <div className="stat">
                                <span className="value">{current_month.time_spent_formatted}</span>
                                <span className="label">Time Spent</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            {/* Weekly Breakdown */}
            <div className="weekly-section">
                <h2>📅 Weekly Breakdown (Current Month)</h2>
                <div className="weekly-chart">
                    {weekly_breakdown.map((week, index) => (
                        <div key={index} className="week-bar">
                            <div
                                className="bar"
                                style={{ height: `${Math.min(week.accuracy, 100)}%` }}
                                title={`${week.accuracy}%`}
                            >
                                <span className="bar-value">{week.accuracy}%</span>
                            </div>
                            <span className="week-label">{week.week}</span>
                            <span className="week-questions">{week.total_questions} Q</span>
                        </div>
                    ))}
                </div>
            </div>

            {/* Performance by Topic */}
            <div className="performance-section">
                <h2>📚 Performance by Topic</h2>
                <div className="performance-grid">
                    {topic_performance.map(topic => (
                        <div key={topic.topic_id} className="performance-card">
                            <h4>{topic.topic_name}</h4>
                            <div className="performance-bar">
                                <div
                                    className="fill"
                                    style={{
                                        width: `${topic.accuracy}%`,
                                        backgroundColor: topic.accuracy >= 70 ? '#4CAF50' : topic.accuracy >= 50 ? '#FF9800' : '#F44336'
                                    }}
                                ></div>
                            </div>
                            <div className="performance-stats">
                                <span>{topic.correct_answers}/{topic.total_questions}</span>
                                <span>{topic.accuracy}%</span>
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Performance by Difficulty */}
            <div className="performance-section">
                <h2>⚡ Performance by Difficulty</h2>
                <div className="performance-grid">
                    {difficulty_performance.map(diff => (
                        <div key={diff.difficulty_id} className="performance-card">
                            <h4>{diff.difficulty_name}</h4>
                            <div className="performance-bar">
                                <div
                                    className="fill"
                                    style={{
                                        width: `${diff.accuracy}%`,
                                        backgroundColor: diff.accuracy >= 70 ? '#4CAF50' : diff.accuracy >= 50 ? '#FF9800' : '#F44336'
                                    }}
                                ></div>
                            </div>
                            <div className="performance-stats">
                                <span>{diff.correct_answers}/{diff.total_questions}</span>
                                <span>{diff.accuracy}%</span>
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Milestone History */}
            <div className="milestone-section">
                <h2>🏆 Recent Milestones</h2>
                <div className="milestone-list">
                    {milestone_history.length === 0 ? (
                        <p className="no-data">No completed milestones yet</p>
                    ) : (
                        milestone_history.map(m => (
                            <div key={m.id} className="milestone-item">
                                <div className="milestone-info">
                                    <span className="milestone-topic">{m.topic}</span>
                                    <span className="milestone-difficulty">{m.difficulty}</span>
                                </div>
                                <div className="milestone-score">
                                    <span className={`score ${m.score >= 70 ? 'good' : 'low'}`}>
                                        {m.score?.toFixed(1)}%
                                    </span>
                                    {m.recommendation && m.recommendation !== 'stay' && (
                                        <span className={`recommendation ${m.recommendation}`}>
                                            {m.recommendation === 'higher' ? '⬆️' : '⬇️'}
                                        </span>
                                    )}
                                </div>
                                <div className="milestone-date">{m.completed_at}</div>
                            </div>
                        ))
                    )}
                </div>
            </div>
        </div>
    );
}
<button onClick={() => navigate(`/users/${user.id}`)}>
    View Details
</button>

export default UserDetailPage;