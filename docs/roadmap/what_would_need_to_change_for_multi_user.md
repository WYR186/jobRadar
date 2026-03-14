# What Would Need to Change for Multi-User

Updated: 2026-03-13

## Current Assumption Pattern
Several flows currently assume a single default user context (`default`) for simplicity and local iteration speed.

## Multi-User Changes Needed (High Level)

### 1) Identity and Access
- User identity model (authentication + authorization)
- Session/token lifecycle
- Role boundaries (user/admin/operator)

### 2) Tenant-Aware Data Design
- User-scoped queries by default
- Strong isolation of resumes, preferences, feedback, and notifications
- Safe cross-tenant logging and debugging patterns

### 3) API Contract Evolution
- User-aware request/response shape conventions
- Backward compatibility plan for existing endpoints
- Versioning policy for contract changes

### 4) Operational Readiness
- Per-tenant observability and error attribution
- Queue isolation or fair scheduling strategy
- Support-friendly traceability and audit events

### 5) Product Experience
- Onboarding for first-time users
- Settings and data export/delete UX
- Clear explanation of recommendation confidence and limitations

## What This Document Is Not
- Not a migration spec
- Not a schema change proposal
- Not an implementation commitment

It is a maintainer-facing checklist of conceptual gaps between current single-user assumptions and future multi-user goals.
