/**
 * / — Home / Workspace dashboard
 *
 * Phase 0 stub: all Puter KV / FS / AI calls removed.
 * - Authenticated users see the dashboard (empty state until Phase 4 wires real data)
 * - Unauthenticated users see the LandingPage
 *
 * TODO Phase 4: replace stubbed analyses with GET /api/analyses
 */

import { useState, type CSSProperties, type ReactNode } from "react";
import type { Route } from "./+types/home";
import { Link, useNavigate } from "react-router";
import { useAuth } from "~/lib/auth";
import RequireAuth from "~/components/RequireAuth";

// ── Types ──────────────────────────────────────────────────────────────────

type WorkspacePage = "Overview" | "My analyses" | "My resumes" | "Settings";
type SignalKey = "ATS" | "toneAndStyle" | "content" | "structure" | "skills";
type SignalTip = { type: "good" | "improve"; tip: string };
type Signal = { key: SignalKey; label: string; score: number; tips: SignalTip[] };

/** Stub type — will come from GET /api/analyses in Phase 4 */
type SavedAnalysis = {
  id: string;
  companyName: string;
  jobTitle: string;
  resumeName: string;
  resumePath: string;
  imagePath: string;
  createdAt?: string;
  feedback: Feedback | null;
};

type IconName =
  | "overview" | "analyses" | "resumes" | "settings" | "sparkle" | "lock"
  | "shield" | "chevron" | "chevron-right" | "arrow" | "arrow-up-right"
  | "plus" | "more" | "menu" | "search" | "check" | "profile";

const navigation: { label: WorkspacePage; icon: IconName }[] = [
  { label: "Overview", icon: "overview" },
  { label: "My analyses", icon: "analyses" },
  { label: "My resumes", icon: "resumes" },
  { label: "Settings", icon: "settings" },
];

// ── Meta ──────────────────────────────────────────────────────────────────

export function meta({}: Route.MetaArgs) {
  return [
    { title: "SiraMap · Career clarity, grounded in evidence" },
    {
      name: "description",
      content:
        "Explore your next move with evidence-based resume analysis.",
    },
  ];
}

// ── Root route ─────────────────────────────────────────────────────────────

export default function Home() {
  const { status } = useAuth();

  // Show landing page for unauthenticated users
  if (status === "unauthenticated") return <LandingPage />;

  // Guard handles checking / error / authenticated states
  return (
    <RequireAuth>
      <Dashboard />
    </RequireAuth>
  );
}

// ── Dashboard ─────────────────────────────────────────────────────────────

