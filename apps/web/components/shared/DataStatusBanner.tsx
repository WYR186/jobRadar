import type { DataSource } from "@/lib/types/api-results";

interface DataStatusBannerProps {
  source: DataSource;
  warning?: string;
}

const SOURCE_LABELS: Record<DataSource, string> = {
  "real-api": "Real API",
  "mock-fallback": "Mock Fallback",
  "mock-forced": "Mock Forced"
};

export function DataStatusBanner({ source, warning }: DataStatusBannerProps): JSX.Element {
  const statusTitle =
    source === "real-api"
      ? "Live backend data"
      : source === "mock-fallback"
        ? "Live data partially unavailable"
        : "Mock mode enabled";

  return (
    <div className={`data-banner ${source}`}>
      <p>
        <strong>{statusTitle}</strong> · {SOURCE_LABELS[source]}
      </p>
      {warning && <p className="warning-text">{warning}</p>}
    </div>
  );
}
