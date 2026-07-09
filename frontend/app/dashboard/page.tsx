"use client";

import Link from 'next/link';
import { useEffect, useState } from 'react';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://ai-business-email-assistant.onrender.com';

export default function DashboardPage() {
  const [token, setToken] = useState<string | null>(null);
  const [emails, setEmails] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const storedToken = localStorage.getItem('token');
    setToken(storedToken);
    if (!storedToken) {
      setLoading(false);
      return;
    }

    fetch(`${API_URL}/emails`, {
      headers: { Authorization: `Bearer ${storedToken}` },
    })
      .then(async (res) => {
        if (!res.ok) throw new Error('Unable to load emails.');
        const data = await res.json();
        setEmails(Array.isArray(data.items) ? data.items : []);
      })
      .catch(() => setError('We could not load your email activity right now.'))
      .finally(() => setLoading(false));
  }, []);

  return (
    <main className="container main-shell">
      <div className="nav-inner" style={{ padding: 0, marginBottom: '1rem' }}>
        <div>
          <div className="pill">Workspace overview</div>
          <h2 style={{ margin: 0 }}>Your AI email command center</h2>
        </div>
        <div className="nav-links">
          <Link href="/gmail">Connect Gmail</Link>
          <Link href="/settings">Settings</Link>
        </div>
      </div>

      <div className="grid grid-2">
        <div className="card">
          <h3>Quick actions</h3>
          <div className="grid" style={{ marginTop: '.8rem' }}>
            <Link href="/gmail" className="btn btn-primary">Connect Gmail</Link>
            <Link href="/emails" className="btn btn-secondary">Review messages</Link>
          </div>
          <p className="muted mt">Signed in: {token ? 'Yes' : 'No'}</p>
        </div>
        <div className="card">
          <h3>Latest updates</h3>
          <p className="muted">Your inbox sync status and AI suggestions appear here once your account is connected.</p>
        </div>
      </div>

      <div className="card mt">
        <h3>Recent email activity</h3>
        {loading ? <p className="muted mt">Loading inbox…</p> : null}
        {error ? <div className="alert alert-error">{error}</div> : null}
        {!loading && !error ? (
          <table className="table">
            <thead>
              <tr><th>Subject</th><th>Status</th><th>From</th></tr>
            </thead>
            <tbody>
              {emails.length > 0 ? emails.slice(0, 5).map((email, index) => (
                <tr key={email.id || index}>
                  <td><Link href={`/emails/${email.id || index}`}>{email.subject || 'Untitled'}</Link></td>
                  <td>{email.status || 'Inbox'}</td>
                  <td>{email.sender || 'Unknown'}</td>
                </tr>
              )) : <tr><td colSpan={3} className="muted">No email data yet.</td></tr>}
            </tbody>
          </table>
        ) : null}
      </div>
    </main>
  );
}
