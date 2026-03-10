import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { authAPI } from '../services/api';
import './AuthPages.css';

function RegisterPage({ onLogin }) {
    const navigate = useNavigate();
    const [formData, setFormData] = useState({
        username: '',
        email: '',
        password: '',
        confirm_password: '',
        first_name: '',
        last_name: '',
    });
    const [acceptedTerms, setAcceptedTerms] = useState(false);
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

    if (!acceptedTerms) {
        setError('Please accept the terms and conditions');
        return;
    }

    if (formData.password !== formData.confirm_password) {
        setError('Passwords do not match');
        return;
    }

    setLoading(true);
    setError('');

    try {
        const response = await authAPI.register(formData);

        console.log('📥 Registration response:', response.data);

        // ✅ IMPORTANT: Save token to localStorage BEFORE navigating
        if (response.data.token) {
            localStorage.setItem('token', response.data.token);
            console.log('✅ Token saved to localStorage');
        } else {
            console.error('❌ No token in response!');
        }

        // Call parent callback
        onLogin(response.data.user, true);

        // Navigate to setup
        navigate('/setup');

    } catch (err) {
        const errorData = err.response?.data;
        if (errorData) {
            const firstError = Object.values(errorData)[0];
            setError(Array.isArray(firstError) ? firstError[0] : firstError);
        } else {
            setError('Registration failed. Please try again.');
        }
    } finally {
        setLoading(false);
    }
};

    return (
        <div className="auth-page">
            <div className="auth-left">
                <div className="auth-form-container">
                    <h1>Create your account</h1>
                    <p className="auth-subtitle">Unlock all Features!</p>

                    <form onSubmit={handleSubmit} className="auth-form">
                        {error && <div className="alert alert-error">{error}</div>}

                        <div className="form-group form-control-icon">
                            <span className="icon">👤</span>
                            <input
                                type="text"
                                name="username"
                                className="form-control"
                                placeholder="Username"
                                value={formData.username}
                                onChange={handleChange}
                                required
                            />
                        </div>

                        <div className="form-row">
                            <div className="form-group form-control-icon">
                                <span className="icon">👤</span>
                                <input
                                    type="text"
                                    name="first_name"
                                    className="form-control"
                                    placeholder="First Name"
                                    value={formData.first_name}
                                    onChange={handleChange}
                                    required
                                />
                            </div>
                            <div className="form-group form-control-icon">
                                <span className="icon">👤</span>
                                <input
                                    type="text"
                                    name="last_name"
                                    className="form-control"
                                    placeholder="Last Name"
                                    value={formData.last_name}
                                    onChange={handleChange}
                                    required
                                />
                            </div>
                        </div>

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
                                type="password"
                                name="password"
                                className="form-control"
                                placeholder="Password"
                                value={formData.password}
                                onChange={handleChange}
                                required
                                minLength={6}
                            />
                        </div>

                        <div className="form-group form-control-icon">
                            <span className="icon">🔗</span>
                            <input
                                type="password"
                                name="confirm_password"
                                className="form-control"
                                placeholder="Confirm password"
                                value={formData.confirm_password}
                                onChange={handleChange}
                                required
                            />
                        </div>

                        <div className="form-group">
                            <label className="checkbox-label">
                                <input
                                    type="checkbox"
                                    checked={acceptedTerms}
                                    onChange={(e) => setAcceptedTerms(e.target.checked)}
                                />
                                <span>Accept <a href="#terms" className="terms-link">terms and conditions</a></span>
                            </label>
                        </div>

                        <button
                            type="submit"
                            className="btn btn-purple btn-large btn-block"
                            disabled={loading}
                        >
                            {loading ? 'Creating Account...' : 'Sign Up'}
                        </button>
                    </form>

                    <p className="auth-footer-text">
                        You have account? <Link to="/login">Login now</Link>
                    </p>
                </div>
            </div>

            <div className="auth-right">
                <div className="auth-illustration">
                    <div className="network-illustration">
                        <div className="network-circle">
                            <div className="network-node node-1">📄</div>
                            <div className="network-node node-2">📋</div>
                            <div className="network-node node-3">📑</div>
                            <div className="network-node node-4">📝</div>
                            <div className="network-node node-5">📄</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default RegisterPage;