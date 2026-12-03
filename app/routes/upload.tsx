/**
 * /upload — New analysis page
 *
 * Phase 0 stub: Puter FS / AI / KV calls removed.
 * The form is wired and working; submission calls a placeholder
 * that will be replaced with real API calls in Phase 1–2.
 *
 * TODO Phase 1: POST /api/resumes/upload (multipart)
 * TODO Phase 2: POST /api/jobs  →  POST /api/analyses  →  poll status
 */

import { useState, type FormEvent } from "react";
import FileUploader from "~/components/FileUploader";
import Navbar from "~/components/Navbar";
import Footer from "~/components/Footer";
import RequireAuth from "~/components/RequireAuth";
import { useAuth } from "~/lib/auth";
import { useNavigate } from "react-router";

// ── Types ──────────────────────────────────────────────────────────────────

interface AnalysisFormData {
  companyName: string;
  jobTitle: string;
  jobDescription: string;
  file: File;
}

// ── Stub: will be replaced with real API in Phase 1-2 ─────────────────────

async function submitAnalysis(
  _data: AnalysisFormData,
  _accessToken: string,
  onStatus: (msg: string) => void,
): Promise<void> {
  // TODO Phase 1: upload file → POST /api/resumes/upload
  // TODO Phase 2: POST /api/jobs → POST /api/analyses → poll /api/analyses/:id/status
  onStatus("Uploading your resume…");
  await new Promise((r) => setTimeout(r, 800));
  onStatus("Parsing job description…");
  await new Promise((r) => setTimeout(r, 800));
  onStatus("Building your analysis…");
  await new Promise((r) => setTimeout(r, 800));
  onStatus("Analysis complete! (stub — backend coming in Phase 1)");
  await new Promise((r) => setTimeout(r, 1200));
}

// ── Component ──────────────────────────────────────────────────────────────

function UploadPage() {
  const { accessToken } = useAuth();
  const navigate = useNavigate();
  const [isProcessing, setIsProcessing] = useState(false);
  const [statusText, setStatusText] = useState("");
  const [file, setFile] = useState<File | null>(null);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (!file) {
      setStatusText("Add a PDF resume to continue.");
      return;
    }

    const formData = new FormData(event.currentTarget);
    const companyName = String(formData.get("company-name") ?? "").trim();
    const jobTitle = String(formData.get("job-title") ?? "").trim();
    const jobDescription = String(formData.get("job-description") ?? "").trim();

    setIsProcessing(true);
    setStatusText("");

    try {
      await submitAnalysis(
        { companyName, jobTitle, jobDescription, file },
        accessToken ?? "",
        setStatusText,
      );
      navigate("/");
    } catch (err) {
      setStatusText(
        err instanceof Error ? err.message : "Something went wrong. Please try again.",
      );
      setIsProcessing(false);
    }
  };

  return (
    <main className="site-shell">
      <Navbar />

      <section className="main-section upload-section">
        {/* ── Intro ── */}
        <div className="upload-intro">
          <p className="eyebrow">New opportunity map</p>
          <h1>Give your resume a clearer direction.</h1>
          <h2>
            Share the role you want. We'll surface the signals that help you
            move closer to it.
          </h2>

          <div className="upload-benefits">
            <div className="benefit-item">
              <span className="benefit-number">01</span>
              <div>
                <strong>Upload once</strong>
                <p>Your PDF stays the source of truth.</p>
              </div>
            </div>
            <div className="benefit-item">
              <span className="benefit-number">02</span>
              <div>
                <strong>Match with intent</strong>
                <p>Add the role context for sharper feedback.</p>
              </div>
            </div>
            <div className="benefit-item">
              <span className="benefit-number">03</span>
              <div>
                <strong>Move with clarity</strong>
                <p>Get practical signals, not generic advice.</p>
              </div>
            </div>
          </div>
        </div>

        {/* ── Processing card ── */}
        {isProcessing ? (
          <div className="process-card">
            <span className="process-kicker">Analyzing your resume</span>
            <h3>{statusText}</h3>
            <div className="process-progress">
              <span />
            </div>
            <div className="process-step">
              <span className="step-dot" />
              Your resume is being read
            </div>
            <div className="process-step">
              <span className="step-dot" />
              Role alignment is being mapped
            </div>
            <div className="process-step">
              <span className="step-dot" />
              Actionable improvements are next
            </div>
          </div>
        ) : (
          /* ── Upload form ── */
          <form className="upload-panel" onSubmit={handleSubmit}>
            <div className="form-panel-heading">
              <div>
                <span className="panel-index">01 / 03</span>
                <h3>Set your target</h3>
              </div>
              <span className="panel-note">Takes about 2 minutes</span>
            </div>

            <div className="field-grid">
              <div className="form-div">
                <label htmlFor="company-name">Company or team</label>
                <input
                  required
                  name="company-name"
                  id="company-name"
                  placeholder="e.g. Northstar Labs"
                />
              </div>
              <div className="form-div">
                <label htmlFor="job-title">Target role</label>
                <input
                  required
                  name="job-title"
                  id="job-title"
                  placeholder="e.g. Product Designer"
                />
              </div>
            </div>

            <div className="form-div">
              <div className="label-row">
                <label htmlFor="job-description">Job description</label>
                <span>Optional but recommended</span>
              </div>
              <textarea
                rows={5}
                name="job-description"
                id="job-description"
                placeholder="Paste the role context for a sharper match map…"
              />
            </div>

            <div className="form-div">
              <div className="label-row">
                <label htmlFor="uploader">Resume PDF</label>
                <span>Private by design</span>
              </div>
              <FileUploader onFileSelect={setFile} />
            </div>

            <div className="form-submit-row">
              <p>
                Your resume is processed privately — nothing is shared beyond
                your own account.
              </p>
              <button type="submit" className="primary-button">
                Build my analysis map <span>↗</span>
              </button>
            </div>

            {statusText && (
              <p className="form-status" role="status">
                {statusText}
              </p>
            )}
          </form>
        )}
      </section>

      <Footer />
    </main>
  );
}

// Wrap with auth guard
export default function Upload() {
  return (
    <RequireAuth>
      <UploadPage />
    </RequireAuth>
  );
}
