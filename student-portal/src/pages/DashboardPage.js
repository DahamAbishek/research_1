import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { userAPI } from '../services/api';
import './DashboardPage.css';

function DashboardPage({ user: initialUser }) {
    const navigate = useNavigate();
    const [user, setUser] = useState(initialUser);
    const [progress, setProgress] = useState([]);
    const [loading, setLoading] = useState(true);
    const [activeFilter, setActiveFilter] = useState(30);

    // Chart data state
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
            console.log('📥 Progress Response:', response.data);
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
            console.log(`📊 Fetching chart data for ${days} days...`);
            const response = await userAPI.getProgressHistory(days);
            console.log('📊 Chart Data Response:', response.data);
            setChartData(response.data);
        } catch (err) {
            console.error('Error fetching chart data:', err);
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

        if (days <= 30) {
            for (let i = 3; i >= 0; i--) {
                const d = new Date(now);
                d.setDate(d.getDate() - (i * 7));
                months.push(monthNames[d.getMonth()]);
            }
        } else {
            const numMonths = Math.ceil(days / 30);
            for (let i = numMonths - 1; i >= 0; i--) {
                const d = new Date(now);
                d.setMonth(d.getMonth() - i);
                months.push(monthNames[d.getMonth()]);
            }
        }
        return [...new Set(months)];
    };

    const handleFilterChange = (days) => {
        setActiveFilter(days);
    };

    const calculateAccuracy = () => {
        if (progress.length === 0) return 0;
        const totalCorrect = progress.reduce((sum, p) => sum + p.total_correct, 0);
        const totalQuestions = progress.reduce((sum, p) => sum + p.total_questions, 0);
        if (totalQuestions === 0) return 0;
        return ((totalCorrect / totalQuestions) * 100).toFixed(2);
    };

    const getTotalPasses = () => {
        return progress.reduce((sum, p) => sum + p.total_correct, 0);
    };

    const handleStartQuiz = () => {
        navigate('/quiz');
    };

    const getDifficultyName = () => {
        if (user?.current_difficulty_name) return user.current_difficulty_name;
        if (user?.current_difficulty?.name) return user.current_difficulty.name;
        if (typeof user?.current_difficulty === 'string') return user.current_difficulty;
        return 'Not Set';
    };

    const formatTimeSpent = () => {
        if (user?.total_time_spent_formatted) return user.total_time_spent_formatted;
        const totalSeconds = user?.total_time_spent || 0;
        const hours = Math.floor(totalSeconds / 3600);
        const minutes = Math.floor((totalSeconds % 3600) / 60);
        const seconds = totalSeconds % 60;

        if (hours > 0) return `${hours}h ${minutes}m`;
        if (minutes > 0) return `${minutes}m ${seconds}s`;
        return `${seconds}s`;
    };

    // Generate SVG path from chart data - only draw where there's actual data
    // Generate SVG path from chart data
const generateChartPath = () => {
    const data = chartData.progress_data;

    if (!data || data.length === 0) {
        return 'M 60 200 L 480 200';
    }

    const dataWithValues = data.filter(p => p.cumulative > 0);

    if (dataWithValues.length === 0) {
        return 'M 60 200 L 480 200';
    }

    const maxValue = Math.max(chartData.max_value || 40, 10);
    const chartWidth = 420;
    const chartHeight = 160;
    const startX = 60;
    const bottomY = 200;

    let path = '';

    // Spread data points evenly across the chart width
    dataWithValues.forEach((point, i) => {
        // Calculate X position - spread evenly across chart
        const x = startX + (i / Math.max(dataWithValues.length - 1, 1)) * chartWidth;

        // Calculate Y position
        const normalizedValue = Math.min(point.cumulative / maxValue, 1);
        const y = bottomY - (normalizedValue * chartHeight);

        if (i === 0) {
            // Start from bottom, then go up to first data point
            path += `M ${startX} ${bottomY} L ${x} ${y}`;
        } else {
            // Smooth curve to next point
            const prevPoint = dataWithValues[i - 1];
            const prevX = startX + ((i - 1) / Math.max(dataWithValues.length - 1, 1)) * chartWidth;
            const prevNormalized = Math.min(prevPoint.cumulative / maxValue, 1);
            const prevY = bottomY - (prevNormalized * chartHeight);

            const cpX = (prevX + x) / 2;
            path += ` Q ${cpX} ${prevY}, ${x} ${y}`;
        }
    });

    console.log('📈 Generated path:', path);
    return path;
};

