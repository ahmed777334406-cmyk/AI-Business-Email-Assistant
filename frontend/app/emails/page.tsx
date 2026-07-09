"use client";

import Link from 'next/link';
import { useEffect, useState } from 'react';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://ai-business-email-assistant.onrender.com';

export default function EmailsPage() {
  const [emails, setEmails] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      setLoading(false);
      return;
    }

    fetch(`${API_URL}/emails`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then(async (res) => {
        if (!res.ok) throw new Error('Unable to load inbox.');
        const data = await res.json();
        setEmails(Array.isArray(data.items) ? data.items : []);
      })
      .catch(() => setError('We could not load your inbox right now.'))
      .finally(() => setLoading(false));
  }, []);

  return (
    <main className="container main-shell">
      <div className="card">
        <div className="pill">Inbox</div>
        <h2>Review and triage emails</h2>
        {loading ? <p className="muted mt">Loading inbox…</p> : null}
        {error ? <div className="alert alert-error">{error}</div> : null}
        {!loading && !error ? (
          emails.length > 0 ? (
            <table className="table">
              <thead>
                <tr><th>Subject</th><th>Sender</th><th>Status</th></tr>
              </thead>
              <tbody>
                {emails.map((email, index) => (
                  <tr key={email.id || index}>
                    <td><Link href={`/emails/${email.id || index}`}>{email.subject || 'Untitled'}</Link></td>
                    <td>{email.sender || 'Unknown'}</td>
                    <td>{email.status || 'Inbox'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="card mt" style={{ background: 'rgba(2,6,23,.4)' }}>
              <p className="muted">No emails in the inbox yet. Connect Gmail and sync your mailbox to populate this view.</p>
            </div>
          )
        ) : null}
      </div>
    </main>
  );
}
