import type { ReactNode } from "react";

interface PanelProps {
  id?: string;
  title?: string;
  subtitle?: string;
  children: ReactNode;
  className?: string;
}

export function Panel({ id, title, subtitle, children, className }: PanelProps): JSX.Element {
  return (
    <section id={id} className={`panel ${className ?? ""}`.trim()}>
      {(title || subtitle) && (
        <header className="panel-header">
          {title && <h2>{title}</h2>}
          {subtitle && <p>{subtitle}</p>}
        </header>
      )}
      <div>{children}</div>
    </section>
  );
}
