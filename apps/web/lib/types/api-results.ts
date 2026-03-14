export type DataSource = "real-api" | "mock-fallback" | "mock-forced";

export interface ApiSuccess<T> {
  ok: true;
  data: T;
  source: DataSource;
  warning?: string;
}

export interface ApiFailure {
  ok: false;
  error: string;
  status?: number;
  source: "real-api" | "none";
}

export type ApiResult<T> = ApiSuccess<T> | ApiFailure;
