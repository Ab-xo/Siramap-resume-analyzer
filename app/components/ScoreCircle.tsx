const ScoreCircle = ({ score = 0 }: { score: number }) => {
  const radius = 40;
  const stroke = 8;
  const normalizedRadius = radius - stroke / 2;
  const circumference = 2 * Math.PI * normalizedRadius;
  const strokeDashoffset = circumference * (1 - score / 100);

  return (
    <div className="score-circle">
      <svg
        height="100%"
        width="100%"
        viewBox="0 0 100 100"
        style={{ transform: "rotate(-90deg)" }}
      >
        <circle
          cx="50" cy="50"
          r={normalizedRadius}
          stroke="#e4e9e0"
          strokeWidth={stroke}
          fill="transparent"
        />
        <defs>
          <linearGradient id="sm-grad" x1="1" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#b0d94e" />
            <stop offset="100%" stopColor="#1e655b" />
          </linearGradient>
        </defs>
        <circle
          cx="50" cy="50"
          r={normalizedRadius}
          stroke="url(#sm-grad)"
          strokeWidth={stroke}
          fill="transparent"
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
          strokeLinecap="round"
        />
      </svg>
      <div className="score-circle-label">
        <span className="score-circle-value">{score}/100</span>
      </div>
    </div>
  );
};

export default ScoreCircle;
