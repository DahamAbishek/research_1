import React, { useState, useEffect } from 'react';
import { adminAPI } from '../services/api';
import './StudentsPage.css';

function StudentsPage() {
    const [students, setStudents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [searchTerm, setSearchTerm] = useState('');
    const [selectedStudent, setSelectedStudent] = useState(null);
    const [studentDetail, setStudentDetail] = useState(null);
    const [detailLoading, setDetailLoading] = useState(false);

    useEffect(() => {
        fetchStudents();
    }, []);

    const fetchStudents = async () => {
        try {
            const response = await adminAPI.getStudents();
            setStudents(response.data);
        } catch (err) {
            setError('Failed to load students');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const viewStudentDetail = async (studentId) => {
        setSelectedStudent(studentId);
        setDetailLoading(true);
        try {
            const response = await adminAPI.getStudentDetail(studentId);
            setStudentDetail(response.data);
        } catch (err) {
            console.error('Failed to load student detail:', err);
        } finally {
            setDetailLoading(false);
        }
    };

    const closeDetail = () => {
        setSelectedStudent(null);
        setStudentDetail(null);
    };

    const getBadgeEmoji = (badge) => {
        const badges = {
            'Beginner': '🌱',
            'Learner': '📚',
            'Achiever': '⭐',
            'Scholar': '🎓',
            'Expert': '🏆',
            'Master': '👑',
        };
        return badges[badge] || '🌱';
    };

    const filteredStudents = students.filter(student =>
        student.username.toLowerCase().includes(searchTerm.toLowerCase()) ||
        student.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
        `${student.first_name} ${student.last_name}`.toLowerCase().includes(searchTerm.toLowerCase())
    );

    if (loading) {
        return (
            <div className="loading-container">
                <div className="spinner"></div>
                <p>Loading students...</p>
            </div>
        );
    }

    return (
        <div className="students-page">
            <div className="page-header">
                <h1>👥 Students</h1>
                <p>Manage and monitor student progress</p>
            </div>

            {error && <div className="alert alert-error">{error}</div>}

            {/* Search and Stats */}
            <div className="students-toolbar">
                <div className="search-box">
                    <span className="search-icon">🔍</span>
                    <input
                        type="text"
                        placeholder="Search students..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        className="search-input"
                    />
                </div>
                <div className="students-count">
                    Total: <strong>{students.length}</strong> students
                </div>
            </div>

            {/* Students Table */}
            <div className="card">
                <div className="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Student</th>
                                <th>Email</th>
                                <th>Age Group</th>
                                <th>Difficulty</th>
                                <th>Points</th>
                                <th>Badge</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {filteredStudents.length === 0 ? (
                                <tr>
                                    <td colSpan="7" className="empty-row">
                                        {searchTerm ? 'No students match your search' : 'No students registered yet'}
                                    </td>
                                </tr>
                            ) : (
                                filteredStudents.map(student => (
                                    <tr key={student.id}>
                                        <td>
                                            <div className="student-cell">
                                                <div className="student-avatar">
                                                    {student.first_name?.charAt(0) || student.username.charAt(0)}
                                                </div>
                                                <div className="student-info">
                                                    <span className="student-name">
                                                        {student.first_name} {student.last_name}
                                                    </span>
                                                    <span className="student-username">@{student.username}</span>
                                                </div>
                                            </div>
                                        </td>
                                        <td>{student.email}</td>
                                        <td>
                                            <span className="badge badge-info">{student.age_group || 'Not Set'}</span>
                                        </td>
                                        <td>{student.current_difficulty_name || 'Not Set'}</td>
                                        <td>
                                            <strong>{student.total_points}</strong>
                                        </td>
                                        <td>
                                            <span className="badge-display">
                                                {getBadgeEmoji(student.badge)} {student.badge}
                                            </span>
                                        </td>
                                        <td>
                                            <button
                                                className="btn btn-sm btn-outline"
                                                onClick={() => viewStudentDetail(student.id)}
                                            >
                                                View Details
                                            </button>
                                        </td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Student Detail Modal */}
            {selectedStudent && (
                <div className="modal-overlay" onClick={closeDetail}>
                    <div className="modal modal-lg" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h3 className="modal-title">Student Details</h3>
                            <button className="modal-close" onClick={closeDetail}>×</button>
                        </div>
                        <div className="modal-body">
                            {detailLoading ? (
                                <div className="loading-container">
                                    <div className="spinner"></div>
                                </div>
                            ) : studentDetail ? (
                                <div className="student-detail">
                                    {/* Student Info */}
                                    <div className="detail-section">
                                        <h4>Profile Information</h4>
                                        <div className="detail-grid">
                                            <div className="detail-item">
                                                <span className="detail-label">Name</span>
                                                <span className="detail-value">
                                                    {studentDetail.student.first_name} {studentDetail.student.last_name}
                                                </span>
                                            </div>
                                            <div className="detail-item">
                                                <span className="detail-label">Username</span>
                                                <span className="detail-value">@{studentDetail.student.username}</span>
                                            </div>
                                            <div className="detail-item">
                                                <span className="detail-label">Email</span>
                                                <span className="detail-value">{studentDetail.student.email}</span>
                                            </div>
                                            <div className="detail-item">
                                                <span className="detail-label">Age Group</span>
                                                <span className="detail-value">{studentDetail.student.age_group || 'Not Set'}</span>
                                            </div>
                                            <div className="detail-item">
                                                <span className="detail-label">Difficulty</span>
                                                <span className="detail-value">{studentDetail.student.current_difficulty_name}</span>
                                            </div>
                                            <div className="detail-item">
                                                <span className="detail-label">Total Points</span>
                                                <span className="detail-value highlight">{studentDetail.student.total_points}</span>
                                            </div>
                                        </div>
                                    </div>

                                    {/* Progress by Topic */}
                                    <div className="detail-section">
                                        <h4>Progress by Topic</h4>
                                        {studentDetail.progress.length === 0 ? (
                                            <p className="no-data">No progress data yet</p>
                                        ) : (
                                            <div className="progress-list">
                                                {studentDetail.progress.map((p, index) => (
                                                    <div key={index} className="progress-item">
                                                        <div className="progress-topic">{p.topic_name}</div>
                                                        <div className="progress-stats">
                                                            <span>{p.total_correct}/{p.total_questions} correct</span>
                                                            <span className="accuracy">{p.accuracy}%</span>
                                                        </div>
                                                        <div className="progress-bar-container">
                                                            <div
                                                                className="progress-bar-fill"
                                                                style={{ width: `${p.accuracy}%` }}
                                                            ></div>
                                                        </div>
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                    </div>

                                    {/* Recent Milestones */}
                                    <div className="detail-section">
                                        <h4>Recent Milestones</h4>
                                        {studentDetail.milestones.length === 0 ? (
                                            <p className="no-data">No milestones completed yet</p>
                                        ) : (
                                            <div className="milestones-list">
                                                {studentDetail.milestones.slice(0, 5).map((m, index) => {
                                                    const score = m.score_percentage ? Number(m.score_percentage) : 0;

                                                    return (
                                                        <div key={index} className="milestone-item">
                                                            <div className="milestone-info">
                                                                <span className="milestone-topic">{m.topic_name}</span>
                                                                <span className="milestone-difficulty">{m.difficulty_name}</span>
                                                            </div>
                                                            <div className="milestone-score">
                                                                <span className={`score ${score >= 80 ? 'high' : score >= 50 ? 'medium' : 'low'}`}>
                                                                    {score.toFixed(0)}%
                                                                </span>
                                                            </div>
                                                            <div className={`milestone-status status-${m.status}`}>
                                                                {m.status}
                                                            </div>
                                                        </div>
                                                    );
                                                })}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ) : (
                                <p>Failed to load student details</p>
                            )}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

export default StudentsPage;