"use client";

import { useState } from "react";
import { updateSettings } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";

const tabs = ["General", "SIEM Connections", "AI Settings", "User Preferences"] as const;

export interface SettingsPanelProps { }

export function SettingsPanel(_: SettingsPanelProps) {
  const [active, setActive] = useState<(typeof tabs)[number]>("SIEM Connections");
  const [connection, setConnection] = useState("elastic");
  const [saved, setSaved] = useState(false);
  async function saveSettings() { await updateSettings({ default_connection: connection, dark_mode: false, timezone: "UTC" }); setSaved(true); }
  return <main className="min-w-0 bg-canvas p-6 md:p-10"><div className="mx-auto max-w-5xl"><h1 className="text-3xl font-bold">Settings</h1><p className="mt-2 text-muted">Configure workspace preferences and SIEM connection behavior.</p><div className="mt-8 flex flex-wrap gap-2 border-b border-line">{tabs.map((tab) => <button key={tab} onClick={() => setActive(tab)} className={active === tab ? "border-b-2 border-primary px-4 py-4 text-sm font-semibold text-primary" : "px-4 py-4 text-sm font-semibold text-muted"}>{tab}</button>)}</div>{active === "SIEM Connections" ? <Card className="mt-8 p-6 md:p-8"><div className="flex flex-wrap items-start justify-between gap-4"><div><h2 className="text-xl font-semibold">SIEM connection</h2><p className="mt-1 text-sm text-muted">Credentials are managed by the backend environment and are never stored in the browser.</p></div><span className="rounded-md bg-slate-100 px-3 py-1 text-xs font-semibold text-muted">Status provided by backend</span></div><div className="mt-7 grid gap-5 md:grid-cols-2"><label className="text-sm font-semibold text-muted">Default connection<select value={connection} onChange={(event) => setConnection(event.target.value)} className="mt-2 min-h-12 w-full rounded-lg border border-line bg-surface px-4 text-ink outline-none focus:border-primary"><option value="elastic">Elasticsearch</option><option value="wazuh">Wazuh</option></select></label><label className="text-sm font-semibold text-muted">Connection URL<input placeholder="Configured through backend environment" readOnly className="mt-2 min-h-12 w-full rounded-lg border border-line bg-surface px-4 text-muted outline-none" /></label></div><div className="mt-6 flex items-center justify-end gap-3"><Button variant="secondary">Refresh schema</Button><Button onClick={saveSettings}>Save preference</Button></div>{saved && <p className="mt-4 text-right text-sm text-success" role="status">Preference saved to your account.</p>}</Card> : <Card className="mt-8 p-8"><h2 className="text-xl font-semibold">{active}</h2><p className="mt-3 text-muted">This panel will connect to its backend service when that capability enters scope.</p></Card>}</div></main>;
}