function Dashboard() {
  const { user, logout } = useAuth();
  const [page, setPage] = useState<WorkspacePage>("Overview");
  const [isMobileNavOpen, setIsMobileNavOpen] = useState(false);
  const [selectedAnalysis, setSelectedAnalysis] = useState<SavedAnalysis | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  /**
   * Phase 0: empty analyses — no Puter KV calls.
   * Phase 4 will replace this with: GET /api/analyses
   */
  const analyses: SavedAnalysis[] = [];
  const isLoading = false;

  const userName = user?.name?.trim() || user?.email || "Your workspace";
  const firstName = userName.split(/\s+/)[0] || "there";
  const initials = getInitials(userName);
  const resumeCount = new Set(analyses.map((a) => a.resumePath)).size;
  const scoredAnalyses = analyses.filter((a) => a.feedback);
  const averageScore =
    scoredAnalyses.length
      ? Math.round(
          scoredAnalyses.reduce((s, a) => s + (a.feedback?.overallScore ?? 0), 0) /
            scoredAnalyses.length,
        )
      : null;
  const latestAnalysis = analyses[0];

  const filteredAnalyses = searchQuery.trim()
    ? analyses.filter((a) =>
        `${a.companyName} ${a.jobTitle} ${a.resumeName}`
          .toLowerCase()
          .includes(searchQuery.toLowerCase()),
      )
    : analyses;

  const navigateTo = (next: WorkspacePage) => {
    setPage(next);
    setIsMobileNavOpen(false);
    setSearchQuery("");
  };

  return (
    <div className="workspace-shell">
      {/* ── Sidebar ── */}
      <aside
        className={`workspace-sidebar${isMobileNavOpen ? " workspace-sidebar--open" : ""}`}
      >
        <Link className="workspace-brand" to="/" aria-label="SiraMap home">
          <span className="brand-mark" aria-hidden="true">
            <span /><span /><span />
          </span>
          <span className="brand-name">SiraMap</span>
        </Link>

        <div className="workspace-switcher">
          <span className="workspace-switcher-icon">
            <Icon name="overview" size={16} />
          </span>
          <span className="workspace-switcher-copy">
            <small>YOUR WORKSPACE</small>
            <strong>Personal space</strong>
          </span>
          <Icon name="chevron" size={15} />
        </div>

        <span className="workspace-nav-label">WORKSPACE</span>
        <nav className="workspace-nav" aria-label="Workspace navigation">
          {navigation.map(({ label, icon }) => (
            <button
              key={label}
              type="button"
              aria-current={page === label ? "page" : undefined}
              className={`workspace-nav-item${page === label ? " is-active" : ""}`}
              onClick={() => navigateTo(label)}
            >
              <Icon name={icon} size={18} />
              <span>{label}</span>
              {label === "My analyses" && analyses.length > 0 && (
                <span className="workspace-nav-count">{analyses.length}</span>
              )}
            </button>
          ))}
        </nav>

        <div className="workspace-sidebar-bottom">
          <div className="workspace-privacy">
            <span className="workspace-privacy-icon">
              <Icon name="lock" size={16} />
            </span>
            <div>
              <strong>Your data stays yours.</strong>
              <p>Your resume is never shared with employers.</p>
              <button type="button" onClick={() => navigateTo("Settings")}>
                Privacy settings <Icon name="arrow" size={13} />
              </button>
            </div>
          </div>
          <button
            className="workspace-profile"
            onClick={() => navigateTo("Settings")}
            type="button"
          >
            <span>
              <strong>{userName}</strong>
              <small>{user?.email ?? "Personal account"}</small>
            </span>
            <Icon name="more" size={18} />
          </button>
        </div>
      </aside>

      {/* ── Mobile scrim ── */}
      {isMobileNavOpen && (
        <button
          aria-label="Close navigation"
          className="workspace-scrim"
          onClick={() => setIsMobileNavOpen(false)}
          type="button"
        />
      )}

      {/* ── Main area ── */}
      <main className="workspace-main">
        <header className="workspace-topbar">
          <div className="workspace-topbar-left">
            <button
              aria-label="Open navigation"
              className="workspace-icon-button workspace-menu-button"
              onClick={() => setIsMobileNavOpen(true)}
              type="button"
            >
              <Icon name="menu" size={19} />
            </button>
            <div className="workspace-breadcrumb">
              <span>Workspace</span>
              <Icon name="chevron-right" size={14} />
              <strong>{page}</strong>
            </div>
          </div>
          <div className="workspace-topbar-actions">
            <span className="workspace-date">Your private career map</span>
            <button
              className="workspace-topbar-avatar"
              onClick={() => navigateTo("Settings")}
              type="button"
              aria-label="Open account settings"
            >
              <ProfileAvatar
                avatarUrl={user?.avatar_url ?? null}
                className="workspace-topbar-avatar-content"
                name={userName}
              />
            </button>
          </div>
        </header>

        <div className="workspace-content">
          {page === "Overview" && (
            <Overview
              analysisCount={analyses.length}
              analyses={analyses}
              averageScore={averageScore}
              isLoading={isLoading}
              firstName={firstName}
              latestAnalysis={latestAnalysis}
              onOpenAnalysis={setSelectedAnalysis}
              onNavigate={navigateTo}
              resumeCount={resumeCount}
            />
          )}
          {page === "My analyses" && (
            <AnalysesPage
              analyses={filteredAnalyses}
              isLoading={isLoading}
              onOpenAnalysis={setSelectedAnalysis}
              onSearchChange={setSearchQuery}
              searchQuery={searchQuery}
            />
          )}
          {page === "My resumes" && (
            <ResumesPage
              analyses={analyses}
              isLoading={isLoading}
              onOpenAnalysis={setSelectedAnalysis}
            />
          )}
          {page === "Settings" && (
            <SettingsPage onSignOut={logout} />
          )}
        </div>

        <footer className="workspace-footer">
          <span>Evidence-based career clarity, grounded in your experience.</span>
          <span className="workspace-footer-copyright">© 2026 SiraMap</span>
        </footer>
      </main>

      {selectedAnalysis && (
        <AnalysisDialog
          analysis={selectedAnalysis}
          onClose={() => setSelectedAnalysis(null)}
        />
      )}
    </div>
  );
}

