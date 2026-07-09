# AI Business Email Assistant Frontend

This frontend provides a polished SaaS-style experience for the existing FastAPI backend.

## Local development

1. Install Node.js 18+.
2. Copy `.env.example` to `.env.local` and confirm the API URL.
3. Run `npm install`.
4. Run `npm run dev`.

## Production build

```bash
npm install
npm run build
```

## Deploy to Vercel

1. Create a Vercel project from this folder.
2. Set the environment variable `NEXT_PUBLIC_API_URL=https://ai-business-email-assistant.onrender.com`.
3. Deploy.
