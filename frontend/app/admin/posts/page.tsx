import Link from 'next/link';
import { Plus, FileText, Eye, Edit, Trash2, MoreHorizontal, Calendar, Clock, Search } from 'lucide-react';
import { getPosts, formatDate } from '@/lib/api';

export const dynamic = 'force-dynamic';

export default async function AdminPostsPage() {
  const posts = await getPosts();

  return (
    <div className="min-h-screen bg-muted/30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8">
          <div>
            <h1 className="text-2xl md:text-3xl font-bold tracking-tight">Posts</h1>
            <p className="text-muted-foreground mt-1">
              Manage your blog posts and drafts.
            </p>
          </div>
          <Link
            href="/admin/posts/new"
            className="btn-primary btn-md gap-2 w-full sm:w-auto inline-flex"
          >
            <Plus className="w-4 h-4" />
            New Post
          </Link>
        </div>

        {/* Filters */}
        <div className="card-custom p-4 mb-6">
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <input
                type="text"
                placeholder="Search posts..."
                className="input pl-9"
              />
            </div>
            <select className="input w-full sm:w-40">
              <option value="">All Status</option>
              <option value="published">Published</option>
              <option value="draft">Draft</option>
            </select>
            <select className="input w-full sm:w-40">
              <option value="">Sort by</option>
              <option value="newest">Newest</option>
              <option value="oldest">Oldest</option>
              <option value="views">Most Views</option>
            </select>
          </div>
        </div>

        {/* Posts List */}
        <div className="space-y-3">
          {posts.length === 0 ? (
            <div className="text-center py-20">
              <div className="w-16 h-16 rounded-2xl bg-muted flex items-center justify-center mx-auto mb-4">
                <FileText className="w-8 h-8 text-muted-foreground" />
              </div>
              <h3 className="text-lg font-semibold mb-2">No posts yet</h3>
              <p className="text-muted-foreground text-sm mb-6">
                Get started by creating your first blog post.
              </p>
              <Link href="/admin/posts/new" className="btn-primary btn-md">
                Create First Post
              </Link>
            </div>
          ) : (
            posts.map((post) => (
              <div
                key={post.id}
                className="card-custom p-4 hover:shadow-md transition-shadow duration-200"
              >
                <div className="flex items-start gap-4">
                  {/* Cover thumbnail */}
                  <div className="hidden sm:block w-20 h-20 rounded-lg overflow-hidden flex-shrink-0 bg-muted">
                    {post.coverImage ? (
                      <img
                        src={post.coverImage}
                        alt={post.title}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <div className="w-full h-full bg-gradient-to-br from-primary/10 to-purple-500/10 flex items-center justify-center">
                        <FileText className="w-6 h-6 text-muted-foreground" />
                      </div>
                    )}
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span
                            className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${
                              post.published
                                ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300'
                                : 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300'
                            }`}
                          >
                            {post.published ? 'Published' : 'Draft'}
                          </span>
                          <span className="text-xs text-muted-foreground">
                            {post.readingTime} min read
                          </span>
                        </div>
                        <h3 className="font-semibold truncate">{post.title}</h3>
                        <p className="text-sm text-muted-foreground line-clamp-1 mt-0.5">
                          {post.excerpt}
                        </p>
                      </div>
                    </div>

                    {/* Tags and meta */}
                    <div className="flex items-center gap-4 mt-3">
                      <div className="flex flex-wrap gap-1.5">
                        {post.tags.map((tag) => (
                          <span
                            key={tag}
                            className="inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium bg-secondary text-secondary-foreground"
                          >
                            {tag}
                          </span>
                        ))}
                      </div>
                    </div>

                    {/* Bottom row */}
                    <div className="flex items-center justify-between mt-3 pt-3 border-t border-border/50">
                      <div className="flex items-center gap-3 text-xs text-muted-foreground">
                        <span className="flex items-center gap-1">
                          <Calendar className="w-3 h-3" />
                          {formatDate(post.createdAt)}
                        </span>
                        <span className="flex items-center gap-1">
                          <Eye className="w-3 h-3" />
                          {post.viewCount.toLocaleString()} views
                        </span>
                      </div>

                      <div className="flex items-center gap-1">
                        <Link
                          href={`/posts/${post.slug}`}
                          className="btn-ghost btn-sm rounded-lg"
                        >
                          <Eye className="w-3.5 h-3.5" />
                        </Link>
                        <button className="btn-ghost btn-sm rounded-lg">
                          <Edit className="w-3.5 h-3.5" />
                        </button>
                        <button className="btn-ghost btn-sm rounded-lg text-destructive hover:text-destructive">
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