// ── Overview page ──────────────────────────────────────────────────────────

function Overview({
  analysisCount, analyses, averageScore, firstName, isLoading, latestAnalysis,
  onOpenAnalysis, onNavigate, resumeCount,
}: {
  analysisCount: number;
  analyses: SavedAnalysis[];
  averageScore: number | null;
  firstName: string;
  isLoading: boolean;
  latestAnalysis: SavedAnalysis | undefined;
  onOpenAnalysis: (a: SavedAnalysis) => void;
  onNavigate: (p: WorkspacePage) => void;
  resumeCount: number;
}) {
  return (
    <>
      <section className="workspace-welcome">
        <div>
          <div className="workspace-eyebrow"><span /> YOUR CAREER, IN CONTEXT</div>
          <h1>Welcome back, {firstName}<span className="workspace-wave">✳</span></h1>
          <p>A clearer picture of where you stand — and what to do next.</p>
        </div>
        <Link className="workspace-button workspace-button-primary" to="/upload">
          <Icon name="plus" size={17} /> Start an analysis
        </Link>
      </section>

      <section aria-label="Workspace summary" className="workspace-stats">
        <StatCard label="Saved analyses" value={isLoading ? "—" : String(analysisCount)} icon="analyses" />
        <StatCard label="Resumes mapped" value={isLoading ? "—" : String(resumeCount)} icon="resumes" />
        <StatCard label="Average signal" value={averageScore === null ? "—" : `${averageScore}/100`} icon="sparkle" />
      </section>

      {isLoading ? (
        <div className="workspace-empty workspace-loading" role="status">
          Loading your workspace…
        </div>
      ) : latestAnalysis ? (
        <>
          <section className="workspace-section-heading">
            <div>
              <span className="workspace-eyebrow-text">YOUR LATEST READOUT</span>
              <h2>Start with what matters</h2>
            </div>
            <button
              className="workspace-text-link"
              onClick={() => onNavigate("My analyses")}
              type="button"
            >
              View all analyses <Icon name="arrow" size={15} />
            </button>
          </section>
          <AnalysisList
            analyses={analyses}
            isLoading={false}
            onOpenAnalysis={onOpenAnalysis}
            limit={4}
          />
        </>
      ) : (
        <section className="workspace-empty">
          <span className="workspace-empty-icon"><Icon name="sparkle" size={21} /></span>
          <span className="workspace-eyebrow-text">YOUR FIRST CAREER MAP</span>
          <h2>Start with a role you care about.</h2>
          <p>
            Upload a resume and add a real job description. We'll turn the match
            into clear, practical feedback.
          </p>
          <Link className="workspace-button workspace-button-primary" to="/upload">
            <Icon name="plus" size={16} /> Map an opportunity
          </Link>
        </section>
      )}
    </>
  );
}

