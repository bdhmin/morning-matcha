'use client';

import { TrendingUp, BookOpen, Star, Sparkles } from 'lucide-react';
import { Stats } from '@/lib/api';

interface StatsBarProps {
  stats: Stats;
}

export default function StatsBar({ stats }: StatsBarProps) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
      <StatCard
        icon={<TrendingUp className="w-5 h-5" />}
        label="Total Articles"
        value={stats.total}
        color="text-blue-600 dark:text-blue-400"
        bgColor="bg-blue-50 dark:bg-blue-900/20"
      />
      <StatCard
        icon={<BookOpen className="w-5 h-5" />}
        label="Unread"
        value={stats.unread}
        color="text-orange-600 dark:text-orange-400"
        bgColor="bg-orange-50 dark:bg-orange-900/20"
      />
      <StatCard
        icon={<Star className="w-5 h-5" />}
        label="Favorites"
        value={stats.favorited}
        color="text-yellow-600 dark:text-yellow-400"
        bgColor="bg-yellow-50 dark:bg-yellow-900/20"
      />
      <StatCard
        icon={<Sparkles className="w-5 h-5" />}
        label="Today"
        value={stats.today}
        color="text-matcha-600 dark:text-matcha-400"
        bgColor="bg-matcha-50 dark:bg-matcha-900/20"
      />
    </div>
  );
}

interface StatCardProps {
  icon: React.ReactNode;
  label: string;
  value: number;
  color: string;
  bgColor: string;
}

function StatCard({ icon, label, value, color, bgColor }: StatCardProps) {
  return (
    <div className={`${bgColor} rounded-lg p-4`}>
      <div className={`flex items-center gap-2 ${color} mb-2`}>
        {icon}
        <span className="text-sm font-medium">{label}</span>
      </div>
      <div className={`text-3xl font-bold ${color}`}>{value}</div>
    </div>
  );
}
