export type Status = "healthy" | "critical" | "warning" | "neutral";
export type IconName = "analysis" | "reports" | "schema" | "settings" | "history" | "profile";
export interface NavItem { label: string; href: string; icon: IconName; }
export interface Metric { label: string; value: string; status?: Status; detail?: string; }
export interface Insight { label: string; value: string; }
export interface ChartPoint { label: string; value: number; }
export interface InvestigationMessage { role: "user" | "assistant"; text: string; chips?: string[]; }
export interface ReportSection { title: string; body: string; }
export interface ConnectionConfig { name: string; status: string; url: string; defaultConnection: boolean; }