function StatCard({ label, value, icon }: { label: string; value: string; icon: IconName }) {
  return (
    <article className="workspace-stat-card">
      <span className="workspace-stat-icon"><Icon name={icon} size={17} /></span>
      <span>
        <small>{label}</small>
        <strong>{value}</strong>
      </span>
    </article>
  );
}

// ── Analyses page ──────────────────────────────────────────────────────────

function AnalysesPage({
  analyses, isLoading, onOpenAnalysis, onSearchChange, searchQuery,
}: {
  analyses: SavedAnalysis[];
  isLoading: boolean;
  onOpenAnalysis: (a: SavedAnalysis) => void;
  onSearchChange: (q: string) => void;
  searchQuery: string;
}) {
  return (
    <>
      <section className="workspace-page-title">
        <div>
          <span className="workspace-eyebrow-text">YOUR ROLE EXPLORATIONS</span>
          <h1>My analyses</h1>
          <p>Keep your job-specific insights in one place.</p>
        </div>
        <Link className="workspace-button workspace-button-primary" to="/upload">
          <Icon name="plus" size={17} /> Start an analysis
        </Link>
      </section>
      <div className="workspace-list-toolbar">
        <span>
          {isLoading
            ? "Loading…"
            : `${analyses.length} ${analyses.length === 1 ? "analysis" : "analyses"}`}
        </span>
        <label className="workspace-search">
          <Icon name="search" size={16} />
          <input
            aria-label="Search analyses"
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Find a role or company…"
            value={searchQuery}
          />
          {searchQuery && (
            <button aria-label="Clear search" onClick={() => onSearchChange("")} type="button">
              ×
            </button>
          )}
        </label>
      </div>
      <AnalysisList analyses={analyses} isLoading={isLoading} onOpenAnalysis={onOpenAnalysis} />
    </>
  );
}

function AnalysisList({
  analyses, isLoading, limit, onOpenAnalysis,
}: {
  analyses: SavedAnalysis[];
  isLoading: boolean;
  limit?: number;
  onOpenAnalysis: (a: SavedAnalysis) => void;
}) {
  const rows = limit ? analyses.slice(0, limit) : analyses;

  if (isLoading) {
    return <div className="workspace-empty workspace-loading" role="status">Loading…</div>;
  }
  if (!rows.length) {
    return (
      <div className="workspace-empty workspace-list-empty">
        <span className="workspace-empty-icon"><Icon name="search" size={20} /></span>
        <h2>{analyses.length ? "No matching analyses" : "No analyses yet"}</h2>
        <p>
          {analyses.length
            ? "Try another company or role."
            : "Your completed role maps will appear here."}
        </p>
      </div>
    );
  }

  return (
    <section className="workspace-card workspace-analysis-list" aria-label="Saved analyses">
      <div className="workspace-list-header">
        <span>ROLE</span><span>RESUME</span><span>DATE</span><span>SIGNAL</span><span />
      </div>
      {rows.map((a) => (
        <button
          key={a.id}
          className="workspace-analysis-row"
          onClick={() => onOpenAnalysis(a)}
          type="button"
        >
          <span className="workspace-analysis-role">
            <span className="workspace-analysis-icon"><Icon name="analyses" size={16} /></span>
            <span>
              <strong>{a.jobTitle || "Role analysis"}</strong>
              <small>{a.companyName || "Company not specified"}</small>
            </span>
          </span>
          <span className="workspace-resume-cell">
            <Icon name="resumes" size={15} /> {a.resumeName}
          </span>
          <span className="workspace-analysis-date">{formatDate(a.createdAt)}</span>
          <span className="workspace-analysis-score">
            {a.feedback ? `${a.feedback.overallScore}/100` : "In progress"}
          </span>
          <Icon className="workspace-row-arrow" name="arrow-up-right" size={16} />
        </button>
      ))}
    </section>
  );
}

// ── Resumes page ───────────────────────────────────────────────────────────

