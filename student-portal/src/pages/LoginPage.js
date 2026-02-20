import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { authAPI } from '../services/api';
import './AuthPages.css';

function LoginPage({ onLogin }) {
    const navigate = useNavigate();
    const [formData, setFormData] = useState({
        email: '',
        password: '',
    });
    const [showPassword, setShowPassword] = useState(false);
    const [rememberMe, setRememberMe] = useState(false);
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value,
        });
        setError('');
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            const response = await authAPI.login(formData);
            onLogin(response.data.user, response.data.needs_setup);

            if (response.data.needs_setup) {
                navigate('/setup');
            } else {
                navigate('/dashboard');
            }
        } catch (err) {
            setError(err.response?.data?.error || 'Login failed. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="auth-page">
            <div className="auth-left">
                <div className="auth-form-container">
                    <h1>Login to your Account</h1>
                    <p className="auth-subtitle">Welcome back!</p>

                    <form onSubmit={handleSubmit} className="auth-form">
                        {error && <div className="alert alert-error">{error}</div>}

                        <div className="form-group form-control-icon">
                            <span className="icon">✉️</span>
                            <input
                                type="email"
                                name="email"
                                className="form-control"
                                placeholder="Email"
                                value={formData.email}
                                onChange={handleChange}
                                required
                            />
                        </div>

                        <div className="form-group form-control-icon">
                            <span className="icon">🔑</span>
                            <input
                                type={showPassword ? 'text' : 'password'}
                                name="password"
                                className="form-control"
                                placeholder="Password"
                                value={formData.password}
                                onChange={handleChange}
                                required
                            />
                            <button
                                type="button"
                                className="password-toggle"
                                onClick={() => setShowPassword(!showPassword)}
                            >
                                {showPassword ? '🙈' : '👁️'}
                            </button>
                        </div>

                        <div className="form-options">
                            <label className="checkbox-label">
                                <input
                                    type="checkbox"
                                    checked={rememberMe}
                                    onChange={(e) => setRememberMe(e.target.checked)}
                                />
                                <span>Remember me</span>
                            </label>
                            <a href="#forgot" className="forgot-link">Forgot Password?</a>
                        </div>

                        <button
                            type="submit"
                            className="btn btn-purple btn-large btn-block"
                            disabled={loading}
                        >
                            {loading ? 'Logging in...' : 'LOG IN'}
                        </button>
                    </form>

                    <p className="auth-footer-text">
                        Don't have account? <Link to="/register">Create an account</Link>
                    </p>
                </div>
            </div>

            <div className="auth-right">
                <div className="auth-illustration">
                    <div className="devices-illustration">
                        <div className="device laptop">
                            <div className="device-screen">
                                <div className="screen-content"></div>
                            </div>
                        </div>
                        <div className="device phone">
                            <div className="device-screen">
                                <div className="screen-content"></div>
                            </div>
                        </div>
                        <div className="device tablet">
                            <div className="device-screen">
                                <div className="screen-content"></div>
                            </div>
                        </div>
                        <div className="lock-icon">🔒</div>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default LoginPage;