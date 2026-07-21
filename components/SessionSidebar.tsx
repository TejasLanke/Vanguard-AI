"use client";

import { ChevronLeft, ChevronRight, Pencil, Plus, Trash2 } from "lucide-react";
import type { SessionSummary } from "@/types";
import { Button } from "@/components/ui/Button";

interface SessionSidebarProps {
  sessions: SessionSummary[];
  activeSessionId?: string;
  isLoading?: boolean;
  collapsed: boolean;
  onToggle: () => void;
  onSelect: (sessionId: string) => void;
  onNew: () => void;
  onRename: (session: SessionSummary) => void;
  onDelete: (session: SessionSummary) => void;
}

export function SessionSidebar({ sessions, activeSessionId, isLoading = false, collapsed, onToggle, onSelect, onNew, onRename, onDelete }: SessionSidebarProps) {
  if (collapsed) return <aside className="hidden w-16 shrink-0 border-r border-line bg-surface py-4 lg:flex lg:flex-col lg:items-center"><button type="button" onClick={onToggle} aria-label="Expand investigation sidebar" className="rounded-lg p-3 text-muted transition hover:bg-primary/10 hover:text-primary"><ChevronRight size={20} /></button><button type="button" onClick={onNew} aria-label="Start a new investigation" className="mt-4 rounded-lg p-3 text-muted transition hover:bg-primary/10 hover:text-primary"><Plus size={20} /></button></aside>;
  return <aside className="hidden w-72 shrink-0 border-r border-line bg-surface transition-all duration-300 lg:block"><div className="flex items-center justify-between border-b border-line px-5 py-5"><div><p className="text-xs font-bold uppercase tracking-[0.16em] text-primary">Workspace</p><h2 className="mt-1 text-lg font-semibold">Investigations</h2></div><div className="flex gap-1"><Button variant="secondary" className="min-h-9 px-3" onClick={onNew} aria-label="Start a new investigation">New</Button><button type="button" onClick={onToggle} aria-label="Collapse investigation sidebar" className="rounded-lg p-2 text-muted transition hover:bg-primary/10 hover:text-primary"><ChevronLeft size={18} /></button></div></div><div className="h-[calc(100vh-96px)] overflow-y-auto p-3">{isLoading ? <p className="px-3 py-4 text-sm text-muted">Loading history…</p> : sessions.length === 0 ? <div className="px-3 py-4 text-sm leading-6 text-muted">Your investigation history will appear here after your first question.</div> : <ul className="space-y-1">{sessions.map((session) => <li key={session.session_id} className={activeSessionId === session.session_id ? "rounded-lg bg-primary/10" : "rounded-lg hover:bg-primary/5"}><div className="flex items-start"><button type="button" onClick={() => onSelect(session.session_id)} className={`min-w-0 flex-1 rounded-l-lg px-3 py-3 text-left transition ${activeSessionId === session.session_id ? "text-primary" : "text-ink"}`}><span className="block truncate text-sm font-semibold">{session.title}</span><span className="mt-1 block text-xs text-muted">{session.message_count} messages · {session.finding_count} findings</span><span className="mt-1 block text-[11px] text-muted">{new Date(session.updated_at).toLocaleString()}</span></button><div className="flex shrink-0 gap-0.5 pr-1 pt-2"><button type="button" onClick={() => onRename(session)} aria-label={`Rename ${session.title}`} className="rounded-md p-2 text-muted transition hover:bg-surface hover:text-primary"><Pencil size={15} /></button><button type="button" onClick={() => onDelete(session)} aria-label={`Delete ${session.title}`} className="rounded-md p-2 text-muted transition hover:bg-red-100 hover:text-danger"><Trash2 size={15} /></button></div></div></li>)}</ul>}</div></aside>;
}
