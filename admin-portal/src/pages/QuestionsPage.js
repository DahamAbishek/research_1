import React, { useState, useEffect } from 'react';
import { adminAPI, dataAPI } from '../services/api';
import './QuestionsPage.css';

function QuestionsPage() {
    const [questions, setQuestions] = useState([]);
    const [topics, setTopics] = useState([]);
    const [difficulties, setDifficulties] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [showModal, setShowModal] = useState(false);
    const [saving, setSaving] = useState(false);

    // Filters
    const [filters, setFilters] = useState({
        topic: '',
        difficulty: '',
        age_group: '',
    });

    // New Question Form
    const [newQuestion, setNewQuestion] = useState({
        question_text: '',
        topic: '',
        difficulty: '',
        age_group: '',
        options: [
            { option_label: 'A', option_text: '', is_correct: false },
            { option_label: 'B', option_text: '', is_correct: false },
            { option_label: 'C', option_text: '', is_correct: false },
            { option_label: 'D', option_text: '', is_correct: false },
        ],
    });

    useEffect(() => {
        fetchData();
    }, []);

    useEffect(() => {
        fetchQuestions();
    }, [filters]);

    const fetchData = async () => {
        try {
            const [topicsRes, difficultiesRes] = await Promise.all([
                dataAPI.getTopics(),
                dataAPI.getDifficulties(),
            ]);
            setTopics(topicsRes.data);
            setDifficulties(difficultiesRes.data);
        } catch (err) {
            console.error('Failed to load data:', err);
        }
    };

    const fetchQuestions = async () => {
        setLoading(true);
        try {
            const response = await adminAPI.getQuestions(filters);
            setQuestions(response.data);
        } catch (err) {
            setError('Failed to load questions');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const handleFilterChange = (e) => {
        setFilters({
            ...filters,
            [e.target.name]: e.target.value,
        });
    };

    const handleQuestionChange = (e) => {
        setNewQuestion({
            ...newQuestion,
            [e.target.name]: e.target.value,
        });
    };

    const handleOptionChange = (index, field, value) => {
        const updatedOptions = [...newQuestion.options];
        if (field === 'is_correct') {
            // Only one correct answer
            updatedOptions.forEach((opt, i) => {
                opt.is_correct = i === index;
            });
        } else {
            updatedOptions[index][field] = value;
        }
        setNewQuestion({ ...newQuestion, options: updatedOptions });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSaving(true);
        setError('');

        try {
            await adminAPI.createQuestion({
                question_text: newQuestion.question_text,
                topic: parseInt(newQuestion.topic),
                difficulty: parseInt(newQuestion.difficulty),
                age_group: newQuestion.age_group,
                options: newQuestion.options,
            });

            setShowModal(false);
            resetForm();
            fetchQuestions();
        } catch (err) {
            setError('Failed to create question');
            console.error(err);
        } finally {
            setSaving(false);
        }
    };

    const handleDelete = async (questionId) => {
        if (!window.confirm('Are you sure you want to delete this question?')) {
            return;
        }

        try {
            await adminAPI.deleteQuestion(questionId);
            fetchQuestions();
        } catch (err) {
            alert('Failed to delete question');
            console.error(err);
        }
    };

    const resetForm = () => {
        setNewQuestion({
            question_text: '',
            topic: '',
            difficulty: '',
            age_group: '',
            options: [
                { option_label: 'A', option_text: '', is_correct: false },
                { option_label: 'B', option_text: '', is_correct: false },
                { option_label: 'C', option_text: '', is_correct: false },
                { option_label: 'D', option_text: '', is_correct: false },
            ],
        });
    };

    const ageGroups = ['7-9', '10-12', '13-15', '16-18', '19+'];

    return (
        <div className="questions-page">
            <div className="page-header">
                <div>
                    <h1>❓ Questions</h1>
                    <p>Manage quiz questions</p>
                </div>
                <button className="btn btn-primary" onClick={() => setShowModal(true)}>
                    ➕ Add Question
                </button>
            </div>

            {error && <div className="alert alert-error">{error}</div>}

            {/* Filters */}
            <div className="filters-bar">
                <select
                    name="topic"
                    value={filters.topic}
                    onChange={handleFilterChange}
                    className="filter-select"
                >
                    <option value="">All Topics</option>
                    {topics.map(topic => (
                        <option key={topic.id} value={topic.id}>{topic.name}</option>
                    ))}
                </select>

                <select
                    name="difficulty"
                    value={filters.difficulty}
                    onChange={handleFilterChange}
                    className="filter-select"
                >
                    <option value="">All Difficulties</option>
                    {difficulties.map(diff => (
                        <option key={diff.id} value={diff.id}>{diff.name}</option>
                    ))}
                </select>

                <select
                    name="age_group"
                    value={filters.age_group}
                    onChange={handleFilterChange}
                    className="filter-select"
                >
                    <option value="">All Ages</option>
                    {ageGroups.map(age => (
                        <option key={age} value={age}>{age} years</option>
                    ))}
                </select>

                <div className="questions-count">
                    Showing: <strong>{questions.length}</strong> questions
                </div>
            </div>

            {/* Questions List */}
            <div className="questions-list">
                {loading ? (
                    <div className="loading-container">
                        <div className="spinner"></div>
                    </div>
                ) : questions.length === 0 ? (
                    <div className="card empty-card">
                        <p>No questions found. Add some questions to get started!</p>
                    </div>
                ) : (
                    questions.map(question => (
                        <div key={question.id} className="question-card">
                            <div className="question-header">
                                <div className="question-badges">
                                    <span className="badge badge-info">{question.topic_name}</span>
                                    <span className={`badge badge-${question.difficulty_name.toLowerCase()}`}>
                                        {question.difficulty_name}
                                    </span>
                                    <span className="badge badge-age">{question.age_group}</span>
                                </div>
                                <button
                                    className="btn btn-sm btn-danger"
                                    onClick={() => handleDelete(question.id)}
                                >
                                    🗑️ Delete
                                </button>
                            </div>
                            <div className="question-text">{question.question_text}</div>
                            <div className="question-options">
                                {question.options.map(option => (
                                    <div
                                        key={option.id}
                                        className={`option-item ${option.is_correct ? 'correct' : ''}`}
                                    >
                                        <span className="option-label">{option.option_label}</span>
                                        <span className="option-text">{option.option_text}</span>
                                        {option.is_correct && <span className="correct-badge">✓</span>}
                                    </div>
                                ))}
                            </div>
                        </div>
                    ))
                )}
            </div>

            {/* Add Question Modal */}
            {showModal && (
                <div className="modal-overlay" onClick={() => setShowModal(false)}>
                    <div className="modal modal-lg" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h3 className="modal-title">Add New Question</h3>
                            <button className="modal-close" onClick={() => setShowModal(false)}>×</button>
                        </div>
                        <form onSubmit={handleSubmit}>
                            <div className="modal-body">
                                <div className="form-row">
                                    <div className="form-group">
                                        <label>Topic *</label>
                                        <select
                                            name="topic"
                                            className="form-control"
                                            value={newQuestion.topic}
                                            onChange={handleQuestionChange}
                                            required
                                        >
                                            <option value="">Select Topic</option>
                                            {topics.map(topic => (
                                                <option key={topic.id} value={topic.id}>{topic.name}</option>
                                            ))}
                                        </select>
                                    </div>
                                    <div className="form-group">
                                        <label>Difficulty *</label>
                                        <select
                                            name="difficulty"
                                            className="form-control"
                                            value={newQuestion.difficulty}
                                            onChange={handleQuestionChange}
                                            required
                                        >
                                            <option value="">Select Difficulty</option>
                                            {difficulties.map(diff => (
                                                <option key={diff.id} value={diff.id}>{diff.name}</option>
                                            ))}
                                        </select>
                                    </div>
                                </div>

                                <div className="form-group">
                                    <label>Age Group *</label>
                                    <select
                                        name="age_group"
                                        className="form-control"
                                        value={newQuestion.age_group}
                                        onChange={handleQuestionChange}
                                        required
                                    >
                                        <option value="">Select Age Group</option>
                                        {ageGroups.map(age => (
                                            <option key={age} value={age}>{age} years</option>
                                        ))}
                                    </select>
                                </div>

                                <div className="form-group">
                                    <label>Question Text *</label>
                                    <textarea
                                        name="question_text"
                                        className="form-control"
                                        rows="3"
                                        placeholder="Enter your question here..."
                                        value={newQuestion.question_text}
                                        onChange={handleQuestionChange}
                                        required
                                    />
                                </div>

                                <div className="form-group">
                                    <label>Answer Options *</label>
                                    <p className="form-help">Select the correct answer</p>
                                    <div className="options-form">
                                        {newQuestion.options.map((option, index) => (
                                            <div key={index} className="option-input-row">
                                                <input
                                                    type="radio"
                                                    name="correct_answer"
                                                    checked={option.is_correct}
                                                    onChange={() => handleOptionChange(index, 'is_correct', true)}
                                                    required
                                                />
                                                <span className="option-label-input">{option.option_label}</span>
                                                <input
                                                    type="text"
                                                    className="form-control"
                                                    placeholder={`Option ${option.option_label}`}
                                                    value={option.option_text}
                                                    onChange={(e) => handleOptionChange(index, 'option_text', e.target.value)}
                                                    required
                                                />
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>
                            <div className="modal-footer">
                                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>
                                    Cancel
                                </button>
                                <button type="submit" className="btn btn-primary" disabled={saving}>
                                    {saving ? 'Saving...' : 'Add Question'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}

export default QuestionsPage;