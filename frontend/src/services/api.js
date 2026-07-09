import axios from 'axios';

// Get backend API URL from env or default to 127.0.0.1:8000
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const interactionApi = {
  getAll: (params) => api.get('/interaction', { params }),
  getById: (id) => api.get(`/interaction/${id}`),
  create: (data) => api.post('/interaction', data),
  update: (id, data) => api.put(`/interaction/${id}`, data),
  delete: (id) => api.delete(`/interaction/${id}`),
};

export const chatApi = {
  sendMessage: (message, history) => api.post('/chat', { message, history }),
};

export const analyticsApi = {
  getSummary: (hcpName) => api.post('/summary', { hcp_name: hcpName }),
  getFollowup: (hcpName) => api.post('/followup', { hcp_name: hcpName }),
  getHistory: (hcpName) => api.get(`/history/${hcpName}`),
};

export default api;
