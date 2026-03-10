import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000/api';

// Create axios instance
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add auth token to requests
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        console.log('API Request:', config.method.toUpperCase(), config.url);
        console.log('Token in localStorage:', token ? token.substring(0, 20) + '...' : 'None');

        if (token) {
            config.headers.Authorization = `Token ${token}`;
            console.log('Authorization header set:', `Token ${token.substring(0, 20)}...`);
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Handle responses
api.interceptors.response.use(
    (response) => {
        console.log('API Response:', response.status, response.config.url);
        return response;
    },
    (error) => {
        console.error('API Error:', error.response?.status, error.config?.url, error.response?.data);
        return Promise.reject(error);
    }
);

// Auth API
export const authAPI = {
    login: (credentials) => api.post('/auth/login/', credentials),
    register: (userData) => api.post('/auth/register/', userData),
    logout: () => api.post('/auth/logout/'),
    getCurrentUser: () => api.get('/auth/me/'),
};

// User API
export const userAPI = {
    getProfile: () => api.get('/user/profile/'),
    updateProfile: (data) => api.put('/user/profile/', data),
    getProgress: () => api.get('/user/progress/'),
    getProgressHistory: (days = 30) => api.get(`/user/progress-history/?days=${days}`),
    changeDifficulty: (difficultyId) => api.put('/user/difficulty/', { difficulty_id: difficultyId }),
    changeTopics: (topicIds) => api.put('/user/topics/', { topic_ids: topicIds }),
    changePassword: (data) => api.put('/user/change-password/', data),

    setup: (data) =>api.post('/user/setup/', data),

    // Streak
    getStreak: () => api.get('/user/streak/'),

    // Study Goals
    getGoals: () => api.get('/user/goals/'),
    createGoal: (data) => api.post('/user/goals/', data),
    updateGoal: (data) => api.put('/user/goals/', data),
    deleteGoal: (goalId) => api.delete(`/user/goals/${goalId}/`),
};

// Quiz API
export const quizAPI = {
    startQuiz: (topicId) => {
        const payload = topicId ? { topic_id: topicId } : {};
        return api.post('/quiz/start/', payload);
    },
    getNextQuestion: () => api.get('/quiz/next/'),
    submitAnswer: (data) => {
        const payload = {
            question_id: parseInt(data.question_id),
            option_id: parseInt(data.option_id),
            time_taken_seconds: parseInt(data.time_taken) || 0,
        };
        console.log('📤 Submitting answer:', payload);
        return api.post('/quiz/submit/', payload);
    },
    changeDifficulty: (difficultyId) => api.post('/quiz/change-difficulty/', { difficulty_id: difficultyId }),
    acceptRecommendation: (action) => api.post('/quiz/accept-recommendation/', { action: action }),
};

// Data API
export const dataAPI = {
    getTopics: () => api.get('/topics/'),
    getDifficulties: () => api.get('/difficulties/'),
    getLeaderboard: () => api.get('/leaderboard/'),
};

// Admin API
export const adminAPI = {
    getUsers: () => api.get('/admin/users/'),
    getUserDetail: (userId) => api.get(`/admin/users/${userId}/detail/`),
    getSettings: () => api.get('/admin/settings/'),
    updateSettings: (data) => api.put('/admin/settings/', data),
    getQuestions: () => api.get('/admin/questions/'),
    createQuestion: (data) => api.post('/admin/questions/', data),
    updateQuestion: (id, data) => api.put(`/admin/questions/${id}/`, data),
    deleteQuestion: (id) => api.delete(`/admin/questions/${id}/`),
};

export default api;