import React, { useState, useEffect } from 'react';
import { dataAPI } from '../services/api';
import './LeaderboardPage.css';

function LeaderboardPage({ user }) {
    const [leaderboard, setLeaderboard] = useState([]);
    const [currentUserRank, setCurrentUserRank] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        fetchLeaderboard();
    }, []);

    const fetchLeaderboard = async () => {
        try {
            const response = await dataAPI.getLeaderboard();
            setLeaderboard(response.data.leaderboard || []);
            setCurrentUserRank(response.data.current_user || null);
        } catch (err) {
            console.error('Error fetching leaderboard:', err);
            setError('Failed to load leaderboard');
        } finally {
            setLoading(false);
        }
    };

    const getBadgeEmoji = (badge) => {
        const badges = {
            'Beginner': '🌱',
            'Learner': '📚',
            'Achiever': '⭐',
            'Scholar': '🎓',
            'Expert': '🏆',
            'Master': '👑',
        };
        return badges[badge] || '🌱';
    };

    const getRankMedal = (rank) => {
        if (rank === 1) return '🥇';
        if (rank === 2) return '🥈';
        if (rank === 3) return '🥉';
        return rank;
    };

    if (loading) {
        return (
            <div className="leaderboard-page">
                <div className="loading-container">
                    <div className="spinner"></div>
                    <p>Loading leaderboard...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="leaderboard-page">
            <div className="leaderboard-container">
                <div className="leaderboard-header">
                    <h1>🏆 Leaderboard</h1>
                    <p>See how you rank against other learners!</p>
                </div>

                {error && <div className="alert alert-error">{error}</div>}

                {/* Your Rank Card */}
                {currentUserRank && (
                    <div className="your-rank-card">
                        <div className="rank-badge">#{currentUserRank.rank}</div>
                        <div className="rank-info">
                            <span className="rank-label">Your Current Ranking</span>
                            <span className="rank-points">{currentUserRank.total_points} Points</span>
                        </div>
                        <div className="rank-badge-icon">
                            {getBadgeEmoji(currentUserRank.badge)}
                        </div>
                    </div>
                )}

                {/* Top 3 Podium */}
                {leaderboard.length >= 3 && (
                    <div className="podium">
                        <div className="podium-item second">
                            <div className="podium-avatar">
                                {leaderboard[1]?.first_name?.charAt(0) || '2'}
                            </div>
                            <div className="podium-name">{leaderboard[1]?.username}</div>
                            <div className="podium-points">{leaderboard[1]?.total_points} pts</div>
                            <div className="podium-stand">🥈</div>
                        </div>
                        <div className="podium-item first">
                            <div className="podium-crown">👑</div>
                            <div className="podium-avatar">
                                {leaderboard[0]?.first_name?.charAt(0) || '1'}
                            </div>
                            <div className="podium-name">{leaderboard[0]?.username}</div>
                            <div className="podium-points">{leaderboard[0]?.total_points} pts</div>
                            <div className="podium-stand">🥇</div>
                        </div>
                        <div className="podium-item third">
                            <div className="podium-avatar">
                                {leaderboard[2]?.first_name?.charAt(0) || '3'}
                            </div>
                            <div className="podium-name">{leaderboard[2]?.username}</div>
                            <div className="podium-points">{leaderboard[2]?.total_points} pts</div>
                            <div className="podium-stand">🥉</div>
                        </div>
                    </div>
                )}

                {/* Leaderboard Table */}
                <div className="leaderboard-table">
                    {leaderboard.length === 0 ? (
                        <div className="empty-message">
                            No students on the leaderboard yet. Be the first! 🚀
                        </div>
                    ) : (
                        leaderboard.map((student, index) => (
                            <div
                                key={student.id}
                                className={`leaderboard-row ${student.id === user?.id ? 'current-user' : ''}`}
                            >
                                <div className="row-rank">{getRankMedal(index + 1)}</div>
                                <div className="row-avatar">
                                    {student.first_name?.charAt(0) || student.username.charAt(0)}
                                </div>
                                <div className="row-info">
                                    <span className="row-name">{student.username}</span>
                                    {student.id === user?.id && <span className="you-tag">You</span>}
                                </div>
                                <div className="row-badge">
                                    {getBadgeEmoji(student.badge)} {student.badge}
                                </div>
                                <div className="row-points">{student.total_points} pts</div>
                            </div>
                        ))
                    )}
                </div>
            </div>
        </div>
    );
}

export default LeaderboardPage;