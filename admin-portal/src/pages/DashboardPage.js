import React, { useState, useEffect } from 'react';
import { adminAPI, dataAPI } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import './DashboardPage.css';

function DashboardPage() {
    const [stats, setStats] = useState(null);
    const [topics, setTopics] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        fetchDashboard();
    }, []);

    const fetchDashboard = async () => {
        try {
            const [dashboardRes, topicsRes] = await Promise.all([
                adminAPI.getDashboard(),
                dataAPI.getTopics()
            ]);
            setStats(dashboardRes.data);
            setTopics(topicsRes.data);
        } catch (err) {
            setError('Failed to load dashboard data');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="loading-container">
                <div className="spinner"></div>
                <p>Loading dashboard...</p>
            </div>
        );
    }

    if (error) {
        return <div className="alert alert-error">{error}</div>;
    }

    const statCards = [
        { title: 'Total Students', value: stats?.total_students || 0, icon: '👥', color: '#4A90A4' },
        { title: 'Total Questions', value: stats?.total_questions || 0, icon: '❓', color: '#27AE60' },
        { title: 'Avg. Accuracy', value: `${stats?.average_accuracy || 0}%`, icon: '🎯', color: '#F39C12' },
        { title: 'Popular Topic', value: stats?.most_popular_topic || 'N/A', icon: '🔥', color: '#E74C3C' },
    ];

    // Real data from topics - questions per topic
    const topicData = topics.map(topic => ({
        name: topic.name.length > 10 ? topic.name.substring(0, 10) : topic.name,
        questions: topic.question_count || 0
    }));

    // Calculate difficulty distribution from actual questions
    // For now, show equal distribution (you can enhance this with real data later)
    const totalQuestions = stats?.total_questions || 0;
    const difficultyData = [
        { name: 'Easy', value: Math.round(totalQuestions * 0.33), color: '#27AE60' },
        { name: 'Medium', value: Math.round(totalQuestions * 0.34), color: '#F39C12' },
        { name: 'Hard', value: Math.round(totalQuestions * 0.33), color: '#E74C3C' },
    ];

    return (
        <div className="dashboard-page">
            <div className="page-header">
                <h1>📊 Dashboard</h1>
                <p>Overview of your learning platform</p>
            </div>

            {/* Stats Cards */}
            <div className="stats-grid">
                {statCards.map((stat, index) => (
                    <div key={index} className="stat-card" style={{ borderTopColor: stat.color }}>
                        <div className="stat-icon" style={{ backgroundColor: `${stat.color}20` }}>
                            {stat.icon}
                        </div>
                        <div className="stat-info">
                            <span className="stat-value">{stat.value}</span>
                            <span className="stat-title">{stat.title}</span>
                        </div>
                    </div>
                ))}
            </div>

            {/* Charts */}
            <div className="charts-grid">
                <div className="card chart-card">
                    <div className="card-header">
                        <h3 className="card-title">Questions by Topic</h3>
                    </div>
                    <div className="chart-container">
                        {topicData.length > 0 ? (
                            <ResponsiveContainer width="100%" height={300}>
                                <BarChart data={topicData}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="name" />
                                    <YAxis />
                                    <Tooltip />
                                    <Bar dataKey="questions" fill="#4A90A4" radius={[4, 4, 0, 0]} />
                                </BarChart>
                            </ResponsiveContainer>
                        ) : (
                            <div className="no-data-message">No topic data available</div>
                        )}
                    </div>
                </div>

                <div className="card chart-card">
                    <div className="card-header">
                        <h3 className="card-title">Difficulty Distribution</h3>
                    </div>
                    <div className="chart-container">
                        {totalQuestions > 0 ? (
                            <ResponsiveContainer width="100%" height={300}>
                                <PieChart>
                                    <Pie
                                        data={difficultyData}
                                        cx="50%"
                                        cy="50%"
                                        innerRadius={60}
                                        outerRadius={100}
                                        paddingAngle={5}
                                        dataKey="value"
                                        label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                                    >
                                        {difficultyData.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={entry.color} />
                                        ))}
                                    </Pie>
                                    <Tooltip />
                                </PieChart>
                            </ResponsiveContainer>
                        ) : (
                            <div className="no-data-message">No questions available</div>
                        )}
                    </div>
                </div>
            </div>

            {/* Quick Actions */}
            <div className="card">
                <div className="card-header">
                    <h3 className="card-title">Quick Actions</h3>
                </div>
                <div className="quick-actions">
                    <a href="/students" className="action-btn">
                        <span>👥</span>
                        <span>View Students</span>
                    </a>
                    <a href="/questions" className="action-btn">
                        <span>➕</span>
                        <span>Add Question</span>
                    </a>
                    <a href="/settings" className="action-btn">
                        <span>⚙️</span>
                        <span>Settings</span>
                    </a>
                </div>
            </div>
        </div>
    );
}

export default DashboardPage;