function ResumesPage({
  analyses, isLoading, onOpenAnalysis,
}: {
  analyses: SavedAnalysis[];
  isLoading: boolean;
  onOpenAnalysis: (a: SavedAnalysis) => void;
}) {
  const unique = Array.from(
    new Map(analyses.map((a) => [a.resumePath, a])).values(),
  );

  return (
    <>
      <section className="workspace-page-title">
        <div>
          <span className="workspace-eyebrow-text">YOUR SOURCE MATERIAL</span>
          <h1>My resumes</h1>
          <p>Review the documents behind your career readouts.</p>
        </div>
        <Link className="workspace-button workspace-button-primary" to="/upload">
          <Icon name="plus" size={17} /> Add a resume
        </Link>
      </section>

      {isLoading ? (
        <div className="workspace-empty workspace-loading" role="status">Loading…</div>
      ) : unique.length ? (
        <section className="workspace-card workspace-resume-library" aria-label="Saved resumes">
          {unique.map((a) => {
            const count = analyses.filter((x) => x.resumePath === a.resumePath).length;
            return (
              <button
                key={a.resumePath}
                className="workspace-resume-row"
                onClick={() => onOpenAnalysis(a)}
                type="button"
              >
                <span className="workspace-resume-icon"><Icon name="resumes" size={19} /></span>
                <span className="workspace-resume-copy">
                  <strong>{a.resumeName}</strong>
                  <small>PDF · {count} role {count === 1 ? "map" : "maps"}</small>
                </span>
                <span className="workspace-resume-ready">
                  <Icon name="check" size={15} /> Analyzed
                </span>
                <Icon className="workspace-row-arrow" name="arrow-up-right" size={16} />
              </button>
            );
          })}
        </section>
      ) : (
        <div className="workspace-empty workspace-list-empty">
          <span className="workspace-empty-icon"><Icon name="resumes" size={21} /></span>
          <h2>Your resume library is ready.</h2>
          <p>Upload your first PDF to start mapping opportunities.</p>
          <Link className="workspace-button workspace-button-primary" to="/upload">
            <Icon name="plus" size={16} /> Add a resume
          </Link>
        </div>
      )}

      <p className="workspace-privacy-reminder">
        <Icon name="shield" size={17} />
        <span>
          <strong>Your documents stay private.</strong> Resumes and analysis
          history are stored securely in your account.
        </span>
      </p>
    </>
  );
}

// ── Settings page ──────────────────────────────────────────────────────────

