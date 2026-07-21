import type { ChatResponse, ReportDocument, SessionSummary } from "@/types";

interface ApiEnvelope<T> { success: boolean; message: string; data: T; error?: { code: string; message: string } | null; }

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const token = () => typeof window === "undefined" ? undefined : window.localStorage.getItem("vanguard_access_token");
const headers = () => ({ "Content-Type": "application/json", ...(token() ? { Authorization: `Bearer ${token()}` } : {}) });

export interface AuthResult { access_token: string; token_type: string; user: { id: string; email: string; role: string }; }

export async function login(email: string, password: string): Promise<AuthResult> { const result = await requestData<AuthResult>("/api/auth/login", { method: "POST", headers: headers(), body: JSON.stringify({ email, password }) }); if (typeof window !== "undefined") window.localStorage.setItem("vanguard_access_token", result.access_token); return result; }
export async function register(email: string, password: string): Promise<AuthResult> { const result = await requestData<AuthResult>("/api/auth/register", { method: "POST", headers: headers(), body: JSON.stringify({ email, password }) }); if (typeof window !== "undefined") window.localStorage.setItem("vanguard_access_token", result.access_token); return result; }
export function logout(): void { if (typeof window !== "undefined") window.localStorage.removeItem("vanguard_access_token"); }

export async function sendChat(message: string, conversationId?: string): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE_URL}/api/chat`, { method: "POST", headers: headers(), body: JSON.stringify({ message, conversation_id: conversationId, connection: "elastic" }) });
  const envelope = await response.json() as ApiEnvelope<ChatResponse>;
  if (!response.ok || !envelope.success) throw new Error(envelope.error?.message ?? envelope.message ?? "The investigation request failed.");
  return envelope.data;
}

export async function updateSettings(settings: { default_connection: string; dark_mode: boolean; timezone: string }): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/settings`, { method: "PUT", headers: headers(), body: JSON.stringify(settings) });
  if (!response.ok) throw new Error("Settings could not be saved.");
}

async function requestData<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, init);
  const envelope = await response.json() as ApiEnvelope<T>;
  if (!response.ok || !envelope.success) throw new Error(envelope.error?.message ?? envelope.message ?? "The request failed.");
  return envelope.data;
}

export async function downloadReport(reportId: string, format: "html" | "pdf"): Promise<void> { const response = await fetch(`${API_BASE_URL}/api/report/${reportId}/export?format=${format}`, { headers: { Authorization: `Bearer ${token() ?? ""}` } }); if (!response.ok) throw new Error("The report export could not be downloaded."); const blob = await response.blob(); const url = URL.createObjectURL(blob); const anchor = document.createElement("a"); anchor.href = url; anchor.download = `${reportId}.${format}`; anchor.click(); URL.revokeObjectURL(url); }
export async function createReport(sessionId: string, title = "SOC Investigation Report"): Promise<{ report_id: string }> { return requestData("/api/report", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ session_id: sessionId, title, template: "soc_investigation", export_format: "html" }) }); }
export async function getReport(reportId: string): Promise<ReportDocument> { return requestData(`/api/report/${reportId}`); }
export async function listSessions(): Promise<SessionSummary[]> { return requestData("/api/session"); }
