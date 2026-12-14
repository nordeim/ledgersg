# LedgerSG — Web Frontend

The Next.js (App Router) frontend of [LedgerSG](../../README.md), the
double-entry accounting platform for Singapore SMBs: React 19 +
TailwindCSS 4 + Shadcn/ui, JWT auth against the Django backend
(`apps/backend`), IRAS GST F5 filing surfaces, InvoiceNow/Peppol
sending, and an Illuminated-Carbon neo-brutalist design system.

## The canonical commands

```bash
npm run dev            # the dev server (needs the Django backend on :8000 + Redis)
npm run typecheck      # tsc --noEmit (0 errors is the standing gate)
npm test               # vitest (unit + integration — 160 files)
npm run test:e2e       # playwright (backend-less specs skip-with-reason)
npm run test:e2e:full  # the full live matrix (needs the backend + E2E_DEMO_* trio)
```

## The environment

Copy `apps/web/.env.example` to `.env.local` — the LIVE variables are
`NEXT_PUBLIC_API_URL` (the backend URL) and `NEXT_OUTPUT_MODE`
(`standalone` — the only production path). See `STARTUP_GUIDE.md`
for the modes and `docs/DEPLOYMENT.md` for the full deployment walk.

## The live docs

- [docs/DEPLOYMENT.md](../../docs/DEPLOYMENT.md) — the step-by-step
  deployment guide (frontend + backend, from `git clone`)
- [README.md](../../README.md) — the project root (the status table +
  the architecture map)
- [docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md](../../docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md)
  — the dev-sandbox environment walk
