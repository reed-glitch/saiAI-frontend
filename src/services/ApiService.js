import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

class ApiService {
  constructor() {
    this.client = axios.create({
        baseURL: API_BASE_URL,
        timeout: 30000,
        headers: {
            'Content-Type': 'application/json',
        }
      });
  }
  
  // Authentication
  async login(email, password) {
    const response = await this.client.post('/auth/login', {
      username: email,
      password: password
    });
    return response.data;
  }
  
  async register(userData) {
    const response = await this.client.post('/auth/register', userData);
    return response.data;
  }
  
  // Videos
  async uploadVideo(file, userId) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('user_id', userId);
    
    const response = await this.client.post('/videos/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      }
    });
    return response.data;
  }
  
  async getVideos(userId, skip = 0, limit = 100) {
    const response = await this.client.get(`/videos/?skip=${skip}&limit=${limit}&user_id=${userId}`);
    return response.data;
  }
  
  // Search
  async search(query, userId, limit = 20) {
    const response = await this.client.get(`/search/?q=${query}&limit=${limit}&user_id=${userId}`);
    return response.data;
  }
  
  // AI Search (Standalone - no database dependency)
  async aiSearch(file, userId, topK = 10) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('top_k', topK);
    
    const response = await this.client.post('/ai/simple-ai-search', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      }
    });
    return response.data;
  }
  
  // Performance
  async getMetrics() {
    const response = await this.client.get('/performance/metrics');
    return response.data;
  }
  
  async getHealth() {
    const response = await this.client.get('/health');
    return response.data;
  }
}

export default ApiService;
