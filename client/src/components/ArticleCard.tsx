'use client';

import { useState } from 'react';
import { Star, Check, ExternalLink, TrendingUp } from 'lucide-react';
import { Article } from '@/lib/api';
import { formatDistanceToNow } from 'date-fns';

interface ArticleCardProps {
  article: Article;
  onUpdate: (id: number, updates: any) => void;
}

export default function ArticleCard({ article, onUpdate }: ArticleCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  const handleToggleRead = () => {
    onUpdate(article.id, { is_read: !article.is_read });
  };

  const handleToggleFavorite = () => {
    onUpdate(article.id, { is_favorited: !article.is_favorited });
  };

  const keyTakeaways = article.key_takeaways
    ? JSON.parse(article.key_takeaways)
    : [];

  const topics = article.topics ? JSON.parse(article.topics) : [];

  return (
    <div
      className={`bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden transition-all hover:shadow-md ${
        article.is_read ? 'opacity-60' : ''
      }`}
    >
      <div className="p-6">
        {/* Header */}
        <div className="flex items-start justify-between gap-4 mb-3">
          <div className="flex-1">
            <a
              href={article.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-xl font-semibold text-gray-900 dark:text-white hover:text-matcha-600 dark:hover:text-matcha-400 transition-colors inline-flex items-center gap-2 group"
            >
              {article.title}
              <ExternalLink className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity" />
            </a>

            <div className="flex items-center gap-3 mt-2 text-sm text-gray-600 dark:text-gray-400">
              <span className="font-medium">{article.source}</span>
              <span>•</span>
              <span>
                {formatDistanceToNow(new Date(article.created_at), {
                  addSuffix: true,
                })}
              </span>
              <span>•</span>
              <div className="flex items-center gap-1">
                <TrendingUp className="w-4 h-4" />
                <span className="font-semibold text-matcha-600 dark:text-matcha-400">
                  {Math.round(article.relevance_score)}%
                </span>
              </div>
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-2">
            <button
              onClick={handleToggleRead}
              className={`p-2 rounded-lg transition-colors ${
                article.is_read
                  ? 'bg-matcha-100 dark:bg-matcha-900 text-matcha-700 dark:text-matcha-300'
                  : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-600'
              }`}
              title={article.is_read ? 'Mark as unread' : 'Mark as read'}
            >
              <Check className="w-5 h-5" />
            </button>
            <button
              onClick={handleToggleFavorite}
              className={`p-2 rounded-lg transition-colors ${
                article.is_favorited
                  ? 'bg-yellow-100 dark:bg-yellow-900 text-yellow-600 dark:text-yellow-300'
                  : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-600'
              }`}
              title={
                article.is_favorited
                  ? 'Remove from favorites'
                  : 'Add to favorites'
              }
            >
              <Star
                className={`w-5 h-5 ${
                  article.is_favorited ? 'fill-current' : ''
                }`}
              />
            </button>
          </div>
        </div>

        {/* Summary */}
        {article.summary && (
          <p className="text-gray-700 dark:text-gray-300 mb-4 leading-relaxed">
            {article.summary}
          </p>
        )}

        {/* Topics */}
        {topics.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-4">
            {topics.map((topic: string, idx: number) => (
              <span
                key={idx}
                className="px-3 py-1 bg-matcha-50 dark:bg-matcha-900/30 text-matcha-700 dark:text-matcha-300 rounded-full text-sm font-medium"
              >
                {topic}
              </span>
            ))}
          </div>
        )}

        {/* Key Takeaways */}
        {keyTakeaways.length > 0 && (
          <div>
            <button
              onClick={() => setIsExpanded(!isExpanded)}
              className="text-sm font-medium text-matcha-600 dark:text-matcha-400 hover:underline mb-2"
            >
              {isExpanded ? 'Hide' : 'Show'} key takeaways
            </button>

            {isExpanded && (
              <ul className="space-y-2 mt-3 pl-4">
                {keyTakeaways.map((takeaway: string, idx: number) => (
                  <li
                    key={idx}
                    className="text-sm text-gray-700 dark:text-gray-300 list-disc"
                  >
                    {takeaway}
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
