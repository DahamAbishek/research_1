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

    const getRankDisplay = (rank) => {
        return `#${rank}`;
    };

    if (loading) {
        return (
            <div className="leaderboard-page">
                <div className="loading-container" style={{ margin: 'auto', textAlign: 'center' }}>
                    <div className="spinner"></div>
                    <p>Loading leaderboard...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="leaderboard-page">

            {/* Top Header */}
            <div className="page-header">
                <h1 className="page-title">🏆 Leaderboard</h1>
                <div className="user-profile">
                    <span className="user-name">{user?.first_name || 'User'} {user?.last_name || ''}</span>
                    <div className="user-avatar">
                        <img src={`https://ui-avatars.com/api/?name=${user?.first_name}+${user?.last_name}&background=random`} alt="Avatar" />
                    </div>
                </div>
            </div>

            <div className="leaderboard-main-content">
                {error && <div className="alert alert-error">{error}</div>}

                {/* Top Banner for Current User */}
                {currentUserRank && (
                    <div className="user-rank-banner">
                        <div className="banner-text">
                            <h2>You're doing great, {user?.first_name}!</h2>
                            <p>Keep taking quizzes to climb the leaderboard.</p>
                        </div>
                        <div className="banner-stats">
                            <div className="stat-block">
                                <span className="stat-label">Your Rank</span>
                                <span className="stat-value">#{currentUserRank.rank}</span>
                            </div>
                            <div className="stat-divider"></div>
                            <div className="stat-block">
                                <span className="stat-label">Level</span>
                                <span className="stat-value level-text">
                                    {getBadgeEmoji(currentUserRank.badge)} {currentUserRank.badge || 'Starter'}
                                </span>
                            </div>
                            <div className="stat-divider"></div>
                            <div className="stat-block">
                                <span className="stat-label">Total Points</span>
                                <span className="stat-value">{currentUserRank.total_points}</span>
                            </div>
                        </div>
                    </div>
                )}

                {/* Middle: Centered Podium */}
                {leaderboard.length >= 3 && (
                    <div className="podium-section">
                        {/* 2nd Place */}
                        <div className="podium-item second">
                            <div className="podium-avatar silver-border">
                                <img src={`https://ui-avatars.com/api/?name=${leaderboard[1]?.username}&background=random`} alt="2nd" />
                                <div className="rank-circle silver">2</div>
                            </div>
                            <div className="podium-name">{leaderboard[1]?.username}</div>
                            <div className="podium-points">{leaderboard[1]?.total_points} pts</div>
                            <div className="podium-badge">
                                {getBadgeEmoji(leaderboard[1]?.badge)} {leaderboard[1]?.badge || 'Starter'}
                            </div>
                            <div className="podium-bar silver-bg"></div>
                        </div>

                        {/* 1st Place */}
                        <div className="podium-item first">
                            <div className="crown">👑</div>
                            <div className="podium-avatar gold-border">
                                <img src={`https://ui-avatars.com/api/?name=${leaderboard[0]?.username}&background=random`} alt="1st" />
                                <div className="rank-circle gold">1</div>
                            </div>
                            <div className="podium-name">{leaderboard[0]?.username}</div>
                            <div className="podium-points">{leaderboard[0]?.total_points} pts</div>
                            <div className="podium-badge">
                                {getBadgeEmoji(leaderboard[0]?.badge)} {leaderboard[0]?.badge || 'Starter'}
                            </div>
                            <div className="podium-bar gold-bg"></div>
                        </div>

                        {/* 3rd Place */}
                        <div className="podium-item third">
                            <div className="podium-avatar bronze-border">
                                <img src={`https://ui-avatars.com/api/?name=${leaderboard[2]?.username}&background=random`} alt="3rd" />
                                <div className="rank-circle bronze">3</div>
                            </div>
                            <div className="podium-name">{leaderboard[2]?.username}</div>
                            <div className="podium-points">{leaderboard[2]?.total_points} pts</div>
                            <div className="podium-badge">
                                {getBadgeEmoji(leaderboard[2]?.badge)} {leaderboard[2]?.badge || 'Starter'}
                            </div>
                            <div className="podium-bar bronze-bg"></div>
                        </div>
                    </div>
                )}

                {/* Bottom: Leaderboard List */}
                <div className="leaderboard-list-container">
                    {leaderboard.length === 0 ? (
                        <div className="empty-message" style={{ textAlign: 'center', padding: '20px', color: '#888' }}>
                            No students on the leaderboard yet. Be the first! 🚀
                        </div>
                    ) : (
                        leaderboard.map((student, index) => {
                            if (index < 3) return null;

                            const isCurrentUser = student.id === user?.id;

                            return (
                                <div key={student.id} className={`list-row ${isCurrentUser ? 'highlight-row' : ''}`}>
                                    <div className="row-left">
                                        <div className="row-rank">{getRankDisplay(index + 1)}</div>
                                        <div className="row-avatar-small">
                                            <img src={`https://ui-avatars.com/api/?name=${student.username}&background=random`} alt="Avatar" />
                                        </div>
                                        <div className="row-name">
                                            {student.username}
                                            {isCurrentUser && <span className="you-badge">You</span>}
                                        </div>
                                    </div>
                                    <div className="row-right">
                                        <span className="row-badge-name">
                                            {getBadgeEmoji(student.badge)} {student.badge || 'Starter'}
                                        </span>
                                        <span className="row-points">{student.total_points} pts</span>
                                    </div>
                                </div>
                            );
                        })
                    )}
                </div>
            </div>
        </div>
    );
}

export default LeaderboardPage;