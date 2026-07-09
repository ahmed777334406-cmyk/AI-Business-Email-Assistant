"use client";

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://ai-business-email-assistant.onrender.com';

export default function RegisterPage() {
  const router = useRouter();
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState<string | null>(null);
  const [isError, setIsError] = useState(false);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setMessage('Creating workspace...');
    setIsError(false);

    try {
      const res = await fetch(`${API_URL}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password }),
      });
      const data = await res.json().catch(() => ({}));

      if (!res.ok) {
        throw new Error(data.detail || 'Registration failed.');
      }

      if (data.access_token) {
        localStorage.setItem('token', data.access_token);
        setMessage('Account created successfully.');
        router.push('/dashboard');
      } else {
        setMessage('Account created. Please sign in.');
        router.push('/login');
      }
    } catch (error) {
      setIsError(true);
      setMessage(error instanceof Error ? error.message : 'Registration failed.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container main-shell">
      <div className="card" style={{ maxWidth: 520, margin: '0 auto' }}>
        <h2>Create your workspace</h2>
        <p className="muted">Launch your AI email assistant in minutes.</p>
        <form className="form mt" onSubmit={handleSubmit}>
          <input className="input" placeholder="Full name" value={name} onChange={(e) => setName(e.target.value)} required />
          <input className="input" type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <input className="input" type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          <button className="btn btn-primary" type="submit" disabled={loading}>{loading ? 'Creating account...' : 'Create account'}</button>
        </form>
        {message ? <div className={`alert ${isError ? 'alert-error' : 'alert-success'}`}>{message}</div> : null}
        <p className="small mt">Already have an account? <Link href="/login">Log in</Link></p>
      </div>
    </main>
  );
}
