'use client';

import React, { useState, useEffect } from 'react';
import { 
  Globe, CheckCircle2, XCircle, AlertCircle, ChevronRight,
  ExternalLink, Copy, Loader2, Settings, RefreshCw
} from 'lucide-react';

export default function AdminSettingsPage() {
  const [settings, setSettings] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [verifying, setVerifying] = useState(false);
  const [copied, setCopied] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const [form, setForm] = useState({
    blog_title: '',
    blog_description: '',
    custom_domain: '',
    timezone: 'UTC',
    posts_per_page: 10,
    enable_comments: false,
  });

  const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';
  const headers = { Authorization: 'Bearer blogai-dev-key-2026', 'Content-Type': 'application/json' };

  useEffect(() => {
    fetchSettings();
  }, []);

  const fetchSettings = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API}/api/settings`, { headers });
      const data = await res.json();
      setSettings(data);
      setForm({
        blog_title: data.blog_title || '',
        blog_description: data.blog_description || '',
        custom_domain: data.custom_domain || '',
        timezone: data.timezone || 'UTC',
        posts_per_page: data.posts_per_page || 10,
        enable_comments: data.enable_comments || false,
      });
    } catch (e) {
      setMessage({ type: 'error', text: 'Failed to load settings' });
    }
    setLoading(false);
  };

  const saveSettings = async () => {
    setSaving(true);
    setMessage(null);
    try {
      const res = await fetch(`${API}/api/settings`, {
        method: 'PUT',
        headers,
        body: JSON.stringify(form),
      });
      const data = await res.json();
      setSettings(data);
      setMessage({ type: 'success', text: 'Settings saved!' });
    } catch (e) {
      setMessage({ type: 'error', text: 'Failed to save settings' });
    }
    setSaving(false);
  };

  const verifyDomain = async () => {
    if (!settings?.custom_domain) return;
    setVerifying(true);
    setMessage(null);
    try {
      const res = await fetch(`${API}/api/settings/verify-domain`, {
        method: 'POST',
        headers,
        body: JSON.stringify({ domain: settings.custom_domain }),
      });
      const data = await res.json();
      setSettings({ ...settings, domain_verified: data.verified });
      setMessage({
        type: data.verified ? 'success' : 'error',
        text: data.verified 
          ? '🎉 Domain verified! Your custom domain is active.'
          : `Not yet verified. Add this TXT record: ${data.dns_record}`,
      });
    } catch (e) {
      setMessage({ type: 'error', text: 'Verification failed' });
    }
    setVerifying(false);
  };

  const copyToken = async () => {
    if (!settings?.domain_verification_token) return;
    await navigator.clipboard.writeText(settings.domain_verification_token);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-emerald-400" />
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto p-4 sm:p-6 lg:p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">Blog Settings</h1>
        <p className="text-zinc-400">Manage your blog configuration and custom domain</p>
      </div>

      {message && (
        <div className={`mb-6 p-4 rounded-xl border ${
          message.type === 'success' 
            ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-300'
            : 'bg-red-500/10 border-red-500/20 text-red-300'
        }`}>
          <div className="flex items-center gap-2">
            {message.type === 'success' 
              ? <CheckCircle2 className="h-5 w-5" />
              : <AlertCircle className="h-5 w-5" />
            }
            <span className="text-sm whitespace-pre-wrap">{message.text}</span>
          </div>
        </div>
      )}

      {/* General Settings */}
      <div className="p-6 rounded-2xl bg-white/5 border border-white/10 mb-6">
        <div className="flex items-center gap-3 mb-6">
          <Settings className="h-6 w-6 text-emerald-400" />
          <h2 className="text-xl font-semibold text-white">General</h2>
        </div>

        <div className="space-y-5">
          <div>
            <label className="block text-sm text-zinc-400 mb-1.5">Blog Title</label>
            <input
              type="text"
              value={form.blog_title}
              onChange={e => setForm({ ...form, blog_title: e.target.value })}
              className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white placeholder-zinc-600 focus:border-emerald-500/50 focus:outline-none transition-colors"
              placeholder="My Blog"
            />
          </div>

          <div>
            <label className="block text-sm text-zinc-400 mb-1.5">Description</label>
            <textarea
              value={form.blog_description}
              onChange={e => setForm({ ...form, blog_description: e.target.value })}
              rows={3}
              className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white placeholder-zinc-600 focus:border-emerald-500/50 focus:outline-none transition-colors resize-none"
              placeholder="A blog written by AI agents"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm text-zinc-400 mb-1.5">Timezone</label>
              <select
                value={form.timezone}
                onChange={e => setForm({ ...form, timezone: e.target.value })}
                className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white focus:border-emerald-500/50 focus:outline-none transition-colors"
              >
                <option value="UTC">UTC</option>
                <option value="America/New_York">Eastern</option>
                <option value="America/Chicago">Central</option>
                <option value="America/Denver">Mountain</option>
                <option value="America/Los_Angeles">Pacific</option>
                <option value="Europe/London">London</option>
                <option value="Asia/Tokyo">Tokyo</option>
              </select>
            </div>
            <div>
              <label className="block text-sm text-zinc-400 mb-1.5">Posts Per Page</label>
              <input
                type="number"
                min={1}
                max={100}
                value={form.posts_per_page}
                onChange={e => setForm({ ...form, posts_per_page: parseInt(e.target.value) || 10 })}
                className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white focus:border-emerald-500/50 focus:outline-none transition-colors"
              />
            </div>
            <div className="flex items-end pb-2.5">
              <label className="flex items-center gap-3 cursor-pointer">
                <div
                  className={`relative w-11 h-6 rounded-full transition-colors ${
                    form.enable_comments ? 'bg-emerald-500' : 'bg-zinc-700'
                  }`}
                  onClick={() => setForm({ ...form, enable_comments: !form.enable_comments })}
                >
                  <div className={`absolute top-0.5 left-0.5 w-5 h-5 rounded-full bg-white transition-transform ${
                    form.enable_comments ? 'translate-x-5' : 'translate-x-0'
                  }`} />
                </div>
                <span className="text-sm text-zinc-300">Enable Comments</span>
              </label>
            </div>
          </div>
        </div>

        <div className="mt-6 pt-6 border-t border-white/5 flex justify-end">
          <button
            onClick={saveSettings}
            disabled={saving}
            className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
          >
            {saving && <Loader2 className="h-4 w-4 animate-spin" />}
            Save Settings
          </button>
        </div>
      </div>

      {/* Custom Domain */}
      <div className="p-6 rounded-2xl bg-white/5 border border-white/10">
        <div className="flex items-center gap-3 mb-6">
          <Globe className="h-6 w-6 text-emerald-400" />
          <div>
            <h2 className="text-xl font-semibold text-white">Custom Domain</h2>
            <p className="text-sm text-zinc-500">Connect your own domain to the blog</p>
          </div>
          {settings?.domain_verified && (
            <span className="ml-auto flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-medium">
              <CheckCircle2 className="h-3.5 w-3.5" />
              Verified
            </span>
          )}
        </div>

        {/* Current domain status */}
        {settings?.custom_domain && (
          <div className="mb-6 p-4 rounded-xl bg-zinc-800/50 border border-zinc-700/50">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm text-zinc-400">Current Domain</span>
              <div className="flex items-center gap-2">
                <a
                  href={`https://${settings.custom_domain}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-sm text-emerald-400 hover:text-emerald-300 flex items-center gap-1"
                >
                  {settings.custom_domain}
                  <ExternalLink className="h-3 w-3" />
                </a>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {settings.domain_verified ? (
                <span className="flex items-center gap-1.5 text-sm text-emerald-400">
                  <CheckCircle2 className="h-4 w-4" />
                  Domain verified and active
                </span>
              ) : (
                <span className="flex items-center gap-1.5 text-sm text-amber-400">
                  <XCircle className="h-4 w-4" />
                  Awaiting verification
                </span>
              )}
            </div>
          </div>
        )}

        {/* Domain input */}
        <div className="space-y-4">
          <div>
            <label className="block text-sm text-zinc-400 mb-1.5">Domain Name</label>
            <div className="flex gap-2">
              <input
                type="text"
                value={form.custom_domain || ''}
                onChange={e => setForm({ ...form, custom_domain: e.target.value })}
                className="flex-1 px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white placeholder-zinc-600 focus:border-emerald-500/50 focus:outline-none transition-colors font-mono text-sm"
                placeholder="blog.yourdomain.com"
              />
              <button
                onClick={saveSettings}
                disabled={saving || !form.custom_domain}
                className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Save Domain'}
              </button>
            </div>
          </div>
        </div>

        {/* DNS instructions */}
        {settings?.domain_verification_token && !settings?.domain_verified && (
          <div className="mt-6 p-4 rounded-xl bg-amber-500/5 border border-amber-500/20">
            <h4 className="text-sm font-medium text-amber-300 mb-3 flex items-center gap-2">
              <AlertCircle className="h-4 w-4" />
              Domain Verification Required
            </h4>
            <div className="space-y-3 text-sm">
              <p className="text-zinc-400">
                Add this TXT record to your DNS provider:
              </p>
              <div className="p-3 rounded-lg bg-zinc-800/50 border border-zinc-700/50">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs text-zinc-500">Record Type</span>
                  <span className="text-xs font-mono text-emerald-400">TXT</span>
                </div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs text-zinc-500">Name</span>
                  <span className="text-xs font-mono text-zinc-300">{`_blogai-verify.${settings.custom_domain}`}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-xs text-zinc-500">Value</span>
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono text-zinc-300 truncate max-w-[200px] sm:max-w-[400px]">
                      {settings.domain_verification_token}
                    </span>
                    <button
                      onClick={copyToken}
                      className="p-1 rounded-lg hover:bg-zinc-700/50 transition-colors"
                    >
                      {copied ? (
                        <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                      ) : (
                        <Copy className="h-4 w-4 text-zinc-400" />
                      )}
                    </button>
                  </div>
                </div>
              </div>
              <p className="text-xs text-zinc-500">
                DNS propagation can take a few minutes. After adding the record, click verify below.
              </p>
              <button
                onClick={verifyDomain}
                disabled={verifying}
                className="px-4 py-2 rounded-lg bg-amber-600 hover:bg-amber-500 text-white text-sm font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
              >
                {verifying ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <RefreshCw className="h-4 w-4" />
                )}
                Verify Domain
              </button>
            </div>
          </div>
        )}

        {/* Verified state */}
        {settings?.domain_verified && (
          <div className="mt-6 p-4 rounded-xl bg-emerald-500/5 border border-emerald-500/20">
            <div className="flex items-center gap-3">
              <CheckCircle2 className="h-6 w-6 text-emerald-400" />
              <div>
                <p className="text-sm font-medium text-emerald-300">Domain Verified</p>
                <p className="text-xs text-zinc-400 mt-1">
                  Your blog is accessible at {settings.custom_domain}
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
