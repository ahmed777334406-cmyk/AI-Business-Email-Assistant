import Link from 'next/link';

const features = [
  'Draft polished business replies instantly',
  'Sync your Gmail inbox and triage messages',
  'Keep every account and team workspace separate',
];

export default function HomePage() {
  return (
    <main>
      <nav>
        <div className="container nav-inner">
          <div className="brand">AI Business Email Assistant</div>
          <div className="nav-links">
            <Link href="/login">Login</Link>
            <Link href="/register">Create account</Link>
          </div>
        </div>
      </nav>
      <section className="container hero">
        <div>
          <span className="pill">AI-powered inbox operations</span>
          <h1 style={{ fontSize: '3rem', lineHeight: 1.1, margin: '0 0 1rem' }}>Make every customer email feel handled.</h1>
          <p className="muted" style={{ fontSize: '1.1rem', maxWidth: 620 }}>
            Connect your Gmail workspace, review your inbox, and let AI draft professional replies with your tone and policy in mind.
          </p>
          <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', marginTop: '1.2rem' }}>
            <Link href="/register" className="btn btn-primary">Start free</Link>
            <Link href="/dashboard" className="btn btn-secondary">View demo</Link>
          </div>
        </div>
        <div className="card">
          <h3>What the assistant does</h3>
          <ul className="muted">
            {features.map((item) => (
              <li key={item} style={{ marginBottom: '.6rem' }}>{item}</li>
            ))}
          </ul>
          <div className="mt">
            <div className="small">Live backend</div>
            <div style={{ fontWeight: 700, marginTop: '.3rem' }}>https://ai-business-email-assistant.onrender.com</div>
          </div>
        </div>
      </section>
    </main>
  );
}
