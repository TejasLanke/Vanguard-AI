"use client";

import type { SessionSummary } from "@/types";
import { Button } from "@/components/ui/Button";

interface SessionSidebarProps {
  sessions: SessionSummary[];
  activeSessionId?: string;
  isLoading?: boolean;
  onSelect: (sessionId: string) => void;
  onNew: () => void;
}

export function SessionSidebar({ sessions, activeSessionId, isLoading = false, onSelect, onNew }: SessionSidebarProps) {
  return <aside className="hidden w-72 shrink-0 border-r border-line bg-surface lg:block"><div className="flex items-center justify-between border-b border-line px-5 py-5"><div><p className="text-xs font-bold uppercase tracking-[0.16em] text-primary">Workspace</p><h2 className="mt-1 text-lg font-semibold">Investigations</h2></div><Button variant="secondary" className="min-h-9 px-3" onClick={onNew} aria-label="Start a new investigation">New</Button></div><div className="h-[calc(100vh-184px)] overflow-y-auto p-3">{isLoading ? <p className="px-3 py-4 text-sm text-muted">Loading history…</p> : sessions.length === 0 ? <div className="px-3 py-4 text-sm leading-6 text-muted">Your investigation history will appear here after your first question.</div> : <ul className="space-y-1">{sessions.map((session) => <li key={session.session_id}><button type="button" onClick={() => onSelect(session.session_id)} className={`w-full rounded-lg px-3 py-3 text-left transition ${activeSessionId === session.session_id ? "bg-primary/10 text-primary" : "text-ink hover:bg-primary/5"}`}><span className="block truncate text-sm font-semibold">Investigation {session.session_id.slice(0, 8)}</span><span className="mt-1 block text-xs text-muted">{session.message_count} messages · {session.finding_count} findings</span><span className="mt-1 block text-[11px] text-muted">{new Date(session.updated_at).toLocaleString()}</span></button></li>)}</ul>}</div></aside>;
}
