export type Status = "healthy" | "critical" | "warning" | "neutral";
export type IconName = "analysis" | "reports" | "schema" | "settings" | "history" | "profile";
export interface NavItem { label: string; href: string; icon: IconName; }
export interface Metric { label: string; value: string; status?: Status; detail?: string; }
export interface Insight { label: string; value: string; }
export interface InvestigationMessage { role: "user" | "assistant"; text: string; chips?: string[]; }
export interface ChatResponse { conversation_id: string; status: string; summary: string; key_findings: string[]; statistics: Record<string, unknown>; suggested_next_investigation: string | null; tools_used: string[]; tool_results: ToolExecution[]; }
export interface ToolExecution { name: string; arguments: Record<string, unknown>; result: Record<string, unknown>; created_at: string; }
export interface TimelineEvent { id: string; timestamp: string; label: string; detail: string; kind: "user" | "tool" | "finding" | "report"; }
export interface ChartPoint { label: string; value: number; metadata?: Record<string, unknown>; }
export interface ChartSeries { name: string; points: ChartPoint[]; }
export interface ChartSpec { chart_id: string; title: string; chart_type: "line" | "bar" | "pie" | "table" | "placeholder"; series: ChartSeries[]; source_tool?: string | null; available: boolean; note?: string | null; }
export interface ReportDocument { report_id: string; session_id: string; title: string; template: string; generated_at: string; executive_summary: string; investigation_scope: string; timeline: TimelineEvent[]; findings: string[]; evidence: Record<string, unknown>[]; statistics: Record<string, unknown>; charts: ChartSpec[]; ai_analysis: string; recommendations: string[]; appendix: Record<string, unknown>; }
export interface SessionSummary { session_id: string; created_at: string; updated_at: string; message_count: number; finding_count: number; report_count: number; }
export interface ReportSection { title: string; body: string; }
export interface ConnectionConfig { name: string; status: string; url: string; defaultConnection: boolean; }
