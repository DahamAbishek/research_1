import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000/api';

// Create axios instance
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add token to EVERY request
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        console.log('API Request:', config.method?.toUpperCase(), config.url);
        console.log('Token in localStorage:', token ? token.substring(0, 20) + '...' : 'NO TOKEN');

        if (token) {
            config.headers = config.headers || {};
            config.headers['Authorization'] = `Token ${token}`;
            console.log('Authorization header set:', config.headers['Authorization'].substring(0, 30) + '...');
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Log responses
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

// =============================================================================
// AUTHENTICATION API
// =============================================================================

export const authAPI = {
    register: async (userData) => {
        const response = await api.post('/auth/register/', userData);
        if (response.data.token) {
            console.log('Storing token after register:', response.data.token.substring(0, 20) + '...');
            localStorage.setItem('token', response.data.token);
        }
        return response;
    },
    login: async (credentials) => {
        const response = await api.post('/auth/login/', credentials);
        if (response.data.token) {
            console.log('Storing token after login:', response.data.token.substring(0, 20) + '...');
            localStorage.setItem('token', response.data.token);
        }
        return response;
    },
    logout: async () => {
        try {
            await api.post('/auth/logout/');
        } catch (e) {
            console.log('Logout error (ignored):', e);
        }
        localStorage.removeItem('token');
    },
    getCurrentUser: () => api.get('/auth/me/'),
};

// =============================================================================
// USER API
// =============================================================================

export const userAPI = {
getProgress: () => api.get('/user/progress/'),
    getProgressHistory: (days = 30) => api.get(`/user/progress-history/?days=${days}`),
    setup: (setupData) => {
        // Manually add token for this critical request
        const token = localStorage.getItem('token');
        return axios.post(`${API_BASE_URL}/user/setup/`, setupData, {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': token ? `Token ${token}` : '',
            }
        });
    },
    getProfile: () => api.get('/user/profile/'),
    updateProfile: (profileData) => api.put('/user/profile/', profileData),
    changeDifficulty: (difficultyId) => api.put('/user/difficulty/', { difficulty_id: difficultyId }),
    changeTopics: (topicIds) => api.put('/user/topics/', { topic_ids: topicIds }),
    getProgress: () => api.get('/user/progress/'),
    changePassword: (data) => api.put('/user/change-password/', data),
};

// =============================================================================
// DATA API
// =============================================================================

export const dataAPI = {
    getTopics: () => api.get('/topics/'),
    getDifficulties: () => api.get('/difficulties/'),
    getLeaderboard: () => api.get('/leaderboard/'),
};

// =============================================================================
// QUIZ API
// =============================================================================

// =============================================================================
// QUIZ API
// =============================================================================

export const quizAPI = {
    startQuiz: (topicId = null) => {
        const data = topicId ? { topic_id: topicId } : {};
        return api.post('/quiz/start/', data);
    },
    submitAnswer: (data) => {
    const payload = {
        question_id: parseInt(data.question_id),
        option_id: parseInt(data.option_id),
        time_taken_seconds: parseInt(data.time_taken) || 0,
    };
    console.log('📤 Submitting answer:', payload);
    return api.post('/quiz/submit/', payload);
},
    getNextQuestion: () => api.get('/quiz/next/'),
    changeDifficulty: (difficultyId) => api.post('/quiz/change-difficulty/', { difficulty_id: difficultyId }),
    acceptRecommendation: (recommendationType) => {
        // recommendationType is 'lower' or 'higher' (or 'downgrade'/'upgrade')
        const action = (recommendationType === 'lower' || recommendationType === 'downgrade')
            ? 'lower'
            : 'higher';
        return api.post('/quiz/accept-recommendation/', { action: action });
    },
};