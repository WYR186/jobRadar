# JobRadar — Database Schema

## Tables

### `companies`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| name | VARCHAR(256) | indexed |
| domain | VARCHAR(256) | |
| known_sponsor | BOOLEAN | historical sponsor data |
| sponsor_notes | TEXT | |
| created_at | DATETIME | |
| updated_at | DATETIME | |

### `jobs`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| owner_user_id | VARCHAR(64) | ownership scope (default="default") |
| source | VARCHAR(64) | linkedin, greenhouse, manual, etc. |
| source_url | TEXT | |
| source_job_id | VARCHAR(256) | |
| schema_version | VARCHAR(16) | |
| title | VARCHAR(512) | |
| company_id | VARCHAR(64) | FK → companies |
| company_name | VARCHAR(256) | denormalized for speed |
| location | VARCHAR(256) | |
| remote | BOOLEAN | |
| job_type | VARCHAR(32) | intern/new_grad/full_time/unknown |
| level | VARCHAR(32) | intern/entry/mid/senior/unknown |
| sponsorship_status | VARCHAR(32) | confirmed/likely/unknown/unlikely/denied |
| sponsorship_notes | TEXT | |
| us_work_auth_required | BOOLEAN | |
| tech_stack | JSON | list of strings |
| domains | JSON | list of strings |
| pipeline_status | VARCHAR(32) | imported/content_fetched/extracted/scored/notified |
| score_stale | BOOLEAN | extraction newer than score flag |
| posted_at | DATETIME | |
| expires_at | DATETIME | |
| created_at | DATETIME | |
| updated_at | DATETIME | |

### `job_raw_contents`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| job_id | VARCHAR(64) | FK → jobs (unique) |
| raw_html | TEXT | |
| raw_text | TEXT | |
| fetched_at | DATETIME | |

### `job_extractions`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| job_id | VARCHAR(64) | FK → jobs (unique) |
| extractor_version | VARCHAR(32) | |
| sponsorship_status | VARCHAR(32) | |
| sponsorship_confidence | FLOAT | 0.0–1.0 |
| tech_stack | JSON | |
| required_skills | JSON | |
| preferred_skills | JSON | |
| extraction_method | VARCHAR(32) | rule_based/llm/hybrid |
| raw_signals | JSON | explainability evidence |
| extracted_at | DATETIME | |

### `resumes`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| user_id | VARCHAR(64) | default = "default" |
| variant | VARCHAR(64) | swe/ml/data/systems |
| filename | VARCHAR(512) | |
| file_path | TEXT | |
| raw_text | TEXT | |
| is_active | BOOLEAN | |
| created_at | DATETIME | |
| updated_at | DATETIME | |

### `resume_features`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| resume_id | VARCHAR(64) | FK → resumes (unique) |
| feature_version | VARCHAR(32) | |
| skills | JSON | |
| languages | JSON | |
| frameworks | JSON | |
| domains | JSON | |
| total_experience_years | FLOAT | |
| gpa | FLOAT | |
| university | VARCHAR(256) | |
| extracted_at | DATETIME | |

### `job_scores`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| job_id | VARCHAR(64) | FK → jobs |
| user_id | VARCHAR(64) | owner scope for score |
| resume_id | VARCHAR(64) | FK → resumes (nullable) |
| scoring_version | VARCHAR(32) | |
| total_score | FLOAT | 0.0–1.0 |
| sponsorship_score | FLOAT | |
| skill_match_score | FLOAT | |
| domain_match_score | FLOAT | |
| level_match_score | FLOAT | |
| recency_score | FLOAT | |
| recommended_resume_id | VARCHAR(64) | |
| recommended_resume_variant | VARCHAR(64) | |
| worth_applying | BOOLEAN | |
| priority | VARCHAR(16) | high/normal/low |
| breakdown_json | JSON | full explainability data |
| scored_at | DATETIME | |

### `notifications`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| job_id | VARCHAR(64) | FK → jobs |
| user_id | VARCHAR(64) | owner scope for notification |
| channel | VARCHAR(32) | console/slack/email |
| mode | VARCHAR(32) | realtime/digest/dashboard_only |
| state | VARCHAR(32) | pending/sent/skipped/failed |
| dedup_key | VARCHAR(64) | dedup key per user+job+mode |
| payload_json | JSON | full notification payload snapshot |
| score_snapshot | JSON | score/class snapshot at send time |
| title | VARCHAR(512) | |
| company | VARCHAR(256) | |
| total_score | FLOAT | |
| recommended_resume | VARCHAR(64) | |
| key_reasons | JSON | human-readable list |
| sent_at | DATETIME | |
| created_at | DATETIME | |

### `digests`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| user_id | VARCHAR(64) | owner scope for digest |
| period_start | DATETIME | |
| period_end | DATETIME | |
| generated_at | DATETIME | |
| total_jobs | INT | |
| qualified_count | INT | |
| stretch_count | INT | |
| low_chance_count | INT | |
| blocked_count | INT | |
| channels | JSON | |
| payload_json | JSON | digest payload snapshot |

### `user_preferences`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| user_id | VARCHAR(64) | unique, default="default" |
| require_sponsorship | BOOLEAN | |
| visa_status | VARCHAR(32) | |
| target_job_types | JSON | |
| target_domains | JSON | |
| min_score_threshold | FLOAT | |
| notify_above_score | FLOAT | |
| updated_at | DATETIME | |

### `feedback_events`
| Column | Type | Notes |
|---|---|---|
| id | VARCHAR(64) | PK |
| job_id | VARCHAR(64) | |
| user_id | VARCHAR(64) | |
| action | VARCHAR(32) | applied/skipped/saved/archived |
| resume_used | VARCHAR(64) | |
| stage | VARCHAR(64) | feedback stage snapshot |
| score_snapshot | FLOAT | |
| classification_snapshot | VARCHAR(32) | |
| metadata_json | JSON | free-form metadata |
| notes | TEXT | |
| created_at | DATETIME | |