// Generate fill path (area under the line)
const generateFillPath = () => {
    const data = chartData.progress_data;

    if (!data || data.length === 0) {
        return 'M 60 200 L 480 200 L 480 200 L 60 200 Z';
    }

    const dataWithValues = data.filter(p => p.cumulative > 0);

    if (dataWithValues.length === 0) {
        return 'M 60 200 L 480 200 L 480 200 L 60 200 Z';
    }

    const chartWidth = 420;
    const startX = 60;

    // Get the last point's X position
    const lastX = startX + chartWidth;

    const linePath = generateChartPath();
    return `${linePath} L ${lastX} 200 L ${startX} 200 Z`;
};

// Get highlight point (latest data point)
const getHighlightPoint = () => {
    const data = chartData.progress_data;
    if (!data || data.length === 0) return null;

    const dataWithValues = data.filter(p => p.cumulative > 0);
    if (dataWithValues.length === 0) return null;

    const maxValue = Math.max(chartData.max_value || 40, 10);
    const chartWidth = 420;
    const chartHeight = 160;
    const startX = 60;
    const bottomY = 200;

    const lastIndex = dataWithValues.length - 1;
    const x = startX + (lastIndex / Math.max(dataWithValues.length - 1, 1)) * chartWidth;
    const normalizedValue = Math.min(dataWithValues[lastIndex].cumulative / maxValue, 1);
    const y = bottomY - (normalizedValue * chartHeight);

    return { x, y, value: dataWithValues[lastIndex].cumulative };
};

    // Generate Y-axis labels based on max value
    const getYAxisLabels = () => {
        const max = chartData.max_value || 40;
        return [max, Math.round(max * 0.75), Math.round(max * 0.5), Math.round(max * 0.25), 0];
    };

    if (loading) {
        return (
            <div className="dashboard-page">
                <div className="loading-container">
                    <div className="spinner"></div>
                    <p>Loading dashboard...</p>
                </div>
            </div>
        );
    }

    const highlightPoint = getHighlightPoint();
    const yAxisLabels = getYAxisLabels();

    return (
        <div className="dashboard-page">
            {/* Header / Top Bar */}
            <div className="dashboard-header">
                <div className="welcome-section">
                    <span className="welcome-icon">E</span>
                    <span className="welcome-text">Welcome Learner,</span>
                </div>
                <div className="user-profile">
                    <div className="user-avatar">
                        <img src={`https://ui-avatars.com/api/?name=${user?.first_name}+${user?.last_name}&background=random`} alt="Avatar" />
                    </div>
                    <span className="user-name">{user?.first_name || 'User'} {user?.last_name || ''} ▼</span>
                </div>
            </div>

            {/* Title & Filters Row */}
            <div className="content-header">
                <h1 className="page-title">
                    Overall Progress <span className="info-icon">?</span>
                </h1>
                <div className="time-filters">
                    <button
                        className={`filter-btn ${activeFilter === 30 ? 'active' : ''}`}
                        onClick={() => handleFilterChange(30)}
                    >
                        30 days
                    </button>
                    <button
                        className={`filter-btn ${activeFilter === 90 ? 'active' : ''}`}
                        onClick={() => handleFilterChange(90)}
                    >
                        90 days
                    </button>
                    <button
                        className={`filter-btn ${activeFilter === 180 ? 'active' : ''}`}
                        onClick={() => handleFilterChange(180)}
                    >
                        6 months
                    </button>
                    <button
                        className={`filter-btn ${activeFilter === 270 ? 'active' : ''}`}
                        onClick={() => handleFilterChange(270)}
                    >
                        9 months
                    </button>
                </div>
            </div>

            {/* Main Content Grid: Chart (Left) & Stats (Right) */}
            <div className="dashboard-main-grid">

                {/* Left Column: Chart Card */}
                <div className="chart-card">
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

                            {/* Y-axis labels */}
                            {yAxisLabels.map((label, index) => (
                                <text
                                    key={index}
                                    x="5"
                                    y={40 + index * 40}
                                    fontSize="11"
                                    fill="#999"
                                >
                                    {label}
                                </text>
                            ))}

                            {/* Horizontal grid lines */}
                            {yAxisLabels.map((_, index) => (
                                <line
                                    key={index}
                                    x1="60"
                                    y1={40 + index * 40}
                                    x2="480"
                                    y2={40 + index * 40}
                                    stroke="#eee"
                                    strokeWidth="1"
                                />
                            ))}

                            {/* X-axis line */}
                            <line x1="60" y1="200" x2="480" y2="200" stroke="#ddd" strokeWidth="2"/>

                            {/* Filled area */}
                            <path
                                d={generateFillPath()}
                                fill="url(#areaGradient)"
                            />

                            {/* Line */}
                            <path
                                d={generateChartPath()}
                                fill="none"
                                stroke="#b721ff"
                                strokeWidth="3"
                                strokeLinecap="round"
                            />

                            {/* Highlight point */}
                            {highlightPoint && (
                                <>
                                    <circle
                                        cx={highlightPoint.x}
                                        cy={highlightPoint.y}
                                        r="5"
                                        fill="white"
                                        stroke="#b721ff"
                                        strokeWidth="2"
                                    />
                                    <circle
                                        cx={highlightPoint.x}
                                        cy={highlightPoint.y}
                                        r="12"
                                        fill="#b721ff"
                                        fillOpacity="0.2"
                                    />
                                </>
                            )}
                        </svg>
                    </div>

                    {/* X-axis month labels */}
                    <div className="chart-labels">
                        {(chartData.months.length > 0 ? chartData.months : getDefaultMonths(activeFilter)).map((month, index, arr) => (
                            <span
                                key={index}
                                className={index === arr.length - 1 ? 'active-label' : ''}
                            >
                                {month}
                            </span>
                        ))}
                    </div>
                </div>

                {/* Right Column: Stats Grid */}
                <div className="stats-grid">
                    <div className="stat-card points-card">
                        <div className="stat-icon-wrapper">
                            <div className="stat-icon">📈</div>
                            <span className="trend-arrow">▲</span>
                        </div>
                        <div className="stat-value">{user?.total_points || 0}</div>
                        <div className="stat-label">Total Points</div>
                        <span className="stat-badge">?</span>
                    </div>

                    <div className="stat-card accuracy-card">
                        <div className="stat-icon-wrapper">
                            <div className="stat-icon">📋</div>
                            <div className="stat-trend">
                                <span className="trend-arrow">▲</span>
                                <span className="trend-value">12.43%</span>
                            </div>
                        </div>
                        <div className="stat-value">{calculateAccuracy()}%</div>
                        <div className="stat-label">Accuracy</div>
                        <span className="stat-badge">?</span>
                    </div>

                    <div className="stat-card difficulty-card">
                        <div className="stat-icon-wrapper">
                            <div className="stat-icon">👤</div>
                        </div>
                        <div className="stat-value">{getDifficultyName()}</div>
                        <div className="stat-label">Difficulty Level</div>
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
                </div>
            </div>

            {/* Start Quiz Button */}
            <div className="start-quiz-section">
                <button className="start-quiz-btn" onClick={handleStartQuiz}>
                    START QUIZ
                </button>
            </div>
        </div>
    );
}

export default DashboardPage;