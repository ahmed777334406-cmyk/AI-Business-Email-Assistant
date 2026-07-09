"use client";

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://ai-business-email-assistant.onrender.com';

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState<string | null>(null);
  const [isError, setIsError] = useState(false);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setMessage('Signing in...');
    setIsError(false);

    try {
      const res = await fetch(`${API_URL}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json().catch(() => ({}));

      if (!res.ok) {
        throw new Error(data.detail || 'Unable to sign in right now.');
      }

      if (!data.access_token) {
        throw new Error('The backend did not return a token.');
      }

      localStorage.setItem('token', data.access_token);
      setMessage('Signed in successfully.');
      router.push('/dashboard');
    } catch (error) {
      setIsError(true);
      setMessage(error instanceof Error ? error.message : 'Sign in failed.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container main-shell">
      <div className="card" style={{ maxWidth: 480, margin: '0 auto' }}>
        <h2>Welcome back</h2>
        <p className="muted">Access your inbox automation workspace.</p>
        <form className="form mt" onSubmit={handleSubmit}>
          <input className="input" type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <input className="input" type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          <button className="btn btn-primary" type="submit" disabled={loading}>{loading ? 'Signing in...' : 'Sign in'}</button>
        </form>
        {message ? <div className={`alert ${isError ? 'alert-error' : 'alert-success'}`}>{message}</div> : null}
        <p className="small mt">Need an account? <Link href="/register">Create one</Link></p>
      </div>
    </main>
  );
}