function SettingsPage({
  onSignOut,
}: {
  onSignOut: () => Promise<void>;
}) {
  const { user, updateProfile, deleteAccount, isLoading, error } = useAuth();
  const navigate = useNavigate();
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);

  const handleSignOut = async () => {
    await onSignOut();
    navigate("/", { replace: true });
  };

  const handleDeleteAccount = async () => {
    await deleteAccount();
    navigate("/", { replace: true });
  };

  return (
    <>
      <section className="workspace-page-title">
        <div>
          <span className="workspace-eyebrow-text">YOUR SPACE, YOUR CHOICES</span>
          <h1>Settings</h1>
          <p>Manage your account and how your information is handled.</p>
        </div>
      </section>

      <div className="workspace-settings-grid">
        {/* Profile card */}
        <section className="workspace-card workspace-settings-card">
          <span className="workspace-settings-icon"><Icon name="profile" size={18} /></span>
          <span className="workspace-eyebrow-text">PROFILE</span>
          <div className="workspace-account-summary">
            <span>
              <strong>{user?.name ?? "Your account"}</strong>
              <small>{user?.email ?? "Account profile"}</small>
            </span>
          </div>
          <div className="workspace-setting-row">
            <span>Email verified</span>
            <strong>{user?.email_verified ? "Yes" : "No"}</strong>
          </div>
          {error && <p className="form-status" role="alert">{error}</p>}
          <button
            className="workspace-button workspace-button-secondary"
            onClick={handleSignOut}
            disabled={isLoading}
            type="button"
          >
            Sign out
          </button>
        </section>

        {/* Privacy card */}
        <section className="workspace-card workspace-settings-card">
          <span className="workspace-settings-icon workspace-settings-icon-green">
            <Icon name="lock" size={18} />
          </span>
          <span className="workspace-eyebrow-text">PRIVACY & DATA</span>
          <h2>Your data belongs to you</h2>
          <p>
            Resumes and analyses are stored securely. We never share your data
            with employers.
          </p>
          <div className="workspace-setting-row">
            <span>Resume storage</span>
            <strong>Private, encrypted</strong>
          </div>
          <div className="workspace-setting-row">
            <span>AI processing</span>
            <strong>Not used for training</strong>
          </div>
        </section>

        {/* Danger zone */}
        <section className="workspace-card workspace-settings-card workspace-settings-danger">
          <span className="workspace-eyebrow-text">DANGER ZONE</span>
          <h2>Delete account</h2>
          <p>
            Permanently delete your account and all associated data. This cannot
            be undone.
          </p>
          {!showDeleteConfirm ? (
            <button
              className="workspace-button workspace-button-danger"
              onClick={() => setShowDeleteConfirm(true)}
              type="button"
            >
              Delete my account
            </button>
          ) : (
            <div className="workspace-delete-confirm">
              <p>Are you sure? This will permanently delete all your resumes and analyses.</p>
              <div className="workspace-delete-actions">
                <button
                  className="workspace-button workspace-button-danger"
                  onClick={handleDeleteAccount}
                  disabled={isLoading}
                  type="button"
                >
                  {isLoading ? "Deleting…" : "Yes, delete everything"}
                </button>
                <button
                  className="workspace-button workspace-button-secondary"
                  onClick={() => setShowDeleteConfirm(false)}
                  type="button"
                >
                  Cancel
                </button>
              </div>
            </div>
          )}
        </section>
      </div>
    </>
  );
}

// ── Analysis dialog stub ───────────────────────────────────────────────────

function AnalysisDialog({
  analysis, onClose,
}: {
  analysis: SavedAnalysis;
  onClose: () => void;
}) {
  return (
    <div className="dialog-backdrop" onClick={onClose} role="presentation">
      <div
        className="dialog-panel"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-modal
        aria-label={`Analysis for ${analysis.jobTitle}`}
      >
        <button className="dialog-close" onClick={onClose} type="button" aria-label="Close">
          ×
        </button>
        <p className="eyebrow">{analysis.companyName}</p>
        <h2>{analysis.jobTitle}</h2>
        <p>{analysis.resumeName}</p>
        {analysis.feedback ? (
          <p>Overall score: {analysis.feedback.overallScore}/100</p>
        ) : (
          <p>Analysis in progress…</p>
        )}
      </div>
    </div>
  );
}

// ── Landing page (unauthenticated) ─────────────────────────────────────────

