# Frontend Architecture

## Overview

The frontend is a Next.js application using the App Router. It is responsible for all user-facing interactions: authentication, resume upload, job description submission, and analysis results display.

The frontend is a pure consumer of the FastAPI backend. It contains no business logic, no AI processing, and no direct database access.

---

## Project Structure

```
apps/web/
├── app/                          # Next.js App Router
│   ├── layout.tsx                # Root layout (fonts, providers)
│   ├── page.tsx                  # Landing page (public)
│   │
│   ├── (auth)/                   # Auth route group (no sidebar)
│   │   ├── login/
│   │   │   └── page.tsx
│   │   └── register/
│   │       └── page.tsx
│   │
│   ├── (dashboard)/              # Authenticated route group
│   │   ├── layout.tsx            # Dashboard shell (sidebar, topbar)
│   │   ├── dashboard/
│   │   │   └── page.tsx          # Overview / recent analyses
│   │   ├── resumes/
│   │   │   ├── page.tsx          # Resume list
│   │   │   ├── upload/
│   │   │   │   └── page.tsx      # Upload form
│   │   │   └── [id]/
│   │   │       └── page.tsx      # Single resume detail
│   │   ├── analyses/
│   │   │   ├── page.tsx          # Analysis history list
│   │   │   ├── new/
│   │   │   │   └── page.tsx      # Create new analysis (select resume + paste JD)
│   │   │   └── [id]/
│   │   │       └── page.tsx      # Analysis dashboard (main output)
│   │   └── settings/
│   │       └── page.tsx          # Account settings, data deletion
│   │
│   └── api/                      # Next.js API routes (auth token proxy only)
│       └── auth/[...nextauth]/
│           └── route.ts
│
├── components/
│   ├── ui/                       # shadcn/ui base components (button, card, etc.)
│   ├── layout/                   # Shell components (sidebar, topbar, breadcrumbs)
│   ├── resume/
│   │   ├── ResumeUploader.tsx
│   │   ├── ResumeVersionList.tsx
│   │   └── ResumeCard.tsx
│   ├── analysis/
│   │   ├── AnalysisDashboard.tsx  # Main analysis output view
│   │   ├── AlignmentSummary.tsx   # Per-category alignment bars
│   │   ├── SkillMatchTable.tsx    # Evidence table
│   │   ├── GapList.tsx            # Prioritised gap display
│   │   ├── RecommendationPanel.tsx
│   │   └── GapDetailDrawer.tsx    # Drill-down for a single gap
│   ├── jobs/
│   │   ├── JobDescriptionInput.tsx
│   │   └── JobProfilePreview.tsx
│   └── shared/
│       ├── LoadingSpinner.tsx
│       ├── StatusBadge.tsx
│       ├── EmptyState.tsx
│       └── ErrorBoundary.tsx
│
├── lib/
│   ├── api/                      # API client functions
│   │   ├── client.ts             # Fetch wrapper (auth headers, error handling)
│   │   ├── resumes.ts
│   │   ├── analyses.ts
│   │   └── jobs.ts
│   ├── hooks/
│   │   ├── useAnalysisStatus.ts  # Polls analysis job status
│   │   ├── useResumes.ts
│   │   └── useAuth.ts
│   └── utils/
│       ├── formatters.ts
│       └── validators.ts
│
├── types/
│   └── index.ts                  # Shared TypeScript interfaces (mirrors backend schemas)
│
├── public/
├── tailwind.config.ts
├── next.config.ts
└── tsconfig.json
```

---

## Routing Strategy

Next.js App Router with route groups:

| Route Group   | Behaviour                                        | Layout                |
| ------------- | ------------------------------------------------ | --------------------- |
| `(auth)`      | Public — redirect to dashboard if authenticated  | Minimal (no nav)      |
| `(dashboard)` | Protected — redirect to login if unauthenticated | Full sidebar + topbar |

Route protection is handled in the dashboard layout via a server-side auth check. Unauthenticated requests are redirected before rendering.

---

## Server vs Client Components

| Component Type                     | Used For                                                    |
| ---------------------------------- | ----------------------------------------------------------- |
| Server Components (default)        | Page shells, initial data fetching, SEO-sensitive content   |
| Client Components (`"use client"`) | Interactive elements: forms, polling hooks, drawers, modals |

Rules:

