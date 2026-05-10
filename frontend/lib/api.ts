// Type definitions
export interface Post {
  id: string;
  slug: string;
  title: string;
  excerpt: string;
  content: string;
  coverImage?: string;
  author: {
    name: string;
    avatar?: string;
  };
  tags: string[];
  published: boolean;
  publishedAt: string;
  createdAt: string;
  updatedAt: string;
  readingTime: number;
  viewCount: number;
}

export interface Agent {
  id: string;
  name: string;
  description: string;
  status: 'active' | 'idle' | 'error' | 'paused';
  model: string;
  postsGenerated: number;
  lastActive: string;
  createdAt: string;
}

export interface DashboardStats {
  totalPosts: number;
  publishedPosts: number;
  draftPosts: number;
  totalViews: number;
  totalAgents: number;
  activeAgents: number;
  postsThisWeek: number;
  viewsToday: number;
}

// Demo data
const demoPosts: Post[] = [
  {
    id: '1',
    slug: 'building-ai-powered-blog-platform',
    title: 'Building an AI-Powered Blog Platform',
    excerpt: 'Learn how we built BlogAI — a modern blogging platform powered by autonomous AI agents that research, write, and optimize content at scale.',
    content: `# Building an AI-Powered Blog Platform

The landscape of content creation is changing rapidly. With the advent of large language models and autonomous AI agents, we're entering an era where machines can not only assist but actively drive content strategy.

## Why BlogAI?

BlogAI was born from a simple observation: most content teams spend 80% of their time on research and drafting, leaving only 20% for the creative work that actually matters — editing, strategy, and unique insight.

### The Problem

Traditional blogging requires:

- **Hours of research** per article
- **Multiple drafts** before hitting publish
- **Consistent effort** to maintain a publishing schedule
- **SEO expertise** that not every writer has

### The Solution

Enter BlogAI — a platform where specialized AI agents handle the heavy lifting while humans stay in control.

## How It Works

BlogAI uses a multi-agent architecture:

1. **Research Agent** — Scrapes and synthesizes information from trusted sources
2. **Writer Agent** — Crafts compelling, SEO-optimized content
3. **Editor Agent** — Reviews for quality, accuracy, and brand voice
4. **SEO Agent** — Optimizes metadata and keyword placement

> "The best content is still human-directed, but AI-powered. BlogAI lets you scale your voice without losing it."

## Key Features

- **Autonomous Agents** — Set topics and let agents research and draft
- **Custom Brand Voice** — Train agents on your existing content
- **SEO Optimization** — Built-in keyword analysis and suggestions
- **Analytics Dashboard** — Track performance across all posts

## Getting Started

\`\`\`bash
# Clone the repository
git clone https://github.com/yourusername/blogai

# Install dependencies
cd blogai && npm install

# Start the development server
npm run dev
\`\`\`

The platform is designed to be intuitive. After setup, you can create your first agent in under a minute.

## The Future

We're just scratching the surface. Coming soon:

- Multi-language support for global audiences
- Image generation agents for custom visuals
- Social media cross-posting agents
- A/B testing for headlines and content structure

---

*Have questions or ideas? We'd love to hear from you. Reach out on GitHub or join our community Discord.*`,
    coverImage: 'https://images.unsplash.com/photo-1677442136019-21780ecad995?w=1200&q=80',
    author: { name: 'Alex Chen', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Alex' },
    tags: ['AI', 'Blogging', 'Technology'],
    published: true,
    publishedAt: '2025-05-08T10:00:00Z',
    createdAt: '2025-05-06T08:00:00Z',
    updatedAt: '2025-05-08T10:00:00Z',
    readingTime: 8,
    viewCount: 1247,
  },
  {
    id: '2',
    slug: 'autonomous-agents-for-content-creation',
    title: 'Autonomous Agents for Content Creation',
    excerpt: 'Discover how autonomous AI agents are transforming content creation workflows, from research to publication, and what it means for creators.',
    content: `# Autonomous Agents for Content Creation

Content creation is undergoing a fundamental transformation. Autonomous AI agents are moving beyond simple text generation to become true collaborative partners in the creative process.

## What Are Autonomous Agents?

Autonomous agents are AI systems that can:

1. **Plan** — Break down complex tasks into manageable steps
2. **Execute** — Perform research, writing, and editing autonomously
3. **Learn** — Improve based on feedback and performance data
4. **Adapt** — Adjust strategy based on content performance

## The Agent Stack

### Research Agent

Your research agent scans hundreds of sources to gather relevant information. It evaluates credibility, extracts key insights, and organizes findings into a structured brief.

### Writer Agent

The writer agent takes the research brief and crafts it into engaging prose. It maintains your brand voice, follows SEO best practices, and structures content for readability.

### Editor Agent

Before anything goes live, the editor agent reviews:

- **Grammar and style** consistency
- **Factual accuracy** against sources
- **SEO optimization** score
- **Readability** metrics

## Practical Applications

### Scaling Content Production

Teams using autonomous agents report 5-10x increases in content output while maintaining or improving quality.

### Maintaining Consistency

Agents never have bad days. Your brand voice stays consistent across every piece of content, every time.

### Data-Driven Optimization

Every post generates data that feeds back into the agent loop, continuously improving future content.

\`\`\`python
# Example: Configure a writer agent
agent = WriterAgent(
    name="Tech Blogger",
    voice="professional-but-approachable",
    keywords=["AI", "machine learning", "automation"],
    tone="enthusiastic"
)

draft = agent.write(topic="Autonomous Agents for Content Creation")
\`\`\`

## Challenges and Considerations

While powerful, autonomous agents aren't magic. Key considerations include:

- **Over-reliance** — Human oversight remains essential
- **Originality** — Ensuring content stands out in an AI-saturated landscape
- **Ethics** — Transparent disclosure of AI involvement

## The Bottom Line

Autonomous agents aren't replacing creators — they're empowering them. By handling the repetitive aspects of content production, they free humans to focus on what matters most: creativity, strategy, and connection.`,
    coverImage: 'https://images.unsplash.com/photo-1677442136019-21780ecad995?w=1200&q=80',
    author: { name: 'Sarah Kim', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Sarah' },
    tags: ['AI Agents', 'Content Creation', 'Automation'],
    published: true,
    publishedAt: '2025-05-06T14:30:00Z',
    createdAt: '2025-05-04T09:00:00Z',
    updatedAt: '2025-05-06T14:30:00Z',
    readingTime: 10,
    viewCount: 892,
  },
  {
    id: '3',
    slug: 'seo-optimization-with-ai',
    title: 'SEO Optimization with AI: A Practical Guide',
    excerpt: 'A hands-on guide to using AI tools for SEO research, keyword optimization, content structuring, and performance tracking.',
    content: `# SEO Optimization with AI

Search engine optimization has always been data-intensive. AI makes it not just faster, but smarter.

## The AI SEO Advantage

Traditional SEO relies on static rules and manual analysis. AI-powered SEO is dynamic, predictive, and continuously improving.

### Keyword Research

AI agents can analyze search intent patterns, identify semantic clusters, and predict which keywords will gain traction before they peak.

### Content Optimization

Real-time suggestions for:

- **Header structure** improvements
- **Keyword density** optimization
- **Internal linking** opportunities
- **Meta description** crafting

### Performance Analysis

AI doesn't just track metrics — it interprets them and makes recommendations.

## Implementation Guide

### Step 1: Audit Your Current Content

Use AI to analyze existing content for SEO gaps, thin content, and optimization opportunities.

### Step 2: Research with AI

Let agents identify high-opportunity keywords that align with your niche and audience.

### Step 3: Create Optimized Content

Write with real-time SEO guidance embedded in your workflow.

### Step 4: Monitor and Iterate

Set up automated performance tracking with AI-powered insights.

> "The best SEO strategy is one that adapts. AI gives you the agility to stay ahead of algorithm changes."

## Measuring Success

Track these metrics:

| Metric | What It Tells You |
|--------|-------------------|
| Organic Traffic | Reach and visibility |
| Bounce Rate | Content relevance |
| Time on Page | Engagement quality |
| Conversion Rate | Business impact |

## Conclusion

AI transforms SEO from a reactive discipline to a proactive strategy. You don't just respond to changes — you anticipate them.`,
    coverImage: 'https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=1200&q=80',
    author: { name: 'Alex Chen', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Alex' },
    tags: ['SEO', 'AI', 'Content Marketing'],
    published: true,
    publishedAt: '2025-05-04T09:15:00Z',
    createdAt: '2025-05-02T11:00:00Z',
    updatedAt: '2025-05-04T09:15:00Z',
    readingTime: 7,
    viewCount: 1563,
  },
  {
    id: '4',
    slug: 'future-of-blogging-technology',
    title: 'The Future of Blogging Technology in 2025',
    excerpt: 'Explore the emerging trends shaping the future of blogging — from AI-powered content to immersive media and distributed publishing.',
    content: `# The Future of Blogging Technology in 2025

Blogging has evolved dramatically from its early days as online diaries. In 2025, we're seeing a convergence of technologies that are redefining what a "blog" can be.

## Trend 1: AI-Native Content

Blogs are increasingly being created with AI assistance from inception to publication. This isn't about automation for its own sake — it's about leveraging AI to produce higher quality, more relevant content at scale.

## Trend 2: Immersive Media

Static text and images are giving way to:

- **Interactive data visualizations**
- **Embedded audio snippets**
- **Short-form video clips**
- **AR/VR elements for product blogs**

## Trend 3: Distributed Publishing

Content is no longer confined to a single platform. Smart blogs publish simultaneously to:

- Your main website
- Medium and Substack
- LinkedIn Articles
- Newsletters (auto-generated digests)

## Trend 4: Personalization at Scale

AI agents can now tailor content for different audience segments. The same article can have multiple versions optimized for:

- Technical depth
- Reading level
- Language preference
- Interest areas

## What This Means for Creators

The tools are changing, but the fundamentals remain: authentic voice, valuable insights, and genuine connection with readers.

## Getting Ready

Start by experimenting with one AI tool. Learn its strengths and limits. Then gradually integrate more automation into your workflow.`,
    coverImage: 'https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=1200&q=80',
    author: { name: 'Marcus Rivera', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Marcus' },
    tags: ['Future', 'Technology', 'Blogging'],
    published: true,
    publishedAt: '2025-05-01T08:00:00Z',
    createdAt: '2025-04-28T10:00:00Z',
    updatedAt: '2025-05-01T08:00:00Z',
    readingTime: 6,
    viewCount: 2105,
  },
  {
    id: '5',
    slug: 'multi-agent-architectures-explained',
    title: 'Multi-Agent Architectures Explained',
    excerpt: 'Deep dive into multi-agent systems: how specialized AI agents collaborate, communicate, and coordinate to solve complex problems.',
    content: `# Multi-Agent Architectures Explained

Multi-agent systems represent the cutting edge of AI architecture. Instead of a single monolithic model, multiple specialized agents work together to solve complex problems.

## Why Multiple Agents?

A single AI model is good at many things but great at few. By specializing agents, each becomes excellent at its domain.

### The Benefits

- **Specialization** — Each agent masters one domain
- **Parallelism** — Agents work simultaneously, reducing total time
- **Resilience** — No single point of failure
- **Scalability** — Add new agents without rebuilding the system

## Common Patterns

### Pipeline Architecture

Agents pass work sequentially: Research → Write → Edit → Publish

### Hub-and-Spoke

A coordinator agent delegates tasks to specialist agents and integrates results.

### Swarm Architecture

Agents work in parallel, compete for solutions, and the best result wins.

## Building Your First Multi-Agent System

Start small. Two agents working together already outperform a single generalist in most tasks.

## The Takeaway

Multi-agent architectures are the next frontier in applied AI. They're more robust, more capable, and more aligned with how human teams actually work.`,
    coverImage: 'https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=1200&q=80',
    author: { name: 'Dr. Lisa Park', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Lisa' },
    tags: ['AI', 'Architecture', 'Engineering'],
    published: false,
    publishedAt: '',
    createdAt: '2025-05-09T16:00:00Z',
    updatedAt: '2025-05-09T16:00:00Z',
    readingTime: 12,
    viewCount: 0,
  },
  {
    id: '6',
    slug: 'content-strategy-in-ai-era',
    title: 'Content Strategy in the Age of AI',
    excerpt: 'How to adapt your content strategy for an AI-powered world without losing the human touch that makes great content resonate.',
    content: `# Content Strategy in the Age of AI

The question isn't whether to use AI in content strategy — it's how to use it wisely.

## The New Content Landscape

AI has democratized content production. Anyone can generate passable content. The competitive advantage now lies in strategy, curation, and authentic voice.

## Strategic Shifts

### From Volume to Value

With AI handling the commodity content, human creators focus on:

- Original research and data
- Unique perspectives and opinions
- Expert analysis and commentary
- Community building and engagement

### From Creation to Curation

Curating and contextualizing AI-generated content becomes as valuable as creating original content.

### From Static to Dynamic

Content that updates automatically, personalizes per reader, and improves over time will outperform static pages.

## Building Your Strategy

1. **Audit your content** with AI analysis tools
2. **Identify gaps** where human expertise matters most
3. **Set up agent workflows** for routine content
4. **Measure and iterate** based on performance data

## The Human Advantage

AI can generate content. But it can't:

- Have lived experiences
- Form genuine opinions
- Build real relationships
- Make ethical judgments

That's where you come in.

## Final Thoughts

The best content strategy in 2025 leverages AI for scale and efficiency while doubling down on the uniquely human elements that build trust and connection.`,
    coverImage: 'https://images.unsplash.com/photo-1552664730-d307ca884978?w=1200&q=80',
    author: { name: 'Sarah Kim', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Sarah' },
    tags: ['Content Strategy', 'AI', 'Marketing'],
    published: false,
    publishedAt: '',
    createdAt: '2025-05-09T14:00:00Z',
    updatedAt: '2025-05-09T14:00:00Z',
    readingTime: 9,
    viewCount: 0,
  },
];

const demoAgents: Agent[] = [
  { id: '1', name: 'Research Bot', description: 'Scrapes and synthesizes information from top sources', status: 'active', model: 'GPT-4o', postsGenerated: 45, lastActive: '2025-05-09T22:00:00Z', createdAt: '2025-04-01T00:00:00Z' },
  { id: '2', name: 'Writer Pro', description: 'Crafts SEO-optimized content in your brand voice', status: 'active', model: 'Claude 3 Opus', postsGenerated: 38, lastActive: '2025-05-09T21:30:00Z', createdAt: '2025-04-01T00:00:00Z' },
  { id: '3', name: 'Editor Agent', description: 'Reviews content for quality, accuracy, and style', status: 'idle', model: 'GPT-4o', postsGenerated: 52, lastActive: '2025-05-09T18:00:00Z', createdAt: '2025-04-02T00:00:00Z' },
  { id: '4', name: 'SEO Optimizer', description: 'Analyzes and optimizes content for search engines', status: 'active', model: 'Claude 3 Haiku', postsGenerated: 31, lastActive: '2025-05-09T22:00:00Z', createdAt: '2025-04-05T00:00:00Z' },
  { id: '5', name: 'Image Generator', description: 'Creates custom visuals and cover images', status: 'error', model: 'DALL-E 3', postsGenerated: 27, lastActive: '2025-05-09T15:00:00Z', createdAt: '2025-04-10T00:00:00Z' },
];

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

// Simulated API delay
const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

// API functions
export async function getPosts(): Promise<Post[]> {
  await delay(300);
  return [...demoPosts].sort(
    (a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
  );
}

export async function getPublishedPosts(): Promise<Post[]> {
  const posts = await getPosts();
  return posts.filter((p) => p.published);
}

export async function getPostBySlug(slug: string): Promise<Post | null> {
  await delay(200);
  return demoPosts.find((p) => p.slug === slug) || null;
}

export async function getRelatedPosts(currentSlug: string, limit = 3): Promise<Post[]> {
  const current = demoPosts.find((p) => p.slug === currentSlug);
  if (!current) return [];

  const related = demoPosts
    .filter(
      (p) =>
        p.slug !== currentSlug &&
        p.published &&
        p.tags.some((t) => current.tags.includes(t))
    )
    .slice(0, limit);

  return related;
}

export async function getDashboardStats(): Promise<DashboardStats> {
  await delay(200);
  return demoStats;
}

export async function getAgents(): Promise<Agent[]> {
  await delay(200);
  return demoAgents;
}

export async function getAgent(id: string): Promise<Agent | null> {
  await delay(150);
  return demoAgents.find((a) => a.id === id) || null;
}

export async function createPost(data: Partial<Post>): Promise<Post> {
  await delay(500);
  const newPost: Post = {
    id: String(Date.now()),
    slug: data.title?.toLowerCase().replace(/\s+/g, '-').replace(/[^a-z0-9-]/g, '') || 'new-post',
    title: data.title || 'Untitled',
    excerpt: data.excerpt || '',
    content: data.content || '',
    coverImage: data.coverImage || '',
    author: data.author || { name: 'You' },
    tags: data.tags || [],
    published: data.published || false,
    publishedAt: data.published ? new Date().toISOString() : '',
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    readingTime: Math.max(1, Math.ceil((data.content || '').split(' ').length / 200)),
    viewCount: 0,
  };
  return newPost;
}

export async function updatePost(id: string, data: Partial<Post>): Promise<Post> {
  await delay(300);
  const post = demoPosts.find((p) => p.id === id);
  if (!post) throw new Error(`Post ${id} not found`);
  return { ...post, ...data, updatedAt: new Date().toISOString() };
}

export async function deletePost(id: string): Promise<boolean> {
  await delay(200);
  return true;
}

export function formatDate(dateString: string): string {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    month: 'long',
    day: 'numeric',
    year: 'numeric',
  });
}

export function getReadingTime(text: string): number {
  return Math.max(1, Math.ceil(text.split(' ').length / 200));
}

export function getInitials(name: string): string {
  return name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);
}
