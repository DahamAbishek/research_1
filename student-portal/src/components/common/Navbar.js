import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import './Navbar.css';

function Navbar({ user, onLogout }) {
    const navigate = useNavigate();
    const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

    const handleLogout = () => {
        onLogout();
        navigate('/');
    };

    return (
        <nav className="navbar">
            <div className="navbar-brand">
                <div className="navbar-logo">
                    <img src="/mets-logo.png" alt="METS" onError={(e) => {
                        e.target.style.display = 'none';
                    }} />
                </div>
                <span className="navbar-title">METS</span>
            </div>

            <button
                className="mobile-menu-btn"
                onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
            >
                ☰
            </button>

            <div className={`navbar-menu ${isMobileMenuOpen ? 'open' : ''}`}>
                <NavLink
                    to="/dashboard"
                    className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
                    onClick={() => setIsMobileMenuOpen(false)}
                >
                    <span className="nav-icon">🏠</span>
                    <span className="nav-text">Overview</span>
                </NavLink>

                <NavLink
                    to="/leaderboard"
                    className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
                    onClick={() => setIsMobileMenuOpen(false)}
                >
                    <span className="nav-icon">👥</span>
                    <span className="nav-text">View Leaderboard</span>
                </NavLink>

                <NavLink
                    to="/settings"
                    className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
                    onClick={() => setIsMobileMenuOpen(false)}
                >
                    <span className="nav-icon">⚙️</span>
                    <span className="nav-text">Settings</span>
                </NavLink>

                <button className="nav-item logout-btn" onClick={handleLogout}>
                    <span className="nav-icon">🚪</span>
                    <span className="nav-text">Logout</span>
                </button>
            </div>
        </nav>
    );
}

export default Navbar;