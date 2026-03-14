"use client";

import { useMemo, useState } from "react";
import { DataStatusBanner } from "@/components/shared/DataStatusBanner";
import { NotificationModeCard } from "@/components/shared/NotificationModeCard";
import { Panel } from "@/components/shared/Panel";
import { StateNotice } from "@/components/shared/StateNotice";
import { updatePreferencesResource } from "@/lib/api/client";
import type { PreferencesUpdateInput } from "@/lib/types/contracts";
import type { ApiResult, DataSource } from "@/lib/types/api-results";
import type { FrontendBoundaryVM, PreferencesVM } from "@/lib/types/view-models";

interface PreferencesPageProps {
  result: ApiResult<PreferencesVM>;
  boundaryResult: ApiResult<FrontendBoundaryVM>;
}

interface PreferencesFormState {
  requireSponsorship: boolean;
  visaStatus: "F1-OPT" | "H1B" | "GC" | "USC";
  minScoreThreshold: string;
  notifyAboveScore: string;
  targetJobTypes: string[];
  roleBuckets: string;
  targetLocations: string;
  remoteOk: boolean;
  blockedCompanies: string;
  blockedKeywords: string;
  notificationChannels: string[];
}

const TARGET_JOB_TYPE_OPTIONS = ["intern", "new_grad", "full_time"];
const NOTIFICATION_CHANNEL_OPTIONS = ["console", "slack", "email"];

function toCsv(values: string[]): string {
  return values.join(", ");
}

function fromCsv(value: string): string[] {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter((item) => item.length > 0);
}

function toFormState(preferences: PreferencesVM): PreferencesFormState {
  return {
    requireSponsorship: preferences.hardFilters.requireSponsorship,
    visaStatus: preferences.visaStatus,
    minScoreThreshold: String(preferences.hardFilters.minScoreThreshold),
    notifyAboveScore: String(preferences.notifyAboveScore),
    targetJobTypes: preferences.targetJobTypes,
    roleBuckets: toCsv(preferences.roleBuckets),
    targetLocations: toCsv(preferences.locationPreference.locations),
    remoteOk: preferences.locationPreference.remoteOk,
    blockedCompanies: toCsv(preferences.hardFilters.blockedCompanies),
    blockedKeywords: toCsv(preferences.hardFilters.blockedKeywords),
    notificationChannels: preferences.notificationChannels
  };
}

function parseThreshold(value: string, fallback: number): number {
  const parsed = Number(value);
  if (Number.isNaN(parsed)) {
    return fallback;
  }
  return Math.max(0, Math.min(1, parsed));
}