function LandingPage() {
  return (
    <main className="site-shell intro-shell">
      <header className="intro-header">
        <Link to="/" className="brand-lockup" aria-label="SiraMap home">
          <span className="brand-mark" aria-hidden="true">
            <span /><span /><span />
          </span>
          <span className="brand-name">SiraMap</span>
        </Link>
        <nav aria-label="Main navigation" className="intro-navigation">
          <a href="#how-it-works">How it works</a>
          <Link to="/auth">Sign in</Link>
        </nav>
        <Link className="intro-header-action" to="/auth?next=%2F">
          Get started <span>↗</span>
        </Link>
      </header>

      <section className="intro-hero">
        <div className="intro-hero-copy">
          <p className="eyebrow">Career clarity, grounded in evidence</p>
          <h1>Know exactly where your experience lands.</h1>
          <p className="intro-description">
            Upload your resume and a job description. We map every requirement
            back to real evidence — not a score, not keywords. Honest,
            explainable, grounded in what you've actually done.
          </p>
          <div className="intro-actions">
            <Link className="intro-primary-button" to="/auth?next=%2Fupload">
              Analyze my resume <span>↗</span>
            </Link>
            <a className="intro-secondary-button" href="#how-it-works">
              See how it works
            </a>
          </div>
          <div className="intro-trust">
            <Icon name="lock" size={15} />
            <span>Your resume stays private in your account</span>
          </div>
        </div>

        <div
          aria-label="Illustration of an evidence-based resume analysis"
          className="intro-preview"
        >
          <div className="intro-preview-orbit" />
          <div className="intro-preview-card">
            <div className="intro-preview-heading">
              <span className="intro-preview-mark">
                <span /><span /><span />
              </span>
              <span>RESUME SIGNAL MAP</span>
              <span className="intro-preview-status">EXAMPLE</span>
            </div>
            <p className="intro-preview-label">YOUR EXPERIENCE, IN CONTEXT</p>
            <h2>A clearer read on your next role.</h2>
            <div className="intro-preview-score">
              <div>
                <span>STRONG SIGNAL</span>
                <strong>Skills and experience</strong>
              </div>
              <span className="intro-preview-score-chip">
                <Icon name="check" size={14} /> MATCH
              </span>
            </div>
            <div className="intro-preview-meter">
              <span />
            </div>
            <div className="intro-preview-items">
              <span><Icon name="check" size={14} /> Evidence you already show</span>
              <span><Icon name="sparkle" size={14} /> Practical next steps</span>
            </div>
            <div className="intro-preview-note">
              <Icon name="shield" size={15} />
              <span>Suggestions rooted in your experience — not invented claims.</span>
            </div>
          </div>
          <span aria-hidden="true" className="intro-orbit-dot intro-orbit-dot-one" />
          <span aria-hidden="true" className="intro-orbit-dot intro-orbit-dot-two" />
        </div>
      </section>

      <section className="intro-how" id="how-it-works">
        <div className="intro-section-heading">
          <p className="eyebrow">A more thoughtful way to apply</p>
          <h2>Turn a job description into a clearer next step.</h2>
          <p>Useful career feedback should show its work — and help you decide what to do next.</p>
        </div>
        <div className="intro-steps">
          <article>
            <span>01</span>
            <h3>Bring your experience</h3>
            <p>Upload a PDF resume. It remains the source of truth for your analysis.</p>
          </article>
          <article>
            <span>02</span>
            <h3>Choose a direction</h3>
            <p>Add a role and its job description to make the feedback relevant to you.</p>
          </article>
          <article>
            <span>03</span>
            <h3>See the evidence</h3>
            <p>Review your strengths, opportunities, and suggestions in one private workspace.</p>
          </article>
        </div>
      </section>

      <section className="intro-closing">
        <div>
          <p className="eyebrow">Your next chapter, with better signal</p>
          <h2>Less guessing. More intentional applications.</h2>
        </div>
        <Link className="intro-primary-button" to="/auth?next=%2Fupload">
          Start with your resume <span>↗</span>
        </Link>
      </section>

      <footer className="intro-footer">
        <div className="intro-footer-inner">
          <div className="intro-footer-brand">
            <Link to="/" className="brand-lockup" aria-label="SiraMap home">
              <span className="brand-mark" aria-hidden="true">
                <span /><span /><span />
              </span>
              <span className="brand-name">SiraMap</span>
            </Link>
            <span className="intro-footer-tagline">
              Evidence-based career clarity, grounded in your experience.
            </span>
          </div>
          <nav className="intro-footer-nav" aria-label="Footer navigation">
            <Link to="#how-it-works">How it works</Link>
            <Link to="/auth">Sign in</Link>
            <Link to="/auth?next=%2Fupload">Get started</Link>
          </nav>
          <span className="intro-footer-copyright">© 2026 SiraMap</span>
        </div>
      </footer>
    </main>
  );
}

