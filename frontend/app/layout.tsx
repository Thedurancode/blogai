import type { Metadata } from 'next';
import '@/styles/globals.css';
import BlogHeader from '@/components/BlogHeader';

export const metadata: Metadata = {
  title: {
    default: 'BlogAI — AI-Powered Blogging Platform',
    template: '%s | BlogAI',
  },
  description:
    'A modern blogging platform powered by autonomous AI agents that research, write, and optimize content at scale.',
  openGraph: {
    title: 'BlogAI — AI-Powered Blogging Platform',
    description:
      'A modern blogging platform powered by autonomous AI agents that research, write, and optimize content at scale.',
    type: 'website',
    siteName: 'BlogAI',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'BlogAI — AI-Powered Blogging Platform',
    description:
      'A modern blogging platform powered by autonomous AI agents that research, write, and optimize content at scale.',
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `
              try {
                if (localStorage.getItem('theme') === 'dark' || (!localStorage.getItem('theme') && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
                  document.documentElement.classList.add('dark');
                }
              } catch (e) {}
            `,
          }}
        />
      </head>
      <body className="min-h-screen bg-background text-foreground">
        <BlogHeader />
        <main className="pt-16 md:pt-20">{children}</main>
      </body>
    </html>
  );
}
