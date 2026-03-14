import { StateNotice } from "@/components/shared/StateNotice";

interface RedFlagListProps {
  flags: string[];
}

export function RedFlagList({ flags }: RedFlagListProps): JSX.Element {
  if (flags.length === 0) {
    return (
      <StateNotice
        tone="success"
        title="No red flags detected"
        detail="Current payload does not include high-risk blockers."
        inline
      />
    );
  }

  return (
    <ul className="red-flag-list">
      {flags.map((flag) => (
        <li key={flag}>{flag}</li>
      ))}
    </ul>
  );
}
