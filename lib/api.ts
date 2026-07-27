import type { ChatResponse, ConnectionTest, InvestigationSession, ReportDocument, SavedConnection, SessionSummary, UserProfile, WorkspaceSettings } from "@/types";

interface ApiEnvelope<T> { success: boolean; message: string; data: T; error?: { code: string; message: string } | null; }

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const token = () => typeof window === "undefined" ? undefined : window.localStorage.getItem("vanguard_access_token");
const headers = () => ({ "Content-Type": "application/json", ...(token() ? { Authorization: `Bearer ${token()}` } : {}) });

function handleUnauthorized(response: Response): void {
  if (response.status !== 401 || typeof window === "undefined") return;
  window.localStorage.removeItem("vanguard_access_token");
  window.localStorage.removeItem("vanguard_active_session");
  if (window.location.pathname !== "/login") window.location.assign("/login");
}

export interface AuthResult { access_token: string; token_type: string; user: { id: string; email: string; role: string }; }

export async function login(email: string, password: string): Promise<AuthResult> { const result = await requestData<AuthResult>("/api/auth/login", { method: "POST", headers: headers(), body: JSON.stringify({ email, password }) }); if (typeof window !== "undefined") window.localStorage.setItem("vanguard_access_token", result.access_token); return result; }
export async function register(email: string, password: string): Promise<AuthResult> { const result = await requestData<AuthResult>("/api/auth/register", { method: "POST", headers: headers(), body: JSON.stringify({ email, password }) }); if (typeof window !== "undefined") window.localStorage.setItem("vanguard_access_token", result.access_token); return result; }
export function logout(): void { if (typeof window !== "undefined") window.localStorage.removeItem("vanguard_access_token"); }
export async function getCurrentUser(): Promise<AuthResult["user"]> { return requestData("/api/auth/me"); }

export async function sendChat(message: string, conversationId?: string): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE_URL}/api/chat`, { method: "POST", headers: headers(), body: JSON.stringify({ message, ...(conversationId ? { conversation_id: conversationId } : {}), connection: "elastic" }) });
  handleUnauthorized(response);
  const envelope = await response.json() as ApiEnvelope<ChatResponse>;
  if (!response.ok || !envelope.success) throw new Error(envelope.error?.message ?? envelope.message ?? "The investigation request failed.");
  return envelope.data;
}

export async function getSettings(): Promise<WorkspaceSettings> { return requestData("/api/settings"); }
export async function updateSettings(settings: Pick<WorkspaceSettings, "default_connection" | "default_connection_id" | "dark_mode" | "timezone" | "model_name" | "temperature" | "max_output_tokens">): Promise<WorkspaceSettings> { return requestData("/api/settings", { method: "PUT", body: JSON.stringify(settings) }); }
export async function getProfile(): Promise<UserProfile> { return requestData("/api/settings/profile"); }
export async function updateProfile(display_name: string): Promise<UserProfile> { return requestData("/api/settings/profile", { method: "PUT", body: JSON.stringify({ display_name }) }); }
export async function changePassword(current_password: string, new_password: string): Promise<void> { await requestData("/api/auth/password", { method: "PUT", body: JSON.stringify({ current_password, new_password }) }); }
export async function updateGeminiSettings(gemini_api_key: string | undefined, model_name: string | null, temperature: number | null, max_output_tokens: number): Promise<WorkspaceSettings> { return requestData("/api/settings/gemini", { method: "PUT", body: JSON.stringify({ ...(gemini_api_key ? { gemini_api_key } : {}), ...(model_name ? { model_name } : {}), ...(temperature !== null ? { temperature } : {}), max_output_tokens }) }); }
export async function listConnections(): Promise<SavedConnection[]> { return requestData("/api/connections"); }
export async function saveConnection(connection: { name: string; connection_type: "elastic" | "wazuh"; url: string; username?: string; password?: string; api_key?: string; verify_ssl: boolean }): Promise<SavedConnection> { return requestData("/api/connections", { method: "POST", body: JSON.stringify(connection) }); }
export async function updateConnection(connectionId: string, connection: { name: string; connection_type: "elastic" | "wazuh"; url: string; username?: string; password?: string; api_key?: string; verify_ssl: boolean }): Promise<SavedConnection> { return requestData(`/api/connections/${connectionId}`, { method: "PUT", body: JSON.stringify(connection) }); }
export async function testConnection(connection: { name: string; connection_type: "elastic" | "wazuh"; url: string; username?: string; password?: string; api_key?: string; verify_ssl: boolean }): Promise<ConnectionTest> { return requestData("/api/connections/test", { method: "POST", body: JSON.stringify(connection) }); }
export async function testSavedConnection(connectionId: string): Promise<ConnectionTest> { return requestData(`/api/connections/${connectionId}/test`, { method: "POST" }); }

async function requestData<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: { ...headers(), ...(init?.headers as Record<string, string> | undefined) },
  });
  handleUnauthorized(response);
  const envelope = await response.json() as ApiEnvelope<T>;
  if (!response.ok || !envelope.success) throw new Error(envelope.error?.message ?? envelope.message ?? "The request failed.");
  return envelope.data;
}

export async function downloadReport(reportId: string, format: "html" | "pdf"): Promise<void> { const response = await fetch(`${API_BASE_URL}/api/report/${reportId}/export?format=${format}`, { headers: { Authorization: `Bearer ${token() ?? ""}` } }); handleUnauthorized(response); if (!response.ok) throw new Error("The report export could not be downloaded."); const blob = await response.blob(); const url = URL.createObjectURL(blob); const anchor = document.createElement("a"); anchor.href = url; anchor.download = `${reportId}.${format}`; anchor.click(); URL.revokeObjectURL(url); }
export async function createReport(sessionId: string, title = "SOC Investigation Report", reportId?: string): Promise<{ report_id: string }> { return requestData("/api/report", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ session_id: sessionId, title, template: "soc_investigation", export_format: "html", ...(reportId ? { report_id: reportId } : {}) }) }); }
export async function getReport(reportId: string): Promise<ReportDocument> { return requestData(`/api/report/${reportId}`); }
export async function listSessions(): Promise<SessionSummary[]> { return requestData("/api/session"); }
export async function getSession(sessionId: string): Promise<InvestigationSession> { return requestData(`/api/session/${sessionId}`); }
export async function renameSession(sessionId: string, title: string): Promise<SessionSummary> { return requestData(`/api/session/${sessionId}`, { method: "PATCH", body: JSON.stringify({ title }) }); }
export async function deleteSession(sessionId: string): Promise<void> { await requestData(`/api/session/${sessionId}`, { method: "DELETE" }); }