// ── Shared utilities ───────────────────────────────────────────────────────

function getInitials(name: string): string {
  const initials = name
    .trim()
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0].toUpperCase())
    .join("");
  return initials || "U";
}

function ProfileAvatar({
  avatarUrl,
  className,
  name,
}: {
  avatarUrl: string | null;
  className: string;
  name: string;
}) {
  const [imageFailed, setImageFailed] = useState(false);

  return (
    <span className={className} aria-hidden="true">
      {avatarUrl && !imageFailed ? (
        <img
          alt=""
          src={avatarUrl}
          referrerPolicy="no-referrer"
          onError={() => setImageFailed(true)}
        />
      ) : (
        getInitials(name)
      )}
    </span>
  );
}

function formatDate(iso?: string): string {
  if (!iso) return "—";
  try {
    return new Intl.DateTimeFormat("en-US", {
      month: "short", day: "numeric", year: "numeric",
    }).format(new Date(iso));
  } catch {
    return "—";
  }
}

// ── Icon component ─────────────────────────────────────────────────────────

function Icon({
  name, size = 16, className,
}: {
  name: IconName;
  size?: number;
  className?: string;
}) {
  const style: CSSProperties = { width: size, height: size, flexShrink: 0 };

  const paths: Record<IconName, ReactNode> = {
    overview: <path d="M3 3h7v7H3zm11 0h7v7h-7zM3 14h7v7H3zm11 0h7v7h-7z" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinejoin="round" />,
    analyses: <path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2M9 5a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2m-6 9 2 2 4-4" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" strokeLinejoin="round" />,
    resumes: <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M16 13H8M16 17H8M10 9H8" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" strokeLinejoin="round" />,
    settings: <><path d="M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z" strokeWidth="1.6" stroke="currentColor" fill="none" /><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" strokeWidth="1.6" stroke="currentColor" fill="none" /></>,
    sparkle: <path d="M12 2l2.4 7.4H22l-6.2 4.5 2.4 7.4L12 17l-6.2 4.3 2.4-7.4L2 9.4h7.6z" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinejoin="round" />,
    lock: <><rect x="3" y="11" width="18" height="11" rx="2" ry="2" strokeWidth="1.6" stroke="currentColor" fill="none" /><path d="M7 11V7a5 5 0 0 1 10 0v4" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" /></>,
    shield: <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinejoin="round" />,
    chevron: <path d="M6 9l6 6 6-6" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" strokeLinejoin="round" />,
    "chevron-right": <path d="M9 18l6-6-6-6" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" strokeLinejoin="round" />,
    arrow: <path d="M5 12h14M12 5l7 7-7 7" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" strokeLinejoin="round" />,
    "arrow-up-right": <path d="M7 17L17 7M7 7h10v10" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" strokeLinejoin="round" />,
    plus: <path d="M12 5v14M5 12h14" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" />,
    more: <><circle cx="12" cy="5" r="1" fill="currentColor" /><circle cx="12" cy="12" r="1" fill="currentColor" /><circle cx="12" cy="19" r="1" fill="currentColor" /></>,
    menu: <path d="M3 12h18M3 6h18M3 18h18" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" />,
    search: <><circle cx="11" cy="11" r="8" strokeWidth="1.6" stroke="currentColor" fill="none" /><path d="m21 21-4.35-4.35" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" /></>,
    check: <path d="M20 6L9 17l-5-5" strokeWidth="1.8" stroke="currentColor" fill="none" strokeLinecap="round" strokeLinejoin="round" />,
    profile: <><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" strokeWidth="1.6" stroke="currentColor" fill="none" strokeLinecap="round" /><circle cx="12" cy="7" r="4" strokeWidth="1.6" stroke="currentColor" fill="none" /></>,
  };

  return (
    <svg
      viewBox="0 0 24 24"
      style={style}
      className={className}
      aria-hidden="true"
    >
      {paths[name]}
    </svg>
  );
}
