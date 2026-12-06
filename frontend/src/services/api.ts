import axios, { AxiosError } from 'axios';
import type {
  HealthResponse,
  MetricsResponse,
  RootResponse,
  SystemStatusResponse,
} from '../types/api';

/**
 * Resolve API base URL from environment or fallback to local default,
 * stripping any trailing slashes so endpoint paths always join cleanly.
 */
const rawBaseUrl = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.trim();
export const API_BASE_URL = (rawBaseUrl || 'http://localhost:8000').replace(/\/+$/, '');
export const IS_LOCAL_API =
  API_BASE_URL.includes('localhost') || API_BASE_URL.includes('127.0.0.1');

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  // Allow enough time for free-tier backend cold starts (e.g. Render spin-up)
  timeout: 45000,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
});

/**
 * Handle API error formatting.
 */
export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const axiosErr = error as AxiosError<{ message?: string; detail?: string }>;
    if (axiosErr.response?.data?.message) {
      return axiosErr.response.data.message;
    }
    if (axiosErr.response?.data?.detail) {
      return axiosErr.response.data.detail;
    }
    if (axiosErr.code === 'ECONNABORTED') {
      return `Request to ${API_BASE_URL} timed out. If the backend is on a free-tier host, it may still be waking up—please retry.`;
    }
    if (axiosErr.code === 'ERR_NETWORK') {
      return IS_LOCAL_API
        ? `Unable to connect to backend at ${API_BASE_URL}. Ensure FastAPI is running on port 8000.`
        : `Unable to reach backend at ${API_BASE_URL}. Check that the API service is online and CORS allows this domain.`;
    }
    return axiosErr.message;
  }
  return 'An unexpected network error occurred.';
}

/**
 * CloudOps Sentinel API Service functions.
 */
export const sentinelApi = {
  /**
   * Root welcome endpoint
   */
  async getRoot(): Promise<RootResponse> {
    const res = await apiClient.get<RootResponse>('/');
    return res.data;
  },

  /**
   * Comprehensive health check
   */
  async getHealth(): Promise<HealthResponse> {
    const res = await apiClient.get<HealthResponse>('/health');
    return res.data;
  },

  /**
   * System & Deployment status
   */
  async getStatus(): Promise<SystemStatusResponse> {
    const res = await apiClient.get<SystemStatusResponse>('/api/v1/status');
    return res.data;
  },

  /**
   * Simulated Cloud Infrastructure Metrics & Telemetry
   */
  async getMetrics(): Promise<MetricsResponse> {
    const res = await apiClient.get<MetricsResponse>('/api/v1/metrics');
    return res.data;
  },
};
