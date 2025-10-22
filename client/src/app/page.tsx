'use client';

import { useEffect, useState } from 'react';
import {
  Coffee,
  Star,
  Check,
  Archive,
  RefreshCw,
  TrendingUp,
} from 'lucide-react';
import { articlesApi, Article, Stats } from '@/lib/api';
import ArticleCard from '@/components/ArticleCard';
import StatsBar from '@/components/StatsBar';

export default function Home() {
  const [articles, setArticles] = useState<Article[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<'all' | 'unread' | 'favorited'>('all');
  const [crawling, setCrawling] = useState(false);

  const loadArticles = async () => {
    try {
      setLoading(true);
      const params = {
        limit: 50,
        unread_only: filter === 'unread',
        favorited_only: filter === 'favorited',
      };
      const data = await articlesApi.getArticles(params);
      setArticles(data.articles);
    } catch (error) {
      console.error('Failed to load articles:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      const data = await articlesApi.getStats();
      setStats(data);
    } catch (error) {
      console.error('Failed to load stats:', error);
    }
  };

  useEffect(() => {
    loadArticles();
    loadStats();
  }, [filter]);

  const handleArticleUpdate = async (id: number, updates: any) => {
    try {
      await articlesApi.updateArticle(id, updates);
      await loadArticles();
      await loadStats();
    } catch (error) {
      console.error('Failed to update article:', error);
    }
  };

  const handleTriggerCrawl = async () => {
    if (crawling) return;

    try {
      setCrawling(true);
      await articlesApi.triggerCrawl();
      alert('Crawler started! This may take a few minutes.');
      // Reload after a delay
      setTimeout(() => {
        loadArticles();
        loadStats();
        setCrawling(false);
      }, 5000);
    } catch (error) {
      console.error('Failed to trigger crawl:', error);
      alert('Failed to start crawler');
      setCrawling(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-gray-50 to-white dark:from-gray-900 dark:to-gray-800">
      {/* Header */}
      <header className="sticky top-0 z-50 bg-white/80 dark:bg-gray-900/80 backdrop-blur-sm border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-5xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Coffee className="w-8 h-8 text-matcha-600 dark:text-matcha-400" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
                  Morning Matcha
                </h1>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Your AI-curated reading feed
                </p>
              </div>
            </div>

            <button
              onClick={handleTriggerCrawl}
              disabled={crawling}
              className="flex items-center gap-2 px-4 py-2 bg-matcha-600 hover:bg-matcha-700 text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <RefreshCw
                className={`w-4 h-4 ${crawling ? 'animate-spin' : ''}`}
              />
              {crawling ? 'Crawling...' : 'Refresh Feed'}
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-5xl mx-auto px-4 py-8">
        {/* Stats */}
        {stats && <StatsBar stats={stats} />}

        {/* Filters */}
        <div className="flex gap-2 mb-6">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              filter === 'all'
                ? 'bg-matcha-600 text-white'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
            }`}
          >
            <TrendingUp className="w-4 h-4 inline mr-2" />
            All Articles
          </button>
          <button
            onClick={() => setFilter('unread')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              filter === 'unread'
                ? 'bg-matcha-600 text-white'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
            }`}
          >
            <Check className="w-4 h-4 inline mr-2" />
            Unread
          </button>
          <button
            onClick={() => setFilter('favorited')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              filter === 'favorited'
                ? 'bg-matcha-600 text-white'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
            }`}
          >
            <Star className="w-4 h-4 inline mr-2" />
            Favorites
          </button>
        </div>

        {/* Articles */}
        {loading ? (
          <div className="text-center py-12">
            <RefreshCw className="w-8 h-8 animate-spin text-matcha-600 mx-auto mb-4" />
            <p className="text-gray-600 dark:text-gray-400">
              Loading your feed...
            </p>
          </div>
        ) : articles.length === 0 ? (
          <div className="text-center py-12">
            <Coffee className="w-16 h-16 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
            <p className="text-gray-600 dark:text-gray-400 mb-2">
              No articles yet!
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-500">
              Click "Refresh Feed" to crawl some content.
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {articles.map((article) => (
              <ArticleCard
                key={article.id}
                article={article}
                onUpdate={handleArticleUpdate}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
