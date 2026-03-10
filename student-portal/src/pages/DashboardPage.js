import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { userAPI } from '../services/api';
import './DashboardPage.css';
import StreakCard from '../components/StreakCard';
import StudyGoals from '../components/StudyGoals';

function DashboardPage({ user: initialUser }) {
    const navigate = useNavigate();
    const [user, setUser] = useState(initialUser);
    const [progress, setProgress] = useState([]);
    const [loading, setLoading] = useState(true);
    const [activeFilter, setActiveFilter] = useState(30);

    const [chartData, setChartData] = useState({
        progress_data: [],
        max_value: 40,
        months: [],
        total_correct: 0,
        total_wrong: 0
    });

    useEffect(() => {
        fetchData();
    }, []);

    useEffect(() => {
        fetchChartData(activeFilter);
    }, [activeFilter]);

    const fetchData = async () => {
        try {
            const response = await userAPI.getProgress();
            setProgress(response.data.progress || []);
            if (response.data.user) {
                setUser(response.data.user);
            }
        } catch (err) {
            console.error('Error fetching data:', err);
        } finally {
            setLoading(false);
        }
    };

    const fetchChartData = async (days) => {
        try {
            const response = await userAPI.getProgressHistory(days);
            // Ensure we always have a default set of months for the UI alignment
            if (!response.data.months || response.data.months.length === 0) {
                response.data.months = getDefaultMonths(days);
            }
            setChartData(response.data);
        } catch (err) {
            setChartData({
                progress_data: [],
                max_value: 40,
                months: getDefaultMonths(days),
                total_correct: 0,
                total_wrong: 0
            });
        }
    };

    const getDefaultMonths = (days) => {
        const months = [];
        const now = new Date();
        const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

        // Default to 12 months if it's a long-term view, otherwise 4-6
        const numMonths = days > 200 ? 12 : (days <= 30 ? 4 : Math.ceil(days / 30));

        for (let i = numMonths - 1; i >= 0; i--) {
            const d = new Date(now);
            d.setMonth(d.getMonth() - i);
            months.push(monthNames[d.getMonth()]);
        }
        return months;
    };

    const calculateAccuracy = () => {
        if (progress.length === 0) return 0;
        const totalCorrect = progress.reduce((sum, p) => sum + p.total_correct, 0);
        const totalQuestions = progress.reduce((sum, p) => sum + p.total_questions, 0);
        return totalQuestions === 0 ? 0 : ((totalCorrect / totalQuestions) * 100).toFixed(2);
    };

    const getTotalPasses = () => progress.reduce((sum, p) => sum + p.total_correct, 0);

    const formatTimeSpent = () => {
        if (user?.total_time_spent_formatted) return user.total_time_spent_formatted;
        const totalSeconds = user?.total_time_spent || 0;
        const hours = Math.floor(totalSeconds / 3600);
        const minutes = Math.floor((totalSeconds % 3600) / 60);
        return hours > 0 ? `${hours}h ${minutes}m` : `${minutes}m ${totalSeconds % 60}s`;
    };

    // Chart Dimensions
    const chartWidth = 420;
    const startX = 60;
    const bottomY = 200;
    const chartHeight = 160;

    const generateChartPath = () => {
        const data = chartData.progress_data;
        if (!data || data.length === 0) return '';
        const maxValue = Math.max(chartData.max_value || 40, 10);

        return data.map((point, i) => {
            const x = startX + (i / Math.max(data.length - 1, 1)) * chartWidth;
            const y = bottomY - (Math.min(point.cumulative / maxValue, 1) * chartHeight);
            return (i === 0 ? `M` : `L`) + ` ${x} ${y}`;
        }).join(' ');
    };

    const generateFillPath = () => {
        const linePath = generateChartPath();
        if (!linePath) return '';
        return `${linePath} L ${startX + chartWidth} ${bottomY} L ${startX} ${bottomY} Z`;
    };

    if (loading) return <div className="dashboard-page"><div className="spinner"></div><p>Loading...</p></div>;

    const yAxisLabels = [chartData.max_value, Math.round(chartData.max_value * 0.5), 0];

    return (
        <div className="dashboard-page">
            <header className="dashboard-header">
                <div className="welcome-section">
                    <span className="welcome-icon">E</span>
                    <span className="welcome-text">Welcome Learner,</span>
                </div>
                <div className="user-profile">
                    <div className="user-avatar">
                        <img src={`https://ui-avatars.com/api/?name=${user?.first_name}+${user?.last_name}&background=random`} alt="Avatar" />
                    </div>
                    <span className="user-name">{user?.first_name} {user?.last_name} ▼</span>
                </div>
            </header>

            <div className="content-header">
                <h1 className="page-title">Overall Progress <span className="info-icon">?</span></h1>
                <div className="time-filters">
                    {[30, 90, 180, 270].map(d => (
                        <button key={d} className={`filter-btn ${activeFilter === d ? 'active' : ''}`} onClick={() => setActiveFilter(d)}>
                            {d === 30 ? '30 days' : d === 90 ? '90 days' : `${d/30} months`}
                        </button>
                    ))}
                </div>
            </div>

            <main className="dashboard-main-grid">
                <section className="chart-card">
                    <div className="chart-header">
                        <h3>Total Passes</h3>
                        <div className="chart-value">{getTotalPasses()}</div>
                    </div>
                    <div className="chart-container">
                        <svg viewBox="0 0 500 240" className="progress-chart" preserveAspectRatio="xMidYMid meet">
                            <defs>
                                <linearGradient id="areaGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                                    <stop offset="0%" stopColor="#9C27B0" stopOpacity="0.4"/>
                                    <stop offset="100%" stopColor="#9C27B0" stopOpacity="0.05"/>
                                </linearGradient>
                            </defs>
                            {yAxisLabels.map((label, i) => (
                                <g key={i}>
                                    <text x="5" y={200 - (i * 80)} fontSize="11" fill="#999">{label}</text>
                                    <line x1="60" y1={200 - (i * 80)} x2="480" y2={200 - (i * 80)} stroke="#eee" strokeWidth="1" />
                                </g>
                            ))}
                            <path d={generateFillPath()} fill="url(#areaGradient)" />
                            <path d={generateChartPath()} fill="none" stroke="#b721ff" strokeWidth="3" strokeLinecap="round" />
                        </svg>
                    </div>
                    <div className="chart-labels">
                        {chartData.months.map((m, i) => (
                            <span key={i} className={i === chartData.months.length - 1 ? 'active-label' : ''}>{m}</span>
                        ))}
                    </div>
                </section>

                <section className="stats-grid">
                    <div className="stat-card points-card">
                        <div className="stat-icon-wrapper">
                            <div className="stat-icon">📈</div>
                        </div>
                        <div className="stat-value">{user?.total_points || 0}</div>
                        <div className="stat-label">Total Points</div>
                        <span className="stat-badge">?</span>
                    </div>
                    <div className="stat-card accuracy-card">
                        <div className="stat-icon-wrapper">
                            <div className="stat-icon">📋</div>
                        </div>
                        <div className="stat-value">{calculateAccuracy()}%</div>
                        <div className="stat-label">Accuracy</div>
                        <span className="stat-badge">?</span>
                    </div>
                    <div className="stat-card difficulty-card">
                        <div className="stat-icon-wrapper">
                            <div className="stat-icon">👤</div>
                        </div>
                        <div className="stat-value">{user?.current_difficulty_name || 'Medium'}</div>
                        <div className="stat-label">Difficulty</div>
                        <span className="stat-badge">?</span>
                    </div>
                    <div className="stat-card time-card">
                        <div className="stat-icon-wrapper">
                            <div className="stat-icon">⏱️</div>
                        </div>
                        <div className="stat-value">{formatTimeSpent()}</div>
                        <div className="stat-label">Time Spent</div>
                        <span className="stat-badge">?</span>
                    </div>
                </section>
            </main>

            <section className="dashboard-extras">
                <StreakCard />
                <StudyGoals />
            </section>

            <footer className="start-quiz-section">
                <button className="start-quiz-btn" onClick={() => navigate('/quiz')}>START QUIZ</button>
            </footer>
        </div>
    );
}

export default DashboardPage;