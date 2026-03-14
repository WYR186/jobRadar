"use client";

import type { SponsorshipStatus } from "@/lib/types/contracts";
import type { JobClassLabel, RemoteType } from "@/lib/types/view-models";

export interface JobsFilterState {
  classLabel: JobClassLabel | "all";
  sponsorshipStatus: SponsorshipStatus | "all";
  roleBucket: string | "all";
  remoteType: RemoteType | "all";
}

interface FilterPanelProps {
  filters: JobsFilterState;
  roleBuckets: string[];
  onChange: (next: JobsFilterState) => void;
}

function patchFilter<T extends keyof JobsFilterState>(
  key: T,
  value: JobsFilterState[T],
  filters: JobsFilterState,
  onChange: (next: JobsFilterState) => void
): void {
  onChange({ ...filters, [key]: value });
}

export function FilterPanel({ filters, roleBuckets, onChange }: FilterPanelProps): JSX.Element {
  return (
    <div className="filter-grid" role="group" aria-label="Jobs filters">
      <label>
        Class Label
        <select
          value={filters.classLabel}
          onChange={(event) =>
            patchFilter("classLabel", event.target.value as JobsFilterState["classLabel"], filters, onChange)
          }
        >
          <option value="all">All</option>
          <option value="Qualified">Qualified</option>
          <option value="Stretch">Stretch</option>
          <option value="Low Chance">Low Chance</option>
        </select>
      </label>

      <label>
        Sponsor Status
        <select
          value={filters.sponsorshipStatus}
          onChange={(event) =>
            patchFilter(
              "sponsorshipStatus",
              event.target.value as JobsFilterState["sponsorshipStatus"],
              filters,
              onChange
            )
          }
        >
          <option value="all">All</option>
          <option value="confirmed">confirmed</option>
          <option value="likely">likely</option>
          <option value="unknown">unknown</option>
          <option value="unlikely">unlikely</option>
          <option value="denied">denied</option>
        </select>
      </label>

      <label>
        Role Bucket
        <select
          value={filters.roleBucket}
          onChange={(event) => patchFilter("roleBucket", event.target.value, filters, onChange)}
        >
          <option value="all">All</option>
          {roleBuckets.map((bucket) => (
            <option key={bucket} value={bucket}>
              {bucket}
            </option>
          ))}
        </select>
      </label>

      <label>
        Remote Type
        <select
          value={filters.remoteType}
          onChange={(event) =>
            patchFilter("remoteType", event.target.value as JobsFilterState["remoteType"], filters, onChange)
          }
        >
          <option value="all">All</option>
          <option value="remote">remote</option>
          <option value="hybrid">hybrid</option>
          <option value="onsite">onsite</option>
        </select>
      </label>
    </div>
  );
}
