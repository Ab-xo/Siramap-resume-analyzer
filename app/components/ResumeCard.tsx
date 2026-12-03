import { Link } from "react-router";
import ScoreCircle from "./ScoreCircle";

const ResumeCard = ({ resume }: { resume: Resume }) => (
  <Link to={`/resume/${resume.id}`} className="resume-card">

    {/* ── Header: company + role + score ── */}
    <div className="resume-card-header">
      <div className="resume-card-title">
        <h2 className="resume-card-company">{resume.companyName}</h2>
        <h3 className="resume-card-role">{resume.jobTitle}</h3>
      </div>
      <div className="resume-card-score">
        <ScoreCircle score={resume.feedback.overallScore} />
      </div>
    </div>

    {/* ── Image wrapped in gradient border ── */}
    <div className="resume-card-image-wrap">
      <img
        src={resume.imagePath}
        alt={resume.companyName}
        className="resume-card-image"
      />
    </div>

  </Link>
);

export default ResumeCard;
