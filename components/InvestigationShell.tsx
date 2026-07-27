"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { createReport, deleteSession, listSessions, renameSession } from "@/lib/api";
import type { SessionSummary } from "@/types";
import { InvestigationWorkspace } from "@/components/InvestigationWorkspace";
import { SessionSidebar } from "@/components/SessionSidebar";

const ACTIVE_SESSION_KEY = "vanguard_active_session";

export function InvestigationShell() {
  const router = useRouter();
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string>();
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  const refreshSessions = useCallback(async () => {
    try { setSessions(await listSessions()); } catch { setSessions([]); } finally { setIsLoading(false); }
  }, []);

  useEffect(() => {
    const requested = new URLSearchParams(window.location.search).get("session");
    const stored = window.localStorage.getItem(ACTIVE_SESSION_KEY);
    const sessionId = requested ?? stored;
    if (sessionId) {
      window.localStorage.setItem(ACTIVE_SESSION_KEY, sessionId);
      setActiveSessionId(sessionId);
    }
    void refreshSessions();
  }, [refreshSessions]);

  function selectSession(sessionId: string) { window.localStorage.setItem(ACTIVE_SESSION_KEY, sessionId); setActiveSessionId(sessionId); }
  function startNewInvestigation() { window.localStorage.removeItem(ACTIVE_SESSION_KEY); setActiveSessionId(undefined); }
  function sessionChanged(sessionId: string) { window.localStorage.setItem(ACTIVE_SESSION_KEY, sessionId); setActiveSessionId(sessionId); void refreshSessions(); }
  async function renameSavedSession(session: SessionSummary, title: string) { await renameSession(session.session_id, title); await refreshSessions(); }
  async function generateSessionReport(session: SessionSummary) { const report = await createReport(session.session_id, "SOC Investigation Report", session.report_ids[0]); await refreshSessions(); router.push(`/reports?report=${report.report_id}`); }
  async function deleteSavedSession(session: SessionSummary) { if (!window.confirm(`Delete “${session.title}”? This permanently removes its messages, tool results, reports, and AI context.`)) return; await deleteSession(session.session_id); if (activeSessionId === session.session_id) startNewInvestigation(); await refreshSessions(); }

  return <div className="flex min-h-screen min-w-0"><SessionSidebar sessions={sessions} activeSessionId={activeSessionId} isLoading={isLoading} collapsed={sidebarCollapsed} onToggle={() => setSidebarCollapsed((current) => !current)} onSelect={selectSession} onNew={startNewInvestigation} onRename={renameSavedSession} onReport={generateSessionReport} onDelete={(session) => void deleteSavedSession(session)} /><div className="min-w-0 flex-1"><InvestigationWorkspace key={activeSessionId ?? "new-investigation"} sessionId={activeSessionId} onSessionChange={sessionChanged} /></div></div>;
}
