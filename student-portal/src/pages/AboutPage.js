import React from 'react';
import { useNavigate } from 'react-router-dom';
import './AboutPage.css';

function AboutPage() {
    const navigate = useNavigate();

    return (
        <div className="about-page">
            {/* Back Button */}
            <button className="back-btn" onClick={() => navigate('/')}>
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <line x1="19" y1="12" x2="5" y2="12"></line>
                    <polyline points="12 19 5 12 12 5"></polyline>
                </svg>
                Back
            </button>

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
                    <h1>About Us</h1>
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
        </div>
    );
}

export default AboutPage;