"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import type { SessionSummary } from "@/types";
import { listSessions } from "@/lib/api";
import { Card } from "@/components/ui/Card";

export function SessionHistory() { const [sessions, setSessions] = useState<SessionSummary[]>([]); useEffect(() => { void listSessions().then(setSessions).catch(() => setSessions([])); }, []); return <Card className="p-5"><h2 className="font-semibold">Session History</h2>{sessions.length ? <ul className="mt-4 space-y-3">{sessions.map((session) => <li key={session.session_id}><Link href={`/dashboard?session=${session.session_id}`} className="block rounded-lg p-3 hover:bg-primary/5"><p className="truncate text-sm font-medium">{session.session_id}</p><p className="mt-1 text-xs text-muted">{session.message_count} message(s) · {session.finding_count} finding(s)</p></Link></li>)}</ul> : <p className="mt-3 text-sm text-muted">No investigations recorded yet.</p>}</Card>; }
