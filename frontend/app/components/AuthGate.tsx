"use client";

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

const publicPaths = ['/', '/login', '/register', '/privacy', '/terms'];

export default function AuthGate({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [ready, setReady] = useState(false);
  const [token, setToken] = useState<string | null>(null);

  useEffect(() => {
    if (typeof window === 'undefined') return;

    const stored = window.localStorage.getItem('token');
    setToken(stored);

    if (!stored && !publicPaths.includes(pathname || '/')) {
      router.replace('/login');
      return;
    }

    setReady(true);
  }, [pathname, router]);

  const logout = () => {
    window.localStorage.removeItem('token');
    router.push('/login');
  };

  const isPublic = publicPaths.includes(pathname || '/');

  if (!ready && !isPublic) {
    return (
      <div className="container main-shell">
        <div className="card">Loading your workspace…</div>
      </div>
    );
  }

  if (isPublic) {
    return <div className="page-shell">{children}</div>;
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <div className="brand">AI Business Email Assistant</div>
          <p className="muted" style={{ marginTop: '.4rem' }}>Inbox operations, simplified.</p>
        </div>
        <nav className="sidebar-nav">
          <Link href="/dashboard" className={pathname === '/dashboard' ? 'active' : ''}>Dashboard</Link>
          <Link href="/gmail" className={pathname === '/gmail' ? 'active' : ''}>Gmail</Link>
          <Link href="/emails" className={pathname === '/emails' ? 'active' : ''}>Emails</Link>
          <Link href="/settings" className={pathname === '/settings' ? 'active' : ''}>Settings</Link>
        </nav>
        <button className="btn btn-secondary" onClick={logout}>Logout</button>
      </aside>
      <main className="content-shell">{children}</main>
    </div>
  );
}
