/**
 * API client for Morning Matcha backend
 */
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface Article {
  id: number;
  url: string;
  title: string;
  content?: string;
  summary?: string;
  source: string;
  author?: string;
  published_at?: string;
  relevance_score: number;
  key_takeaways?: string;
  topics?: string;
  is_read: boolean;
  is_favorited: boolean;
  is_archived: boolean;
  created_at: string;
  updated_at: string;
}

export interface Stats {
  total: number;
  unread: number;
  favorited: number;
  today: number;
}

export const articlesApi = {
  // Get articles with filters
  getArticles: async (params?: {
    skip?: number;
    limit?: number;
    min_score?: number;
    unread_only?: boolean;
    favorited_only?: boolean;
  }) => {
    const response = await api.get<{ articles: Article[]; count: number }>('/articles', { params });
    return response.data;
  },

  // Get single article
  getArticle: async (id: number) => {
    const response = await api.get<Article>(`/articles/${id}`);
    return response.data;
  },

  // Update article
  updateArticle: async (id: number, data: {
    is_read?: boolean;
    is_favorited?: boolean;
    is_archived?: boolean;
  }) => {
    const response = await api.patch<Article>(`/articles/${id}`, data);
    return response.data;
  },

  // Get stats
  getStats: async () => {
    const response = await api.get<Stats>('/stats');
    return response.data;
  },

  // Trigger manual crawl
  triggerCrawl: async () => {
    const response = await api.post('/crawl/trigger');
    return response.data;
  },
};

export default api;

