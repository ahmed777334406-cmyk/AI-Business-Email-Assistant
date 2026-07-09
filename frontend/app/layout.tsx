import './globals.css';
import type { Metadata } from 'next';
import AuthGate from './components/AuthGate';

export const metadata: Metadata = {
  title: 'AI Business Email Assistant',
  description: 'Turn inbox chaos into calm, automated workflows.',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <AuthGate>{children}</AuthGate>
      </body>
    </html>
  );
}
