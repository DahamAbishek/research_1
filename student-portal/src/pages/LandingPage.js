import React from 'react';
import { Link } from 'react-router-dom';
import './LandingPage.css';

function LandingPage() {
    return (
        <div className="landing-page">
            {/* Header */}
            <header className="landing-header">
                <div className="header-container">
                    <div className="logo">
                        <img src="/mets-logo.png" alt="METS" className="logo-img" />
                        <span className="logo-text">METS</span>
                    </div>
                    <nav className="nav-links">
                        <a href="#about" className="nav-link">About</a>
                        <Link to="/login" className="nav-link">Login</Link>
                        <Link to="/register" className="btn btn-orange">Sign Up</Link>
                    </nav>
                </div>
            </header>

            {/* Hero Section */}
            <section className="hero-section">
                <div className="hero-content">
                    <h1 className="hero-title">METS</h1>
                    <p className="hero-subtitle">Interactive Learning that Adapts to Your Pace</p>
                </div>
                <div className="hero-illustration">
                    <div className="illustration-container">
                        <div className="person-illustration">
                            <img src="/student-illustration.png" alt="Student" onError={(e) => {
                                e.target.style.display = 'none';
                            }} />
                        </div>
                        <div className="quiz-mockup">
                            <div className="mockup-screen">
                                <div className="mockup-header">
                                    <span className="mockup-q">Q</span>
                                    <button className="mockup-btn start">Start Learning</button>
                                </div>
                                <div className="mockup-options">
                                    <div className="mockup-option a">A</div>
                                    <div className="mockup-option b">B ↺</div>
                                    <div className="mockup-option c"></div>
                                    <div className="mockup-option d">D</div>
                                </div>
                            </div>
                        </div>
                        <div className="chart-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M3 3v18h18" />
                                <path d="M18 9l-5 5-4-4-3 3" />
                            </svg>
                        </div>
                    </div>
                </div>
            </section>

            {/* About Section */}
            <section id="about" className="about-section">
                <div className="about-container">
                    <div className="about-illustration">
                        <div className="quiz-bubbles">
                            <div className="bubble bubble-q">Q</div>
                            <div className="bubble bubble-u">U</div>
                            <div className="bubble bubble-i">I</div>
                            <div className="bubble bubble-z">Z</div>
                        </div>
                    </div>
                    <div className="about-content">
                        <h2>About Us</h2>
                        <p>
                            Welcome to METS - your adaptive STEM learning platform. We create
                            interactive educational experiences that nurture and develop your
                            knowledge in Science, Technology, Engineering, and Mathematics.
                        </p>
                        <p>
                            Our platform adapts to your learning pace, offering personalized
                            quizzes and challenges that help you grow. Whether you're a beginner
                            or advanced learner, METS adjusts to provide the perfect level of
                            challenge for optimal learning.
                        </p>
                    </div>
                </div>
            </section>

            {/* Footer */}
            <footer className="landing-footer">
                <p>&copy; 2024 METS Learning Platform. All rights reserved.</p>
            </footer>
        </div>
    );
}

export default LandingPage;