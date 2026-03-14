"use client";

import { useState } from "react";
import { StateNotice } from "@/components/shared/StateNotice";
import { submitFeedbackActionResource } from "@/lib/api/client";
import type { EndpointStatus, FeedbackActionType, FeedbackHistoryItemVM } from "@/lib/types/view-models";

const ACTIONS: FeedbackActionType[] = [
  "applied",
  "skipped",
  "oa_received",
  "interview",
  "rejected",
  "offer"
];

const ACTION_LABELS: Record<FeedbackActionType, string> = {
  applied: "Mark Applied",
  skipped: "Skip",
  oa_received: "OA Received",
  interview: "Interview",
  rejected: "Rejected",
  offer: "Offer"
};

interface FeedbackActionsPanelProps {
  jobId: string;
  recommendedResumeId: string | null;
  initialHistory: FeedbackHistoryItemVM[];
  endpointStatus: EndpointStatus;
}

export function FeedbackActionsPanel({
  jobId,
  recommendedResumeId,
  initialHistory,
  endpointStatus
}: FeedbackActionsPanelProps): JSX.Element {
  const [history, setHistory] = useState<FeedbackHistoryItemVM[]>(initialHistory);
  const [selectedAction, setSelectedAction] = useState<FeedbackActionType>("applied");
  const [note, setNote] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(action: FeedbackActionType): Promise<void> {
    setIsSubmitting(true);
    setError(null);
    setMessage(null);

    const result = await submitFeedbackActionResource({
      job_id: jobId,
      action,
      user_id: "default",
      resume_used: recommendedResumeId,
      notes: note.trim() || undefined
    });

    if (!result.ok) {
      setError(result.error);
      setIsSubmitting(false);
      return;
    }

    setHistory((prev) => [result.data, ...prev]);
    setMessage(
      result.source === "real-api"
        ? `Feedback saved: ${action}`
        : `Feedback recorded in fallback mode: ${action}`
    );
    if (result.warning) {
      setMessage((prev) => (prev ? `${prev} (${result.warning})` : result.warning));
    }
    setNote("");
    setIsSubmitting(false);
  }

  return (
    <div className="feedback-panel" id="feedback-actions">
      <p className="section-label">Feedback Actions</p>

      <div className="feedback-action-grid">
        {ACTIONS.map((action) => (
          <button
            key={action}
            className={`btn ${selectedAction === action ? "btn-primary" : "btn-secondary"}`}
            disabled={isSubmitting}
            onClick={() => {
              setSelectedAction(action);
            }}
          >
            {ACTION_LABELS[action]}
          </button>
        ))}
      </div>

      <label className="feedback-note-label">
        Optional note
        <textarea
          value={note}
          onChange={(event) => setNote(event.target.value)}
          placeholder="Add quick context (e.g. recruiter response, timeline, reason)."
        />
      </label>

      <button
        className="btn btn-secondary"
        disabled={isSubmitting}
        onClick={() => void handleSubmit(selectedAction)}
      >
        {isSubmitting ? "Submitting..." : ACTION_LABELS[selectedAction]}
      </button>

      <p className="meta-line">
        <strong>Endpoint status:</strong> {endpointStatus}
      </p>

      {endpointStatus !== "available" && (
        <StateNotice
          tone="placeholder"
          title="Feedback endpoint may be partial"
          detail="Actions can fall back to local mock persistence when write APIs are unavailable."
          inline
        />
      )}

      {message && <StateNotice tone="success" title={message} inline />}
      {error && <StateNotice tone="error" title="Feedback submission failed" detail={error} inline />}

      <p className="section-label">Recent Feedback History</p>
      <ul className="evidence-list">
        {history.length === 0 && (
          <li>
            <StateNotice
              tone="empty"
              title="No feedback events recorded yet"
              detail="Use actions above to track application progress."
              inline
            />
          </li>
        )}
        {history.slice(0, 8).map((entry) => (
          <li key={entry.id}>
            <strong>{ACTION_LABELS[entry.action]}</strong> · {new Date(entry.createdAt).toLocaleString()} ·{" "}
            {entry.source}
            {entry.note && <span> · {entry.note}</span>}
          </li>
        ))}
      </ul>
    </div>
  );
}
