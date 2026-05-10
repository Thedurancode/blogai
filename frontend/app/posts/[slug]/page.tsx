import { notFound } from 'next/navigation';
import Link from 'next/link';
import { Calendar, Clock, Eye, ArrowLeft, Share2, Twitter } from 'lucide-react';
import { getPostBySlug, getRelatedPosts, formatDate } from '@/lib/api';
import PostContent from '@/components/PostContent';

interface PostPageProps {
  params: { slug: string };
}

export async function generateMetadata({ params }: PostPageProps) {
  const post = await getPostBySlug(params.slug);
  if (!post) return { title: 'Post Not Found' };
  return {
    title: post.title,
    description: post.excerpt,
    openGraph: {
      title: post.title,
      description: post.excerpt,
      type: 'article',
      publishedTime: post.publishedAt,
      authors: [post.author.name],
      tags: post.tags,
    },
  };
}

export default async function PostPage({ params }: PostPageProps) {
  const post = await getPostBySlug(params.slug);

  if (!post) {
    notFound();
  }

  const relatedPosts = await getRelatedPosts(params.slug);

  return (
    <article className="min-h-screen">
      {/* Hero */}
      <div className="relative">
        {post.coverImage && (
          <div className="absolute inset-0 h-[50vh] md:h-[60vh]">
            <img
              src={post.coverImage}
              alt={post.title}
              className="w-full h-full object-cover"
            />
            <div className="absolute inset-0 bg-gradient-to-b from-background/80 via-background/60 to-background" />
          </div>
        )}

        <div className="relative max-w-3xl mx-auto px-4 sm:px-6 pt-12 pb-8 md:pt-20 md:pb-12">
          {/* Back link */}
          <Link
            href="/"
            className="inline-flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground mb-8 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to all posts
          </Link>

          {/* Tags */}
          <div className="flex flex-wrap gap-2 mb-4">
            {post.tags.map((tag) => (
              <span
                key={tag}
                className="inline-flex items-center rounded-full px-3 py-1 text-xs font-medium bg-primary/10 text-primary"
              >
                {tag}
              </span>
            ))}
          </div>

          {/* Title */}
          <h1 className="text-3xl md:text-4xl lg:text-5xl font-bold tracking-tight leading-tight mb-6">
            {post.title}
          </h1>

          {/* Meta */}
          <div className="flex flex-wrap items-center gap-4 text-sm text-muted-foreground">
            <div className="flex items-center gap-2">
              <div className="w-9 h-9 rounded-full bg-gradient-to-br from-primary to-purple-500 flex items-center justify-center text-white text-xs font-bold">
                {post.author.name.charAt(0)}
              </div>
              <span className="font-medium text-foreground/80">
                {post.author.name}
              </span>
            </div>

            <span className="flex items-center gap-1.5">
              <Calendar className="w-4 h-4" />
              {formatDate(post.publishedAt)}
            </span>

            <span className="flex items-center gap-1.5">
              <Clock className="w-4 h-4" />
              {post.readingTime} min read
            </span>

            <span className="flex items-center gap-1.5">
              <Eye className="w-4 h-4" />
              {post.viewCount.toLocaleString()} views
            </span>
          </div>

          {/* Share buttons */}
          <div className="flex items-center gap-2 mt-6 pt-6 border-t border-border/50">
            <span className="text-xs text-muted-foreground font-medium mr-1">
              Share:
            </span>
            <button className="btn-ghost btn-sm gap-1.5 rounded-lg text-xs">
              <Twitter className="w-3.5 h-3.5" />
              Twitter
            </button>
            <button className="btn-ghost btn-sm gap-1.5 rounded-lg text-xs">
              <Share2 className="w-3.5 h-3.5" />
              Copy Link
            </button>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-3xl mx-auto px-4 sm:px-6 pb-16">
        <PostContent content={post.content} />

        {/* Author bio */}
        <div className="mt-12 p-6 rounded-xl bg-muted/50 border border-border/50">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-full bg-gradient-to-br from-primary to-purple-500 flex items-center justify-center text-white font-bold flex-shrink-0">
              {post.author.name.charAt(0)}
            </div>
            <div>
              <h3 className="font-semibold mb-1">{post.author.name}</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Writer at BlogAI. Passionate about AI, content strategy, and the
                future of digital publishing.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Related Posts */}
      {relatedPosts.length > 0 && (
        <section className="border-t border-border bg-muted/30">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
            <h2 className="text-2xl font-bold tracking-tight mb-8">
              Related Articles
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {relatedPosts.map((related) => (
                <Link
                  key={related.id}
                  href={`/posts/${related.slug}`}
                  className="group"
                >
                  <article className="card-custom overflow-hidden hover:shadow-lg hover:border-primary/20 transition-all duration-300 h-full">
                    {related.coverImage && (
                      <div className="aspect-[16/9] overflow-hidden">
                        <img
                          src={related.coverImage}
                          alt={related.title}
                          className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                        />
                      </div>
                    )}
                    <div className="p-4">
                      <h3 className="font-semibold group-hover:text-primary transition-colors line-clamp-2">
                        {related.title}
                      </h3>
                      <div className="flex items-center gap-3 mt-2 text-xs text-muted-foreground">
                        <span>{formatDate(related.publishedAt)}</span>
                        <span>{related.readingTime} min read</span>
                      </div>
                    </div>
                  </article>
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}
    </article>
  );
}
