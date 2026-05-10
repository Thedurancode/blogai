import Link from 'next/link';
import { Bot, Plus, Play, Pause, RefreshCw, AlertCircle, Activity, FileText, Clock } from 'lucide-react';
import { getAgents } from '@/lib/api';

export const dynamic = 'force-dynamic';

function AgentStatusBadge({ status }: { status: string }) {
  const styles = {
    active: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300',
    idle: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300',
    error: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300',
    paused: 'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-300',
  };

  const icons = {
    active: <Activity className="w-3 h-3" />,
    idle: <Clock className="w-3 h-3" />,
    error: <AlertCircle className="w-3 h-3" />,
    paused: <Pause className="w-3 h-3" />,
  };

  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium ${
        styles[status as keyof typeof styles] || styles.idle
      }`}
    >
      {icons[status as keyof typeof icons]}
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  );
}

function AgentCard({
  agent,
}: {
  agent: {
    id: string;
    name: string;
    description: string;
    status: string;
    model: string;
    postsGenerated: number;
    lastActive: string;
  };
}) {
  const getRelativeTime = (dateStr: string) => {
    const diff = Date.now() - new Date(dateStr).getTime();
    const mins = Math.floor(diff / 60000);
    if (mins < 1) return 'Just now';
    if (mins < 60) return `${mins}m ago`;
    const hours = Math.floor(mins / 60);
    if (hours < 24) return `${hours}h ago`;
    return `${Math.floor(hours / 24)}d ago`;
  };

  return (
    <div className="card-custom p-5 hover:shadow-md transition-shadow duration-200">
      <div className="flex items-start gap-4">
        <div
          className={`w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0 ${
            agent.status === 'active'
              ? 'bg-emerald-100 text-emerald-600 dark:bg-emerald-900/30 dark:text-emerald-400'
              : agent.status === 'error'
              ? 'bg-red-100 text-red-600 dark:bg-red-900/30 dark:text-red-400'
              : agent.status === 'paused'
              ? 'bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-400'
              : 'bg-amber-100 text-amber-600 dark:bg-amber-900/30 dark:text-amber-400'
          }`}
        >
          <Bot className="w-6 h-6" />
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-3">
            <div>
              <h3 className="font-semibold">{agent.name}</h3>
              <p className="text-sm text-muted-foreground mt-0.5 line-clamp-1">
                {agent.description}
              </p>
            </div>
            <AgentStatusBadge status={agent.status} />
          </div>

          <div className="flex items-center gap-4 mt-3 text-xs text-muted-foreground">
            <span className="flex items-center gap-1">
              <Bot className="w-3 h-3" />
              {agent.model}
            </span>
            <span className="flex items-center gap-1">
              <FileText className="w-3 h-3" />
              {agent.postsGenerated} posts
            </span>
            <span className="flex items-center gap-1">
              <Clock className="w-3 h-3" />
              {getRelativeTime(agent.lastActive)}
            </span>
          </div>

          {/* Actions */}
          <div className="flex items-center gap-2 mt-4 pt-3 border-t border-border/50">
            {agent.status === 'active' ? (
              <button className="btn-ghost btn-sm rounded-lg gap-1.5 text-xs">
                <Pause className="w-3.5 h-3.5" />
                Pause
              </button>
            ) : agent.status === 'paused' ? (
              <button className="btn-ghost btn-sm rounded-lg gap-1.5 text-xs">
                <Play className="w-3.5 h-3.5" />
                Resume
              </button>
            ) : (
              <button className="btn-ghost btn-sm rounded-lg gap-1.5 text-xs">
                <RefreshCw className="w-3.5 h-3.5" />
                Restart
              </button>
            )}
            <button className="btn-ghost btn-sm rounded-lg gap-1.5 text-xs">
              Configure
            </button>
            <button className="btn-ghost btn-sm rounded-lg gap-1.5 text-xs text-destructive ml-auto">
              Remove
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default async function AdminAgentsPage() {
  const agents = await getAgents();

  const stats = {
    totalPosts: agents.reduce((sum, a) => sum + a.postsGenerated, 0),
    activeCount: agents.filter((a) => a.status === 'active').length,
  };

  return (
    <div className="min-h-screen bg-muted/30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8">
          <div>
            <h1 className="text-2xl md:text-3xl font-bold tracking-tight">
              AI Agents
            </h1>
            <p className="text-muted-foreground mt-1">
              Manage your autonomous content creation agents.
            </p>
          </div>
          <button className="btn-primary btn-md gap-2 w-full sm:w-auto inline-flex">
            <Plus className="w-4 h-4" />
            Add Agent
          </button>
        </div>

        {/* Agent Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="card-custom p-4">
            <div className="text-2xl font-bold">{agents.length}</div>
            <div className="text-sm text-muted-foreground">Total Agents</div>
          </div>
          <div className="card-custom p-4">
            <div className="text-2xl font-bold">{stats.activeCount}</div>
            <div className="text-sm text-muted-foreground">Active Now</div>
          </div>
          <div className="card-custom p-4">
            <div className="text-2xl font-bold">{stats.totalPosts}</div>
            <div className="text-sm text-muted-foreground">Posts Generated</div>
          </div>
          <div className="card-custom p-4">
            <div className="text-2xl font-bold">
              {agents.filter((a) => a.status === 'active').length > 0
                ? 'Optimal'
                : 'Degraded'}
            </div>
            <div className="text-sm text-muted-foreground">System Health</div>
          </div>
        </div>

        {/* Agent Cards */}
        <div className="space-y-4">
          {agents.length === 0 ? (
            <div className="text-center py-20">
              <div className="w-16 h-16 rounded-2xl bg-muted flex items-center justify-center mx-auto mb-4">
                <Bot className="w-8 h-8 text-muted-foreground" />
              </div>
              <h3 className="text-lg font-semibold mb-2">No agents yet</h3>
              <p className="text-muted-foreground text-sm mb-6">
                Create your first AI agent to start generating content
                automatically.
              </p>
              <button className="btn-primary btn-md">Create Agent</button>
            </div>
          ) : (
            agents.map((agent) => (
              <AgentCard key={agent.id} agent={agent} />
            ))
          )}
        </div>
      </div>
    </div>
  );
}
