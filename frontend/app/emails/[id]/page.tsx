"use client";

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://ai-business-email-assistant.onrender.com';

export default function EmailDetailPage() {
  const params = useParams();
  const [email, setEmail] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token || !params.id) {
      setLoading(false);
      return;
    }

    fetch(`${API_URL}/emails/${params.id}`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then(async (res) => {
        if (!res.ok) throw new Error('Unable to load the selected email.');
        const data = await res.json();
        setEmail(data);
      })
      .catch(() => setError('That message could not be loaded.'))
      .finally(() => setLoading(false));
  }, [params.id]);

  return (
    <main className="container main-shell">
      <div className="card">
        <div className="pill">Email detail</div>
        {loading ? <p className="muted mt">Loading message…</p> : null}
        {error ? <div className="alert alert-error">{error}</div> : null}
        {!loading && !error ? (
          <>
            <h2>{email?.subject || 'Untitled message'}</h2>
            <p className="muted">{email?.sender || 'Unknown sender'}</p>
            <p style={{ lineHeight: 1.7 }}>{email?.body || email?.snippet || 'No content available.'}</p>
          </>
        ) : null}
      </div>
    </main>
  );
}