export function PreferencesPage({ result, boundaryResult }: PreferencesPageProps): JSX.Element {
  if (!result.ok) {
    return (
      <div className="page-stack">
        <Panel title="Preferences Unavailable">
          <StateNotice
            tone="error"
            title="Failed to load preferences"
            detail={result.error}
          />
        </Panel>
      </div>
    );
  }

  const [preferences, setPreferences] = useState<PreferencesVM>(result.data);
  const [form, setForm] = useState<PreferencesFormState>(() => toFormState(result.data));
  const [isSaving, setIsSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<string | null>(null);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [source, setSource] = useState<DataSource>(result.source);
  const [warning, setWarning] = useState<string | undefined>(result.warning);

  const placeholderEntries = useMemo(
    () => Object.entries(preferences.placeholders),
    [preferences.placeholders]
  );

  const onToggle = (list: string[], value: string): string[] => {
    if (list.includes(value)) {
      return list.filter((item) => item !== value);
    }
    return [...list, value];
  };

  async function handleSave(): Promise<void> {
    setIsSaving(true);
    setSaveError(null);
    setSaveMessage(null);

    const payload: PreferencesUpdateInput = {
      require_sponsorship: form.requireSponsorship,
      visa_status: form.visaStatus,
      target_job_types: form.targetJobTypes,
      target_domains: fromCsv(form.roleBuckets),
      target_locations: fromCsv(form.targetLocations),
      remote_ok: form.remoteOk,
      min_score_threshold: parseThreshold(form.minScoreThreshold, preferences.hardFilters.minScoreThreshold),
      notify_above_score: parseThreshold(form.notifyAboveScore, preferences.notifyAboveScore),
      blocked_companies: fromCsv(form.blockedCompanies),
      blocked_keywords: fromCsv(form.blockedKeywords),
      notification_channels: form.notificationChannels
    };

    const updateResult = await updatePreferencesResource(payload);

    if (!updateResult.ok) {
      setSaveError(updateResult.error);
      setIsSaving(false);
      return;
    }

    setPreferences(updateResult.data);
    setForm(toFormState(updateResult.data));
    setSource(updateResult.source);
    setWarning(updateResult.warning);
    setSaveMessage(
      updateResult.source === "real-api"
        ? "Preferences saved to backend."
        : "Preferences applied in fallback mode."
    );
    setIsSaving(false);
  }

  return (
    <div className="page-stack">
      <DataStatusBanner source={source} warning={warning} />

      {boundaryResult.ok ? (
        <DataStatusBanner source={boundaryResult.source} warning={boundaryResult.warning} />
      ) : (
        <StateNotice
          tone="warning"
          title="Boundary readiness feed unavailable"
          detail={boundaryResult.error}
        />
      )}

      <Panel title="Preferences / Filters" subtitle="Contract-driven settings with PATCH update flow.">
        <div className="pref-form-grid">
          <label>
            Visa Status
            <select
              value={form.visaStatus}
              onChange={(event) =>
                setForm((prev) => ({
                  ...prev,
                  visaStatus: event.target.value as PreferencesFormState["visaStatus"]
                }))
              }
            >
              <option value="F1-OPT">F1-OPT</option>
              <option value="H1B">H1B</option>
              <option value="GC">GC</option>
              <option value="USC">USC</option>
            </select>
          </label>

          <label>
            Minimum Score Threshold (0-1)
            <input
              type="number"
              min="0"
              max="1"
              step="0.01"
              value={form.minScoreThreshold}
              onChange={(event) =>
                setForm((prev) => ({ ...prev, minScoreThreshold: event.target.value }))
              }
            />
          </label>

          <label>
            Notify Above Score (0-1)
            <input
              type="number"
              min="0"
              max="1"
              step="0.01"
              value={form.notifyAboveScore}
              onChange={(event) =>
                setForm((prev) => ({ ...prev, notifyAboveScore: event.target.value }))
              }
            />
          </label>

          <label>
            Role Buckets (comma separated)
            <input
              type="text"
              value={form.roleBuckets}
              onChange={(event) => setForm((prev) => ({ ...prev, roleBuckets: event.target.value }))}
            />
          </label>

          <label>
            Locations (comma separated)
            <input
              type="text"
              value={form.targetLocations}
              onChange={(event) =>
                setForm((prev) => ({ ...prev, targetLocations: event.target.value }))
              }
            />
          </label>

          <label>
            Blocked Companies (comma separated)
            <input
              type="text"
              value={form.blockedCompanies}
              onChange={(event) =>
                setForm((prev) => ({ ...prev, blockedCompanies: event.target.value }))
              }
            />
          </label>

          <label>
            Blocked Keywords (comma separated)
            <input
              type="text"
              value={form.blockedKeywords}
              onChange={(event) => setForm((prev) => ({ ...prev, blockedKeywords: event.target.value }))}
            />
          </label>

          <label className="checkbox-line">
            <input
              type="checkbox"
              checked={form.requireSponsorship}
              onChange={(event) =>
                setForm((prev) => ({ ...prev, requireSponsorship: event.target.checked }))
              }
            />
            Require Sponsorship
          </label>

          <label className="checkbox-line">
            <input
              type="checkbox"
              checked={form.remoteOk}
              onChange={(event) => setForm((prev) => ({ ...prev, remoteOk: event.target.checked }))}
            />
            Remote OK
          </label>
        </div>

        <div className="checkbox-group">
          <p className="section-label">Target Job Types</p>
          {TARGET_JOB_TYPE_OPTIONS.map((option) => (
            <label key={option} className="checkbox-line">
              <input
                type="checkbox"
                checked={form.targetJobTypes.includes(option)}
                onChange={() =>
                  setForm((prev) => ({
                    ...prev,
                    targetJobTypes: onToggle(prev.targetJobTypes, option)
                  }))
                }
              />
              {option}
            </label>
          ))}
        </div>

        <div className="checkbox-group">
          <p className="section-label">Notification Channels</p>
          {NOTIFICATION_CHANNEL_OPTIONS.map((option) => (
            <label key={option} className="checkbox-line">
              <input
                type="checkbox"
                checked={form.notificationChannels.includes(option)}
                onChange={() =>
                  setForm((prev) => ({
                    ...prev,
                    notificationChannels: onToggle(prev.notificationChannels, option)
                  }))
                }
              />
              {option}
            </label>
          ))}
        </div>

        <div className="pref-actions">
          <button className="btn btn-primary" onClick={handleSave} disabled={isSaving}>
            {isSaving ? "Saving..." : "Save Preferences"}
          </button>
          {saveMessage && <StateNotice tone="success" title={saveMessage} inline />}
          {saveError && <StateNotice tone="error" title="Failed to save preferences" detail={saveError} inline />}
        </div>
      </Panel>

      <Panel title="Current Derived Risk View">
        <div className="kv-grid">
          <p>
            <strong>Tolerate Unknown Sponsorship:</strong>{" "}
            {String(preferences.riskPreferences.tolerateUnknownSponsorship)}
          </p>
          <p>
            <strong>Allow Stretch Jobs:</strong> {String(preferences.riskPreferences.allowStretchJobs)}
          </p>
          <p>
            <strong>Current Notification Mode:</strong> {preferences.notificationMode}
          </p>
        </div>
      </Panel>

      <Panel title="Notification Mode">
        <NotificationModeCard mode={preferences.notificationMode} />
        <p className="meta-line">
          <strong>Updated At:</strong> {new Date(preferences.updatedAt).toLocaleString()}
        </p>
      </Panel>

      <Panel
        title="Future-Ready Frontend Boundaries"
        subtitle="Personal-first scope honesty: current support, future-ready hints, and explicit non-goals."
      >
        {!boundaryResult.ok && (
          <StateNotice
            tone="placeholder"
            title="Boundary hints are in fallback mode"
            detail="Current scope statements use local defaults until backend readiness endpoints stabilize."
            inline
          />
        )}

        {boundaryResult.ok && (
          <>
            <p className="meta-line">
              <strong>Ownership mode:</strong> {boundaryResult.data.ownershipMode} |{" "}
              <strong>Export support:</strong> {boundaryResult.data.exportSupport} |{" "}
              <strong>Archive support:</strong> {boundaryResult.data.archiveSupport}
            </p>

            <div className="meta-grid-2">
              <div>
                <p className="section-label">Current Scope</p>
                <ul className="evidence-list">
                  {boundaryResult.data.currentScope.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
              <div>
                <p className="section-label">Future-Ready</p>
                <ul className="evidence-list">
                  {boundaryResult.data.futureReady.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            </div>

            <p className="section-label">Not Supported</p>
            <ul className="evidence-list">
              {boundaryResult.data.notSupported.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>

            <p className="section-label">Feature Flags</p>
            <div className="chip-row">
              {boundaryResult.data.featureFlags.map((flag) => (
                <span key={flag.key} className={`chip ${flag.enabled ? "" : "chip-placeholder"}`}>
                  {flag.key}: {flag.enabled ? "on" : "off"}
                </span>
              ))}
            </div>

            {boundaryResult.data.notes.length > 0 && (
              <ul className="evidence-list">
                {boundaryResult.data.notes.map((note) => (
                  <li key={note}>{note}</li>
                ))}
              </ul>
            )}
          </>
        )}
      </Panel>

      <Panel title="Backend Placeholder Signals">
        {placeholderEntries.length === 0 && (
          <StateNotice
            tone="empty"
            title="No placeholder metadata returned"
            detail="Current preference payload includes fully materialized fields."
            inline
          />
        )}
        {placeholderEntries.length > 0 && (
          <ul className="evidence-list">
            {placeholderEntries.map(([key, value]) => (
              <li key={key}>
                <strong>{key}:</strong> {value}
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </div>
  );
}
