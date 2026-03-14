interface ScoreBarProps {
  label: string;
  value: number;
}

export function ScoreBar({ label, value }: ScoreBarProps): JSX.Element {
  return (
    <div className="score-row">
      <div className="score-row-head">
        <span>{label}</span>
        <strong>{value}%</strong>
      </div>
      <div className="score-track" aria-hidden>
        <div className="score-fill" style={{ width: `${Math.max(0, Math.min(value, 100))}%` }} />
      </div>
    </div>
  );
}
