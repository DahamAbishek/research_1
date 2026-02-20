import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { quizAPI } from '../services/api';
import './QuizPage.css';

function QuizPage({ user }) {
    const navigate = useNavigate();
    const [quizState, setQuizState] = useState('idle');
    const [currentQuestion, setCurrentQuestion] = useState(null);
    const [selectedOption, setSelectedOption] = useState(null);
    const [questionNumber, setQuestionNumber] = useState(0);
    const [milestoneSize, setMilestoneSize] = useState(10);
    const [earnedPoints, setEarnedPoints] = useState(0);
    const [correctAnswer, setCorrectAnswer] = useState(null);
    const [recommendation, setRecommendation] = useState(null);
    const [milestoneComplete, setMilestoneComplete] = useState(false);
    const [milestoneScore, setMilestoneScore] = useState(null);
    const [error, setError] = useState('');

    // Timer states - counts UP from 0
    const [timer, setTimer] = useState(0);
    const timerRef = useRef(null);

    // Timer count UP effect
    useEffect(() => {
        if (quizState === 'question') {
            // Start counting up from 0
            timerRef.current = setInterval(() => {
                setTimer(prev => prev + 1);
            }, 1000);
        }

        return () => {
            if (timerRef.current) {
                clearInterval(timerRef.current);
            }
        };
    }, [quizState, currentQuestion]);

    // Format timer display (mm:ss)
    const formatTime = (seconds) => {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    };

    const startQuiz = async () => {
        setQuizState('loading');
        setError('');
        setQuestionNumber(0);
        setMilestoneComplete(false);
        setRecommendation(null);

        try {
            const response = await quizAPI.startQuiz();
            console.log('📥 Start Quiz Response:', response.data);

            if (response.data.question) {
                const milestone = response.data.milestone;
                const newSize = milestone?.target_questions || milestone?.questions_required || 10;

                console.log('📊 Milestone size:', newSize);
                setMilestoneSize(parseInt(newSize, 10));
                setCurrentQuestion(response.data.question);
                setQuestionNumber(1);
                setSelectedOption(null);
                setTimer(0); // Reset timer to 0

                setTimeout(() => {
                    setQuizState('question');
                }, 50);
            } else {
                setError(response.data.message || 'No questions available');
                setQuizState('idle');
            }
        } catch (err) {
            console.error('Start quiz error:', err);
            setError('Failed to start quiz. Please try again.');
            setQuizState('idle');
        }
    };

    const handleOptionSelect = (optionId) => {
        if (quizState !== 'question') return;
        setSelectedOption(optionId);
    };

    const handleSubmit = () => {
        if (!selectedOption) return;
        submitAnswer(selectedOption);
    };

    const submitAnswer = async (optionId) => {
        if (!optionId) return;

        // Stop timer and capture time taken
        if (timerRef.current) {
            clearInterval(timerRef.current);
        }

        const timeTaken = timer; // Time elapsed in seconds
        console.log(`⏱️ Time taken for this question: ${timeTaken} seconds`);

        setQuizState('loading');

        try {
            const payload = {
                question_id: currentQuestion.id,
                option_id: optionId,
                time_taken: timeTaken, // Send actual time taken
            };

            console.log('📤 Submitting:', payload);

            const response = await quizAPI.submitAnswer(payload);
            console.log('📥 Submit Response:', response.data);

            const result = response.data;
            setEarnedPoints(result.points_earned || 0);

            let correctOpt = null;
            if (result.correct_option_id) {
                correctOpt = currentQuestion.options.find(opt => opt.id === result.correct_option_id);
            }
            if (!correctOpt && result.correct_option_text) {
                correctOpt = currentQuestion.options.find(opt => opt.option_text === result.correct_option_text);
            }
            if (!correctOpt) {
                correctOpt = currentQuestion.options.find(opt => opt.is_correct);
            }

            setCorrectAnswer(correctOpt);

            if (result.milestone_complete) {
                setMilestoneComplete(true);
                setMilestoneScore(result.milestone_score);

                if (result.recommendation) {
                    if (typeof result.recommendation === 'string') {
                        setRecommendation({
                            type: result.recommendation === 'lower' ? 'downgrade' : 'upgrade',
                            suggested_difficulty_id: result.suggested_difficulty_id || null
                        });
                    } else {
                        setRecommendation(result.recommendation);
                    }
                }
            } else {
                setMilestoneComplete(false);
                setRecommendation(null);
            }

            if (result.milestone?.target_questions) {
                setMilestoneSize(result.milestone.target_questions);
            }

            if (result.is_correct) {
                setQuizState('correct');
            } else {
                setQuizState('wrong');
            }
        } catch (err) {
            console.error('❌ Submit error:', err);
            setError('Failed to submit answer');
            setQuizState('question');
        }
    };

    const handleNext = async () => {
        if (milestoneComplete) {
            navigate('/dashboard');
            return;
        }

        setQuizState('loading');
        setSelectedOption(null);
        setCorrectAnswer(null);

        try {
            const response = await quizAPI.getNextQuestion();
            console.log('📥 Next Question Response:', response.data);

            if (response.data.question) {
                setCurrentQuestion(response.data.question);
                setQuestionNumber(prev => prev + 1);
                setTimer(0); // Reset timer to 0 for next question
                setQuizState('question');
            } else {
                navigate('/dashboard');
            }
        } catch (err) {
            console.error('Failed to get next question:', err);
            navigate('/dashboard');
        }
    };

    const handleBackToHome = () => {
        if (timerRef.current) {
            clearInterval(timerRef.current);
        }
        navigate('/dashboard');
    };

    const handleDifficultyChange = async () => {
        if (!recommendation) return;

        const actionText = recommendation.type === 'downgrade' || recommendation.type === 'lower'
            ? 'lower'
            : 'increase';

        const confirmed = window.confirm(
            `Are you sure you want to ${actionText} your difficulty level?\n\nThis will adjust the questions to better match your skill level.`
        );

        if (!confirmed) return;

        try {
            await quizAPI.acceptRecommendation(recommendation.type);
            alert('Difficulty level updated successfully!');
            navigate('/dashboard');
        } catch (err) {
            console.error('Failed to change difficulty:', err);
            alert('Failed to change difficulty. Please try again.');
        }
    };

    // Render idle state
    if (quizState === 'idle') {
        return (
            <div className="quiz-page">
                <div className="quiz-idle">
                    <h1>Ready to Start?</h1>
                    {error && <div className="quiz-error">{error}</div>}
                    <button className="btn btn-yellow btn-large" onClick={startQuiz}>
                        START QUIZ
                    </button>
                    <button className="btn btn-gray" onClick={handleBackToHome}>
                        Back to Dashboard
                    </button>
                </div>
            </div>
        );
    }

    // Render loading state
    if (quizState === 'loading') {
        return (
            <div className="quiz-page loading-page">
                <div className="quiz-loading">
                    <div className="spinner"></div>
                    <p>Loading...</p>
                </div>
            </div>
        );
    }

    // Render question state
    if (quizState === 'question') {
        return (
            <div className="quiz-page">
                <div className="quiz-container">
                    <div className="quiz-header">
                        <div className="quiz-logo">
                            <img src="/mets-logo.png" alt="METS" onError={(e) => { e.target.style.display = 'none'; }} />
                            <span>METS</span>
                        </div>
                    </div>

                    <div className="progress-indicator">
                        {[...Array(milestoneSize)].map((_, index) => (
                            <React.Fragment key={index}>
                                <div className={`progress-dot ${index + 1 <= questionNumber ? 'active' : ''} ${index + 1 === questionNumber ? 'current' : ''}`}>
                                    {index + 1}
                                </div>
                                {index < milestoneSize - 1 && <div className="progress-line"></div>}
                            </React.Fragment>
                        ))}
                    </div>

                    <div className="question-card">
                        <p className="question-text">{currentQuestion?.question_text}</p>
                    </div>

                    <div className="options-grid">
                        {currentQuestion?.options?.map((option) => (
                            <div
                                key={option.id}
                                className={`option-card ${selectedOption === option.id ? 'selected' : ''}`}
                                onClick={() => handleOptionSelect(option.id)}
                            >
                                <span className="option-label">{option.option_label}.</span>
                                <span className="option-text">{option.option_text}</span>
                            </div>
                        ))}
                    </div>

                    <div className="quiz-actions">
                        <button className="btn btn-gray" onClick={handleBackToHome}>
                            ◄ Back to Home
                        </button>

                        <div className="timer">
                            <span className="timer-icon">⏱️</span>
                            <span className="timer-value">{formatTime(timer)}</span>
                        </div>

                        <button
                            className="btn btn-yellow"
                            onClick={handleSubmit}
                            disabled={!selectedOption}
                        >
                            Submit ►
                        </button>
                    </div>
                </div>
            </div>
        );
    }

    // Render correct answer state
    if (quizState === 'correct') {
        return (
            <div className="quiz-page">
                <div className="side-decoration left"></div>
                <div className="side-decoration right"></div>

                <div className="quiz-container result-container">
                    <div className="quiz-header">
                        <div className="quiz-logo">
                            <img src="/mets-logo.png" alt="METS" onError={(e) => { e.target.style.display = 'none'; }} />
                            <span>METS</span>
                        </div>
                    </div>

                    <h1 className="result-title correct">Nice, Your Answer is correct!</h1>

                    <div className="result-display">
                        <div className="score-circle">
                            <span className="score-label">Your score</span>
                            <span className="score-value">{earnedPoints}</span>
                        </div>

                        <div className="result-decorations">
                            <span className="deco deco-cloud-pink">☁️</span>
                            <span className="deco deco-cloud-blue">☁️</span>
                            <span className="deco deco-circle-1"></span>
                            <span className="deco deco-circle-2"></span>
                        </div>
                    </div>

                    {milestoneComplete && recommendation && (recommendation.type === 'upgrade' || recommendation.type === 'higher') && (
                        <div className="recommendation-banner upgrade" onClick={handleDifficultyChange}>
                            <p>Are these Questions Too Easy?</p>
                            <p>Would You Like To Increase The Difficulty Level?</p>
                            <span className="banner-arrow">►</span>
                        </div>
                    )}

                    {milestoneComplete && !recommendation && (
                        <div className="milestone-complete-message">
                            <p>🎉 Milestone Complete!</p>
                            <p>Score: {milestoneScore}%</p>
                        </div>
                    )}

                    <div className="quiz-actions">
                        <button className="btn btn-gray" onClick={handleBackToHome}>
                            ◄ Back to Home
                        </button>
                        <button className="btn btn-yellow" onClick={handleNext}>
                            {milestoneComplete ? 'Finish' : 'Next'} ►
                        </button>
                    </div>
                </div>
            </div>
        );
    }

    // Render wrong answer state
    if (quizState === 'wrong') {
        return (
            <div className="quiz-page">
                <div className="side-decoration left"></div>
                <div className="side-decoration right"></div>

                <div className="quiz-container result-container">
                    <div className="quiz-header">
                        <div className="quiz-logo">
                            <img src="/mets-logo.png" alt="METS" onError={(e) => { e.target.style.display = 'none'; }} />
                            <span>METS</span>
                        </div>
                    </div>

                    <div className="wrong-icon">✕</div>
                    <h1 className="result-title wrong">OOPS, That went wrong</h1>

                    <div className="correct-answer-display">
                        <div className="correct-label">◄ Correct answer is</div>
                        <div className="correct-answer-card">
                            {correctAnswer ? (
                                <>
                                    <span className="answer-label">{correctAnswer.option_label}.</span>
                                    <span className="answer-text">{correctAnswer.option_text}</span>
                                </>
                            ) : (
                                <span className="answer-text">Answer not available</span>
                            )}
                        </div>
                    </div>

                    {milestoneComplete && recommendation && (recommendation.type === 'downgrade' || recommendation.type === 'lower') && (
                        <div className="recommendation-banner downgrade" onClick={handleDifficultyChange}>
                            <p>Are these Questions Too Challenging?</p>
                            <p>Would You Like To Lower The Difficulty Level?</p>
                            <span className="banner-arrow">►</span>
                        </div>
                    )}

                    {milestoneComplete && !recommendation && (
                        <div className="milestone-complete-message">
                            <p>🎉 Milestone Complete!</p>
                            <p>Score: {milestoneScore}%</p>
                        </div>
                    )}

                    <div className="quiz-actions">
                        <button className="btn btn-gray" onClick={handleBackToHome}>
                            ◄ Back to Home
                        </button>
                        <button className="btn btn-yellow" onClick={handleNext}>
                            {milestoneComplete ? 'Finish' : 'Next'} ►
                        </button>
                    </div>
                </div>
            </div>
        );
    }

    return null;
}

export default QuizPage;