import type { ReactNode } from "react";

type StateNoticeTone = "info" | "empty" | "warning" | "error" | "placeholder" | "success";

interface StateNoticeProps {
  tone: StateNoticeTone;
  title: string;
  detail?: string;
  inline?: boolean;
  children?: ReactNode;
}

export function StateNotice({
  tone,
  title,
  detail,
  inline = false,
  children
}: StateNoticeProps): JSX.Element {
  return (
    <div className={`state-notice state-${tone} ${inline ? "state-inline" : ""}`.trim()} role="status">
      <p className="state-title">{title}</p>
      {detail && <p className="state-detail">{detail}</p>}
      {children}
    </div>
  );
}
