import Link from 'next/link';
import { Calendar, Clock, Eye, ArrowUpRight } from 'lucide-react';
import type { Post } from '@/lib/api';
import { formatDate } from '@/lib/api';

interface BlogCardProps {
  post: Post;
  index?: number;
}

const tagColors: Record<string, string> = {
  AI: 'bg-violet-100 text-violet-700 dark:bg-violet-900/30 dark:text-violet-300',
  Blogging: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300',
  Technology: 'bg-cyan-100 text-cyan-700 dark:bg-cyan-900/30 dark:text-cyan-300',
  'AI Agents': 'bg-indigo-100 text-indigo-700 dark:bg-indigo-900/30 dark:text-indigo-300',
  'Content Creation': 'bg-pink-100 text-pink-700 dark:bg-pink-900/30 dark:text-pink-300',
  Automation: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300',
  SEO: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300',
  'Content Marketing': 'bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300',
  Future: 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-300',
  Architecture: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300',
  Engineering: 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-300',
  'Content Strategy': 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-300',
  Marketing: 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-300',
};

function getTagColor(tag: string): string {
  return tagColors[tag] || 'bg-secondary text-secondary-foreground';
}

export default function BlogCard({ post, index = 0 }: BlogCardProps) {
  const animationDelay = `${(index % 6) * 100}ms`;

  return (
    <Link
      href={`/posts/${post.slug}`}
      className="group block"
      style={{ animationDelay }}
    >
      <article className="card-custom overflow-hidden hover:shadow-lg hover:shadow-primary/5 hover:border-primary/20 transition-all duration-300 h-full flex flex-col">
        {/* Cover Image */}
        {post.coverImage ? (
          <div className="relative aspect-[16/9] overflow-hidden">
            <img
              src={post.coverImage}
              alt={post.title}
              className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
              loading="lazy"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent" />
          </div>
        ) : (
          <div className="aspect-[16/9] bg-gradient-to-br from-primary/5 to-purple-500/5 flex items-center justify-center">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-primary to-purple-500 flex items-center justify-center shadow-lg shadow-primary/20">
              <span className="text-white font-bold text-2xl">B</span>
            </div>
          </div>
        )}

        <div className="p-5 flex-1 flex flex-col">
          {/* Tags */}
          <div className="flex flex-wrap gap-1.5 mb-3">
            {post.tags.slice(0, 3).map((tag) => (
              <span
                key={tag}
                className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${getTagColor(tag)}`}
              >
                {tag}
              </span>
            ))}
          </div>

          {/* Title */}
          <h3 className="text-lg font-semibold leading-snug mb-2 group-hover:text-primary transition-colors duration-200">
            {post.title}
          </h3>

          {/* Excerpt */}
          <p className="text-sm text-muted-foreground leading-relaxed mb-4 line-clamp-2 flex-1">
            {post.excerpt}
          </p>

          {/* Meta */}
          <div className="flex items-center justify-between pt-3 border-t border-border/50">
            <div className="flex items-center gap-2">
              <div className="w-7 h-7 rounded-full bg-gradient-to-br from-primary to-purple-500 flex items-center justify-center text-white text-[10px] font-bold flex-shrink-0">
                {post.author.name.charAt(0)}
              </div>
              <span className="text-xs font-medium text-foreground/80">
                {post.author.name}
              </span>
            </div>

            <div className="flex items-center gap-3 text-xs text-muted-foreground">
              <span className="flex items-center gap-1">
                <Calendar className="w-3 h-3" />
                {formatDate(post.publishedAt)}
              </span>
              <span className="flex items-center gap-1">
                <Clock className="w-3 h-3" />
                {post.readingTime} min
              </span>
            </div>
          </div>
        </div>
      </article>
    </Link>
  );
}
