import React from 'react';
import { Link } from 'react-router-dom';
// 1. IMPORT the logo here
import logoAsset from '../assets/logo.png';
import './LandingPage.css';

function LandingPage() {
    return (
        <div className="landing-page">

            {/* Header */}
            <header className="landing-header">
                <div className="header-container">
                    <div className="logo">

                        <img src={logoAsset} alt="METS" className="logo-img" />

                        <span className="logo-text">METS</span>
                    </div>
                    <nav className="nav-links">
                        <Link to="/about" className="nav-link">About</Link>
                        <Link to="/login" className="nav-link">Login</Link>
                        <Link to="/register" className="btn btn-orange">Sign Up</Link>
                    </nav>
                </div>
            </header>




            <section className="hero-section">

            </section>

            {/* About Section */}


            {/* Footer */}
            <footer className="landing-footer">
                <p>&copy; 2024 METS Learning Platform. All rights reserved.</p>
            </footer>
        </div>
    );
}

export default LandingPage;