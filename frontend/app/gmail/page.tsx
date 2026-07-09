"use client";

import { useEffect, useState } from 'react';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://ai-business-email-assistant.onrender.com';

export default function GmailPage() {
  const [token, setToken] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [connected, setConnected] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const storedToken = localStorage.getItem('token');
    setToken(storedToken);
    if (!storedToken) {
      setLoading(false);
      return;
    }

    fetch(`${API_URL}/gmail/status`, {
      headers: { Authorization: `Bearer ${storedToken}` },
    })
      .then(async (res) => {
        if (!res.ok) throw new Error('Unable to check Gmail status.');
        const data = await res.json();
        setConnected(Boolean(data.connected));
      })
      .catch(() => setStatusMessage('Unable to verify Gmail connection.'))
      .finally(() => setLoading(false));
  }, []);

  async function connectGmail() {
    if (!token) {
      setStatusMessage('Please sign in first.');
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/gmail/connect`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || 'Unable to start Gmail connection.');
      if (data.authorization_url) {
        window.location.href = data.authorization_url;
        return;
      }
      setStatusMessage('Connection flow started.');
    } catch (error) {
      setStatusMessage(error instanceof Error ? error.message : 'Unable to connect Gmail.');
    } finally {
      setLoading(false);
    }
  }

  async function syncGmail() {
    if (!token) {
      setStatusMessage('Please sign in first.');
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/gmail/sync`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || 'Unable to sync Gmail.');
      setStatusMessage(`Sync completed. ${data.synced ? 'Messages were synced.' : 'No new mail found.'}`);
    } catch (error) {
      setStatusMessage(error instanceof Error ? error.message : 'Sync failed.');
    } finally {
      setLoading(false);
    }
  }

  async function disconnectGmail() {
    if (!token) {
      setStatusMessage('Please sign in first.');
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/gmail/disconnect`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || 'Unable to disconnect Gmail.');
      setConnected(false);
      setStatusMessage('Gmail disconnected.');
    } catch (error) {
      setStatusMessage(error instanceof Error ? error.message : 'Disconnect failed.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container main-shell">
      <div className="card" style={{ maxWidth: 720 }}>
        <div className="pill">Gmail integration</div>
        <h2>Connect your inbox securely</h2>
        <p className="muted">Connect Google Workspace to enable inbox sync and future AI reply workflows.</p>
        <div className="card mt" style={{ background: 'rgba(2,6,23,.4)' }}>
          <div><strong>Status:</strong> {loading ? 'Checking...' : connected ? 'Connected' : 'Not connected'}</div>
          <div className="muted mt">Use the buttons below to connect, sync, or disconnect your Gmail account.</div>
        </div>
        <div className="grid grid-2 mt">
          <button className="btn btn-primary" onClick={connectGmail} disabled={loading}>Connect Gmail</button>
          <button className="btn btn-secondary" onClick={syncGmail} disabled={loading || !connected}>Sync inbox</button>
          <button className="btn btn-secondary" onClick={disconnectGmail} disabled={loading || !connected}>Disconnect</button>
        </div>
        {statusMessage ? <div className={`alert ${connected ? 'alert-success' : 'alert-error'}`}>{statusMessage}</div> : null}
      </div>
    </main>
  );
}
