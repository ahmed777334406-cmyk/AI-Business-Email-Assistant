"use client";

import { useEffect, useState } from 'react';

export default function SettingsPage() {
  const [apiUrl, setApiUrl] = useState(process.env.NEXT_PUBLIC_API_URL || 'https://ai-business-email-assistant.onrender.com');
  const [status, setStatus] = useState('');

  useEffect(() => {
    setApiUrl(process.env.NEXT_PUBLIC_API_URL || 'https://ai-business-email-assistant.onrender.com');
  }, []);

  function saveSettings() {
    localStorage.setItem('apiUrl', apiUrl);
    setStatus('Settings saved locally.');
  }

  return (
    <main className="container main-shell">
      <div className="card" style={{ maxWidth: 620 }}>
        <div className="pill">Settings</div>
        <h2>Configure your workspace</h2>
        <p className="muted">The app defaults to the production backend, but you can adjust the API endpoint here.</p>
        <div className="form mt">
          <input className="input" value={apiUrl} onChange={(e) => setApiUrl(e.target.value)} />
          <button className="btn btn-primary" onClick={saveSettings}>Save</button>
        </div>
        {status ? <p className="small mt">{status}</p> : null}
      </div>
    </main>
  );
}
