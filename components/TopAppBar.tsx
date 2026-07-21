"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  ChevronDown,
  Database,
  LogOut,
  Moon,
  Settings,
  Shield,
  Sun,
  UserRound,
} from "lucide-react";
import { getSettings, listConnections, logout, testSavedConnection, updateSettings } from "@/lib/api";
import type { SavedConnection, WorkspaceSettings } from "@/types";

type ConnectionState = "checking" | "connected" | "disconnected";

export interface TopAppBarProps { title?: string; }

export function TopAppBar({ title }: TopAppBarProps) {
  const [settings, setSettings] = useState<WorkspaceSettings>();
  const [connections, setConnections] = useState<SavedConnection[]>([]);
  const [connectionState, setConnectionState] = useState<ConnectionState>("disconnected");
  const [drawerOpen, setDrawerOpen] = useState(false);

  useEffect(() => {
    async function loadConnectionStatus() {
      try {
        const [loadedSettings, loadedConnections] = await Promise.all([getSettings(), listConnections()]);
        setSettings(loadedSettings);
        setConnections(loadedConnections);
        document.documentElement.classList.toggle("dark", loadedSettings.dark_mode);
        const activeConnection = loadedConnections.find((item) => item.id === loadedSettings.default_connection_id);
        if (!activeConnection) {
          setConnectionState("disconnected");
          return;
        }
        setConnectionState("checking");
        const result = await testSavedConnection(activeConnection.id);
        setConnectionState(result.status === "Connected" ? "connected" : "disconnected");
      } catch {
        setConnectionState("disconnected");
      }
    }
    void loadConnectionStatus();
    window.addEventListener("vanguard:connection-updated", loadConnectionStatus);
    return () => window.removeEventListener("vanguard:connection-updated", loadConnectionStatus);
  }, []);

  const connection = connections.find((item) => item.id === settings?.default_connection_id);
  const connectionLabel = connection?.connection_type === "wazuh"
    ? "Wazuh Indexer"
    : connection ? "Elasticsearch" : "No SIEM connected";
  const stateLabel = connectionState === "connected" ? "Connected" : connectionState === "checking" ? "Checking" : "Not connected";
  const statusClass = connectionState === "connected" ? "bg-success" : connectionState === "checking" ? "bg-yellow-500" : "bg-danger";

  async function toggleTheme() {
    if (!settings) return;
    const updated = { ...settings, dark_mode: !settings.dark_mode };
    setSettings(updated);
    document.documentElement.classList.toggle("dark", updated.dark_mode);
    try {
      setSettings(await updateSettings(updated));
    } catch {
      setSettings(settings);
      document.documentElement.classList.toggle("dark", settings.dark_mode);
    }
  }

  function openSettings() {
    setDrawerOpen(false);
    window.dispatchEvent(new Event("vanguard:open-settings"));
  }

  function signOut() {
    logout();
    window.location.assign("/login");
  }

  return <header className="relative flex min-h-[88px] items-center justify-between border-b border-line bg-surface px-5 lg:pl-36 lg:pr-8"><Link href="/dashboard" className="flex items-center gap-3 text-primary"><Shield size={32} fill="currentColor" /><span className="hidden text-2xl font-bold tracking-tight sm:block">Vanguard AI</span></Link><div className="flex items-center gap-3"><span className="hidden text-lg font-semibold text-muted xl:block">{title}</span><div className="hidden min-w-56 rounded-lg border border-line bg-canvas px-3 py-2 sm:flex sm:items-center sm:gap-3"><Database size={18} className="text-primary" /><div className="min-w-0"><p className="truncate text-xs font-semibold text-ink">{connectionLabel}</p><p className="truncate text-[11px] text-muted">{connection?.url ?? "Configure a connection in Settings"}</p><p className="mt-0.5 text-[10px] font-semibold text-muted">{stateLabel}</p></div><span className={`h-2.5 w-2.5 shrink-0 rounded-full ${statusClass}`} aria-label={stateLabel} /></div><button type="button" onClick={() => setDrawerOpen((current) => !current)} aria-label="Open account menu" aria-expanded={drawerOpen} className="flex h-11 items-center gap-2 rounded-lg border border-line bg-surface px-3 text-ink hover:bg-primary/5"><UserRound size={20} className="text-primary" /><ChevronDown size={16} className="text-muted" /></button></div>{drawerOpen && <div className="absolute right-5 top-[76px] z-40 w-64 rounded-xl border border-line bg-surface p-2 shadow-xl lg:right-8"><button type="button" onClick={() => void toggleTheme()} className="flex w-full items-center justify-between rounded-lg px-3 py-3 text-left text-sm font-semibold text-ink hover:bg-primary/5"><span className="flex items-center gap-3">{settings?.dark_mode ? <Moon size={18} className="text-primary" /> : <Sun size={18} className="text-primary" />}Theme</span><span className={settings?.dark_mode ? "relative h-6 w-11 rounded-full bg-primary after:absolute after:right-1 after:top-1 after:h-4 after:w-4 after:rounded-full after:bg-white" : "relative h-6 w-11 rounded-full bg-line after:absolute after:left-1 after:top-1 after:h-4 after:w-4 after:rounded-full after:bg-white"} /></button><button type="button" onClick={openSettings} className="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm font-semibold text-ink hover:bg-primary/5"><Settings size={18} className="text-primary" />Settings</button><button type="button" onClick={signOut} className="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm font-semibold text-danger hover:bg-red-100"><LogOut size={18} />Logout</button></div>}</header>;
}
