import { Link } from "react-router";

const SiraMark = () => (
  <span className="brand-mark" aria-hidden="true">
    <span />
    <span />
    <span />
  </span>
);

const Footer = () => (
  <footer className="site-footer">
    <div className="footer-inner">

      {/* Brand column */}
      <div className="footer-brand-col">
        <Link to="/" className="brand-lockup footer-brand-lockup">
          <SiraMark />
          <span className="brand-name">SiraMap</span>
        </Link>
        <p className="footer-tagline">
          Turn career uncertainty into a clearer next move — one resume at a time.
        </p>
        <div className="footer-badge">
          <span className="footer-badge-dot" />
          AI-powered · Private by design
        </div>
      </div>

      {/* Links columns */}
      <div className="footer-links-grid">
        <div className="footer-col">
          <span className="footer-col-heading">Product</span>
          <Link to="/" className="footer-link">Workspace</Link>
          <Link to="/upload" className="footer-link">New analysis</Link>
        </div>

        <div className="footer-col">
          <span className="footer-col-heading">How it works</span>
          <span className="footer-link-muted">Upload your resume</span>
          <span className="footer-link-muted">Add role context</span>
          <span className="footer-link-muted">Get signal, not noise</span>
        </div>

        <div className="footer-col">
          <span className="footer-col-heading">Built with</span>
          <span className="footer-link-muted">React + Vite</span>
          <span className="footer-link-muted">Puter AI</span>
          <span className="footer-link-muted">Tailwind CSS</span>
        </div>
      </div>

    </div>

    {/* Bottom bar */}
    <div className="footer-bottom">
      <span>© 2026 SiraMap. All rights reserved.</span>
      <div className="footer-bottom-links">
        <span>Resume intelligence</span>
        <span className="footer-dot-sep">·</span>
        <span>Built for focused applications</span>
      </div>
    </div>
  </footer>
);

export default Footer;
