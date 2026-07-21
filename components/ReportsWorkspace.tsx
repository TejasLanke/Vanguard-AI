"use client";

import { FileText, PanelLeftClose, PanelLeftOpen } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { listSessions } from "@/lib/api";
import type { SessionSummary } from "@/types";
import { ReportViewer } from "@/components/ReportViewer";

export function ReportsWorkspace() {
  const router = useRouter();
  const params = useSearchParams();
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [collapsed, setCollapsed] = useState(false);
  const reportId = params.get("report");

  useEffect(() => { void listSessions().then(setSessions).catch(() => setSessions([])); }, []);

  const reports = sessions.flatMap((session) => session.report_ids.map((id) => ({ id, session })));
  const openReport = (id: string) => router.push(`/reports?report=${id}`);

  return <main className="h-screen bg-canvas p-3 md:p-5"><section className="flex h-full min-h-0 overflow-hidden rounded-card border border-line bg-surface shadow-card animate-fade-up"><aside className={`${collapsed ? "w-16" : "w-72"} hidden shrink-0 border-r border-line bg-canvas transition-all duration-300 lg:block`}><div className="flex items-center justify-between border-b border-line px-4 py-5">{!collapsed && <div><p className="text-xs font-bold uppercase tracking-[0.16em] text-primary">Workspace</p><h2 className="mt-1 text-lg font-semibold">Reports</h2></div>}<button type="button" onClick={() => setCollapsed((current) => !current)} aria-label="Toggle reports sidebar" className="rounded-lg p-2 text-muted transition hover:bg-primary/10 hover:text-primary">{collapsed ? <PanelLeftOpen size={19} /> : <PanelLeftClose size={19} />}</button></div>{!collapsed && <div className="h-[calc(100vh-96px)] overflow-y-auto p-3">{reports.length ? <ul className="space-y-1">{reports.map(({ id, session }) => <li key={id}><button type="button" onClick={() => openReport(id)} className={reportId === id ? "w-full rounded-lg bg-primary/10 px-3 py-3 text-left text-primary" : "w-full rounded-lg px-3 py-3 text-left text-ink transition hover:bg-primary/5"}><span className="block truncate text-sm font-semibold">{session.title}</span><span className="mt-1 block text-xs text-muted">Generated {new Date(session.updated_at).toLocaleString()}</span></button></li>)}</ul> : <p className="px-2 py-4 text-sm leading-6 text-muted">Generated investigation reports will appear here.</p>}</div>}</aside><div className="flex min-w-0 flex-1 flex-col"><header className="flex shrink-0 items-center gap-3 border-b border-line px-5 py-4 md:px-7"><FileText className="text-primary" size={24} /><div><h1 className="text-lg font-semibold md:text-xl">Investigation Reports</h1><p className="text-xs text-muted">Export-ready security findings and visual evidence</p></div></header><div className="min-h-0 flex-1 overflow-y-auto">{reportId ? <ReportViewer reportId={reportId} /> : <div className="flex h-full flex-col items-center justify-center px-6 text-center"><FileText className="mb-4 text-primary" size={36} /><p className="text-xl font-semibold">Select an investigation report</p><p className="mt-2 max-w-md text-sm leading-6 text-muted">Generate a report from an investigation, then select it here to review findings, charts, and exports.</p></div>}</div></div></section></main>;
}
