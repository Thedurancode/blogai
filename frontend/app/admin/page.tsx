import { LayoutDashboard, FileText, Bot, TrendingUp, Eye, PenSquare, Sparkles, Users } from 'lucide-react';

export const dynamic = 'force-dynamic';

// Import types
interface DashboardStats {
  totalPosts: number;
  publishedPosts: number;
  draftPosts: number;
  totalViews: number;
  totalAgents: number;
  activeAgents: number;
  postsThisWeek: number;
  viewsToday: number;
}

const demoStats: DashboardStats = {
  totalPosts: 45,
  publishedPosts: 32,
  draftPosts: 13,
  totalViews: 28450,
  totalAgents: 5,
  activeAgents: 3,
  postsThisWeek: 7,
  viewsToday: 843,
};

function StatCard({
  title,
  value,
  icon,
  description,
  trend,
}: {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  description?: string;
  trend?: { value: string; positive: boolean };
}) {
  return (
    <div className="card-custom p-5 hover:shadow-md transition-shadow duration-200">
      <div className="flex items-start justify-between mb-3">
        <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center text-primary">
          {icon}
        </div>
        {trend && (
          <span
            className={`text-xs font-medium px-2 py-0.5 rounded-full ${
              trend.positive
                ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300'
                : 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300'
            }`}
          >
            {trend.value}
          </span>
        )}
      </div>
      <div className="text-2xl font-bold tracking-tight mb-0.5">{value}</div>
      <div className="text-sm text-muted-foreground">{title}</div>
      {description && (
        <div className="text-xs text-muted-foreground/70 mt-1">{description}</div>
      )}
    </div>
  );
}

function RecentActivity({ posts }: { posts: { title: string; status: string; date: string }[] }) {
  return (
    <div className="card-custom p-5">
      <h3 className="font-semibold mb-4">Recent Activity</h3>
      <div className="space-y-3">
        {posts.map((activity, i) => (
          <div
            key={i}
            className="flex items-center justify-between py-2 border-b border-border/50 last:border-0"
          >
            <div className="flex items-center gap-3 min-w-0">
              <div
                className={`w-2 h-2 rounded-full flex-shrink-0 ${
                  activity.status === 'published'
                    ? 'bg-emerald-500'
                    : activity.status === 'draft'
                    ? 'bg-amber-500'
                    : 'bg-primary'
                }`}
              />
              <span className="text-sm font-medium truncate">{activity.title}</span>
            </div>
            <div className="flex items-center gap-2 flex-shrink-0 ml-3">
              <span
                className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                  activity.status === 'published'
                    ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300'
                    : 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300'
                }`}
              >
                {activity.status}
              </span>
              <span className="text-xs text-muted-foreground">{activity.date}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default async function AdminDashboard() {
  const stats = demoStats;

  const recentPosts = [
    { title: 'Building an AI-Powered Blog Platform', status: 'published', date: '2 hours ago' },
    { title: 'Multi-Agent Architectures Explained', status: 'draft', date: '4 hours ago' },
    { title: 'Content Strategy in the Age of AI', status: 'draft', date: '6 hours ago' },
    { title: 'SEO Optimization with AI', status: 'published', date: '2 days ago' },
    { title: 'Autonomous Agents for Content Creation', status: 'published', date: '3 days ago' },
  ];

  return (
    <div className="min-h-screen bg-muted/30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
              <h1 className="text-2xl md:text-3xl font-bold tracking-tight">
                Dashboard
              </h1>
              <p className="text-muted-foreground mt-1">
                Welcome back! Here&apos;s what&apos;s happening with your content.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <div className="text-xs text-muted-foreground bg-muted px-3 py-1.5 rounded-lg">
                Last updated: just now
              </div>
            </div>
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <StatCard
            title="Total Posts"
            value={stats.totalPosts}
            icon={<FileText className="w-5 h-5" />}
            trend={{ value: '+12%', positive: true }}
          />
          <StatCard
            title="Published"
            value={stats.publishedPosts}
            icon={<LayoutDashboard className="w-5 h-5" />}
            description={`${stats.draftPosts} drafts remaining`}
          />
          <StatCard
            title="Total Views"
            value={stats.totalViews.toLocaleString()}
            icon={<Eye className="w-5 h-5" />}
            trend={{ value: `${stats.viewsToday} today`, positive: true }}
          />
          <StatCard
            title="Active Agents"
            value={`${stats.activeAgents}/${stats.totalAgents}`}
            icon={<Bot className="w-5 h-5" />}
            description={`${stats.postsThisWeek} posts this week`}
          />
        </div>

        {/* Additional Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <StatCard
            title="Posts This Week"
            value={stats.postsThisWeek}
            icon={<PenSquare className="w-5 h-5" />}
            trend={{ value: '+3 vs last week', positive: true }}
          />
          <StatCard
            title="Views Today"
            value={stats.viewsToday.toLocaleString()}
            icon={<TrendingUp className="w-5 h-5" />}
            trend={{ value: '+18%', positive: true }}
          />
          <StatCard
            title="Draft Posts"
            value={stats.draftPosts}
            icon={<Sparkles className="w-5 h-5" />}
            description="Ready for review"
          />
          <StatCard
            title="Total Agents"
            value={stats.totalAgents}
            icon={<Users className="w-5 h-5" />}
            description={`${stats.activeAgents} online now`}
          />
        </div>

        {/* Activity + Quick Actions */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <RecentActivity posts={recentPosts} />
          </div>

          <div>
            <div className="card-custom p-5">
              <h3 className="font-semibold mb-4">Quick Actions</h3>
              <div className="space-y-2">
                <a
                  href="/admin/posts/new"
                  className="flex items-center gap-3 px-4 py-3 rounded-lg bg-primary/10 text-primary hover:bg-primary/20 transition-colors font-medium text-sm"
                >
                  <PenSquare className="w-4 h-4" />
                  Create New Post
                </a>
                <a
                  href="/admin/posts"
                  className="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-accent transition-colors text-sm text-foreground/70 hover:text-foreground"
                >
                  <FileText className="w-4 h-4" />
                  Manage Posts
                </a>
                <a
                  href="/admin/agents"
                  className="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-accent transition-colors text-sm text-foreground/70 hover:text-foreground"
                >
                  <Bot className="w-4 h-4" />
                  Manage Agents
                </a>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
