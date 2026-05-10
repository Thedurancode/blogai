import { ArrowLeft, Save, Send, Eye } from 'lucide-react';
import Link from 'next/link';

export default function NewPostPage() {
  return (
    <div className="min-h-screen bg-muted/30">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <Link
            href="/admin/posts"
            className="inline-flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground mb-4 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to posts
          </Link>
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
              <h1 className="text-2xl md:text-3xl font-bold tracking-tight">
                New Post
              </h1>
              <p className="text-muted-foreground mt-1">
                Create a new blog post with AI assistance.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <button className="btn-outline btn-md gap-2">
                <Eye className="w-4 h-4" />
                Preview
              </button>
              <button className="btn-secondary btn-md gap-2">
                <Save className="w-4 h-4" />
                Save Draft
              </button>
              <button className="btn-primary btn-md gap-2">
                <Send className="w-4 h-4" />
                Publish
              </button>
            </div>
          </div>
        </div>

        {/* Editor */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main editor */}
          <div className="lg:col-span-2 space-y-6">
            {/* Title */}
            <div className="card-custom p-5">
              <label className="text-sm font-medium mb-2 block">Title</label>
              <input
                type="text"
                placeholder="Enter your post title..."
                className="input text-lg font-semibold"
              />
            </div>

            {/* Content */}
            <div className="card-custom p-5">
              <label className="text-sm font-medium mb-2 block">Content</label>
              <textarea
                rows={18}
                placeholder="Write your post content in markdown..."
                className="textarea font-mono text-sm leading-relaxed min-h-[400px]"
                defaultValue={`# Your Post Title

Start writing your content here...`}
              />
              <p className="text-xs text-muted-foreground mt-2">
                Supports Markdown formatting. Use headings, lists, code blocks,
                and more.
              </p>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Publish Settings */}
            <div className="card-custom p-5">
              <h3 className="font-semibold mb-4">Publish Settings</h3>
              <div className="space-y-4">
                <div>
                  <label className="text-sm font-medium mb-1.5 block">Slug</label>
                  <input
                    type="text"
                    placeholder="post-slug"
                    className="input text-sm"
                  />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1.5 block">Excerpt</label>
                  <textarea
                    rows={3}
                    placeholder="Brief description..."
                    className="textarea text-sm"
                  />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1.5 block">
                    Cover Image URL
                  </label>
                  <input
                    type="text"
                    placeholder="https://..."
                    className="input text-sm"
                  />
                </div>
              </div>
            </div>

            {/* Tags */}
            <div className="card-custom p-5">
              <h3 className="font-semibold mb-4">Tags</h3>
              <div className="flex flex-wrap gap-1.5 mb-3">
                {['AI', 'Technology', 'Blogging', 'Content', 'SEO'].map(
                  (tag) => (
                    <span
                      key={tag}
                      className="inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-medium bg-primary/10 text-primary cursor-pointer hover:bg-primary/20 transition-colors"
                    >
                      {tag}
                    </span>
                  )
                )}
              </div>
              <input
                type="text"
                placeholder="Add a tag..."
                className="input text-sm"
              />
            </div>

            {/* AI Assistance */}
            <div className="card-custom p-5 bg-gradient-to-br from-primary/5 to-purple-500/5 border-primary/20">
              <h3 className="font-semibold mb-3 flex items-center gap-2">
                <span className="w-5 h-5 rounded bg-primary/20 flex items-center justify-center text-primary text-xs font-bold">
                  AI
                </span>
                AI Assistance
              </h3>
              <p className="text-xs text-muted-foreground mb-4">
                Let our AI agents help you research, write, and optimize your
                content.
              </p>
              <div className="space-y-2">
                <button className="btn-outline btn-sm w-full justify-start text-xs gap-2">
                  Research Topic
                </button>
                <button className="btn-outline btn-sm w-full justify-start text-xs gap-2">
                  Generate Outline
                </button>
                <button className="btn-outline btn-sm w-full justify-start text-xs gap-2">
                  Optimize SEO
                </button>
                <button className="btn-outline btn-sm w-full justify-start text-xs gap-2">
                  Improve Writing
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
