import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add token to requests
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('admin_token');
    if (token) {
        config.headers['Authorization'] = `Token ${token}`;
    }
    return config;
});

// =============================================================================
// AUTHENTICATION API
// =============================================================================

export const authAPI = {
    login: async (credentials) => {
        const response = await api.post('/auth/login/', credentials);
        if (response.data.token) {
            localStorage.setItem('admin_token', response.data.token);
        }
        return response;
    },
    logout: async () => {
        try {
            await api.post('/auth/logout/');
        } catch (e) {
            console.log('Logout error:', e);
        }
        localStorage.removeItem('admin_token');
    },
    getCurrentUser: () => api.get('/auth/me/'),
};

// =============================================================================
// ADMIN API
// =============================================================================

export const adminAPI = {
    getDashboard: () => api.get('/admin/dashboard/'),
    getStudents: () => api.get('/admin/students/'),
    // NEW: User Detail with Comparison
    getUserDetail: (userId) => api.get(`/admin/users/${userId}/detail/`),
    getStudentDetail: (studentId) => api.get(`/admin/students/${studentId}/`),
    getQuestions: (filters = {}) => {
        const params = new URLSearchParams();
        if (filters.topic) params.append('topic', filters.topic);
        if (filters.difficulty) params.append('difficulty', filters.difficulty);
        if (filters.age_group) params.append('age_group', filters.age_group);
        return api.get(`/admin/questions/?${params.toString()}`);
    },
    createQuestion: (questionData) => api.post('/admin/questions/', questionData),
    deleteQuestion: (questionId) => api.delete(`/admin/questions/${questionId}/`),
    getSettings: () => api.get('/admin/settings/'),
    updateSettings: (settings) => api.put('/admin/settings/', settings),
};

// =============================================================================
// DATA API
// =============================================================================

export const dataAPI = {
    getTopics: () => api.get('/topics/'),
    getDifficulties: () => api.get('/difficulties/'),
};

export default api;