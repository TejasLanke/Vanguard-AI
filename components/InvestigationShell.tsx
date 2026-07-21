"use client";

import { useCallback, useEffect, useState } from "react";
import { deleteSession, listSessions, renameSession } from "@/lib/api";
import type { SessionSummary } from "@/types";
import { InvestigationWorkspace } from "@/components/InvestigationWorkspace";
import { SessionSidebar } from "@/components/SessionSidebar";

const ACTIVE_SESSION_KEY = "vanguard_active_session";

export function InvestigationShell() {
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
  async function renameSavedSession(session: SessionSummary) { const title = window.prompt("Rename investigation", session.title)?.trim(); if (!title || title === session.title) return; await renameSession(session.session_id, title); await refreshSessions(); }
  async function deleteSavedSession(session: SessionSummary) { if (!window.confirm(`Delete “${session.title}”? This permanently removes its messages, tool results, reports, and AI context.`)) return; await deleteSession(session.session_id); if (activeSessionId === session.session_id) startNewInvestigation(); await refreshSessions(); }

  return <div className="flex min-h-screen min-w-0"><SessionSidebar sessions={sessions} activeSessionId={activeSessionId} isLoading={isLoading} collapsed={sidebarCollapsed} onToggle={() => setSidebarCollapsed((current) => !current)} onSelect={selectSession} onNew={startNewInvestigation} onRename={(session) => void renameSavedSession(session)} onDelete={(session) => void deleteSavedSession(session)} /><div className="min-w-0 flex-1"><InvestigationWorkspace key={activeSessionId ?? "new-investigation"} sessionId={activeSessionId} onSessionChange={sessionChanged} /></div></div>;
}
