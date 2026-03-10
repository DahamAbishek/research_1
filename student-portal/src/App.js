import React, { useState, useEffect } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { authAPI } from './services/api';

// Pages
import LandingPage from './pages/LandingPage';
import AboutPage from './pages/AboutPage'; // Import the new About Page
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import SetupPage from './pages/SetupPage';
import DashboardPage from './pages/DashboardPage';
import QuizPage from './pages/QuizPage';
import LeaderboardPage from './pages/LeaderboardPage';
import SettingsPage from './pages/SettingsPage';

// Components
import Navbar from './components/common/Navbar';

// Styles
import './index.css';

function App() {
    const [user, setUser] = useState(null);
    const [needsSetup, setNeedsSetup] = useState(false);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        checkAuth();
    }, []);

    const checkAuth = async () => {
        const token = localStorage.getItem('token');
        if (!token) {
            setLoading(false);
            return;
        }

        try {
            const response = await authAPI.getCurrentUser();
            setUser(response.data.user);
            setNeedsSetup(response.data.needs_setup);
        } catch (error) {
            localStorage.removeItem('token');
        } finally {
            setLoading(false);
        }
    };

    const handleLogin = (userData, setupRequired) => {
        setUser(userData);
        setNeedsSetup(setupRequired);
    };

    const handleSetupComplete = (userData) => {
        setUser(userData);
        setNeedsSetup(false);
    };

    const handleLogout = async () => {
        await authAPI.logout();
        setUser(null);
        setNeedsSetup(false);
    };

    if (loading) {
        return (
            <div className="loading-container" style={{ minHeight: '100vh' }}>
                <div className="spinner"></div>
                <p>Loading...</p>
            </div>
        );
    }

    // Not logged in (Guest view)
    if (!user) {
        return (
            <Routes>
                <Route path="/" element={<LandingPage />} />
                <Route path="/about" element={<AboutPage />} /> {/* Added the isolated About Route */}
                <Route path="/login" element={<LoginPage onLogin={handleLogin} />} />
                <Route path="/register" element={<RegisterPage onLogin={handleLogin} />} />
                <Route path="*" element={<Navigate to="/" />} />
            </Routes>
        );
    }

    // Needs setup
    if (needsSetup) {
        return (
            <Routes>
                <Route path="/setup" element={<SetupPage user={user} onSetupComplete={handleSetupComplete} />} />
                <Route path="*" element={<Navigate to="/setup" />} />
            </Routes>
        );
    }

    // Logged in (Authenticated view)
    return (
        <div className="app-layout">
            <Navbar user={user} onLogout={handleLogout} />
            <main className="main-content">
                <Routes>
                    <Route path="/dashboard" element={<DashboardPage user={user} />} />
                    <Route path="/quiz" element={<QuizPage user={user} />} />
                    <Route path="/leaderboard" element={<LeaderboardPage user={user} />} />
                    <Route path="/settings" element={<SettingsPage user={user} setUser={setUser} />} />
                    {/* Optional: Add about here too if you want logged-in users to access it */}
                    <Route path="/about" element={<AboutPage />} />
                    <Route path="*" element={<Navigate to="/dashboard" />} />
                </Routes>
            </main>
        </div>
    );
}

export default App;