'use client';

import { useEffect } from 'react';
import Link from 'next/link';
import { X, Home, LayoutDashboard, FileText, Bot, PenSquare } from 'lucide-react';

interface MobileNavProps {
  isOpen: boolean;
  onClose: () => void;
  links: { href: string; label: string }[];
}

const iconMap: Record<string, React.ReactNode> = {
  Home: <Home className="w-5 h-5" />,
  Dashboard: <LayoutDashboard className="w-5 h-5" />,
  Posts: <FileText className="w-5 h-5" />,
  Agents: <Bot className="w-5 h-5" />,
};

export default function MobileNav({ isOpen, onClose, links }: MobileNavProps) {
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }
    return () => {
      document.body.style.overflow = '';
    };
  }, [isOpen]);

  return (
    <>
      {/* Backdrop */}
      <div
        className={`fixed inset-0 z-40 bg-black/50 backdrop-blur-sm transition-opacity duration-300 md:hidden ${
          isOpen ? 'opacity-100' : 'opacity-0 pointer-events-none'
        }`}
        onClick={onClose}
      />

      {/* Panel */}
      <div
        className={`fixed top-0 right-0 z-50 h-full w-72 bg-background border-l border-border shadow-2xl transform transition-transform duration-300 ease-out md:hidden ${
          isOpen ? 'translate-x-0' : 'translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between p-4 border-b border-border">
          <span className="font-semibold text-lg">Menu</span>
          <button
            onClick={onClose}
            className="btn-ghost btn-icon rounded-lg"
            aria-label="Close menu"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="p-4 space-y-1">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              onClick={onClose}
              className="flex items-center gap-3 px-4 py-3 rounded-lg text-foreground/70 hover:text-foreground hover:bg-accent transition-all duration-200 font-medium"
            >
              {iconMap[link.label] || <Home className="w-5 h-5" />}
              {link.label}
            </Link>
          ))}

          <div className="border-t border-border my-4" />

          <Link
            href="/admin/posts/new"
            onClick={onClose}
            className="flex items-center gap-3 px-4 py-3 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 transition-all duration-200 font-medium"
          >
            <PenSquare className="w-5 h-5" />
            New Post
          </Link>
        </nav>
      </div>
    </>
  );
}