- Data fetching in server components whenever possible (no loading state required)
- Client components only at the leaf level of the component tree
- Never fetch from the browser directly to the LLM/AI service — all AI goes through the backend API

---

## API Client

A thin fetch wrapper with consistent error handling and auth header injection:

```typescript
// lib/api/client.ts
export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${getAccessToken()}`,
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json();
    throw new ApiError(error.error, error.message, response.status);
  }

  return response.json() as Promise<T>;
}
```

All API functions are typed against the shared `types/index.ts` interfaces, which mirror the backend Pydantic schemas.

---

## Analysis Status Polling

Analysis jobs are asynchronous. The frontend polls for completion:

```typescript
// lib/hooks/useAnalysisStatus.ts
export function useAnalysisStatus(analysisId: string) {
  const [status, setStatus] = useState<AnalysisStatus>("pending");

  useEffect(() => {
    if (status === "complete" || status === "failed") return;

    const interval = setInterval(async () => {
      const result = await getAnalysisStatus(analysisId);
      setStatus(result.status);
    }, 2000); // poll every 2 seconds

    return () => clearInterval(interval);
  }, [analysisId, status]);

  return status;
}
```

Polling stops when status reaches `complete` or `failed`.

---

## Analysis Dashboard Layout

The main output page is the product's core UI:

```
┌─────────────────────────────────────────────────────────────┐
│  TARGET ROLE: Machine Learning Engineer (Senior)            │
│  Resume: my-resume-v2.pdf                                   │
├────────────────────────┬────────────────────────────────────┤
│  Alignment Summary     │  Priority Gaps                     │
│                        │                                    │
│  Technical Skills 78%  │  HIGH                              │
│  ████████████░░░░      │  1. Docker — No evidence           │
│                        │  2. AWS — No evidence              │
│  Experience      65%   │                                    │
│  ████████░░░░░░░       │  MEDIUM                            │
│                        │  3. Model deployment — Depth gap   │
│  Projects        88%   │  4. CI/CD — Under-represented      │
│  ██████████████░       │                                    │
│                        │  LOW                               │
│  Education      100%   │  5. Improve project descriptions   │
│  ████████████████      │                                    │
├────────────────────────┴────────────────────────────────────┤
│  Skill Evidence Table                                       │
│                                                             │
│  Python        ████████████████  Strong    ✓ Evidence       │
│  Machine Learning ████████████   Strong    ✓ Evidence       │
│  SQL           ████████░░░░░░    Moderate  ~ Via PostgreSQL │
│  Docker        ░░░░░░░░░░░░░░    Missing   ✗ No evidence    │
│  AWS           ░░░░░░░░░░░░░░    Missing   ✗ No evidence    │
└─────────────────────────────────────────────────────────────┘
```

Clicking any skill or gap opens a drawer with the full explanation, evidence source, and recommendation.

---

## Design System

Built on **shadcn/ui** components with **Tailwind CSS** customisation.

| Component Library     | Rationale                                           |
| --------------------- | --------------------------------------------------- |
| shadcn/ui             | Copy-owned components — not a black-box dependency  |
| Tailwind CSS          | Utility-first, consistent spacing and colour system |
| Radix UI (via shadcn) | Accessible primitives (dialogs, drawers, dropdowns) |
| Lucide React          | Icon set                                            |

Colour strategy:

- Neutral base palette
- Evidence strength colours: green (strong), amber (moderate), orange (partial), red (missing)
- No "good/bad" framing on overall scores — only evidence-level indicators

---

## Accessibility

- Keyboard navigation for all interactive elements
- ARIA labels on icon-only buttons
- Screen reader support via Radix UI primitives
- Sufficient colour contrast ratios (WCAG 2.1 AA)
- Focus management in drawers and modals

---

## Environment Configuration

```
NEXT_PUBLIC_API_URL=https://api.siramap.com   # Backend API base URL
NEXT_PUBLIC_APP_URL=https://siramap.com       # Used for redirects
```

No secrets in the frontend. API keys live exclusively on the backend.

---

## Related Documents

- [`system-architecture.md`](./system-architecture.md) — how frontend fits into the overall system
- [`backend-architecture.md`](./backend-architecture.md) — API the frontend consumes
- [`../02-requirements/functional-requirements.md`](../02-requirements/functional-requirements.md) — DASH requirements
