"use client";

import { useEffect, useState } from "react";
import { Database } from "lucide-react";
import { getSettings, listConnections, testSavedConnection } from "@/lib/api";
import type { SavedConnection } from "@/types";

type Status = "checking" | "connected" | "disconnected";

export function SiemStatusCard() {
  const [connection, setConnection] = useState<SavedConnection>();
  const [status, setStatus] = useState<Status>("disconnected");

  useEffect(() => {
    async function refreshStatus() {
      try {
        const [settings, connections] = await Promise.all([getSettings(), listConnections()]);
        const active = connections.find((item) => item.id === settings.default_connection_id);
        setConnection(active);
        if (!active) {
          setStatus("disconnected");
          return;
        }
        setStatus("checking");
        const result = await testSavedConnection(active.id);
        setStatus(result.status === "Connected" ? "connected" : "disconnected");
      } catch {
        setConnection(undefined);
        setStatus("disconnected");
      }
    }
    void refreshStatus();
    window.addEventListener("vanguard:connection-updated", refreshStatus);
    return () => window.removeEventListener("vanguard:connection-updated", refreshStatus);
  }, []);

  const label = connection?.connection_type === "wazuh" ? "Wazuh Indexer" : connection ? "Elasticsearch" : "No SIEM connected";
  const state = status === "connected" ? "Connected" : status === "checking" ? "Checking" : "Not connected";
  const indicator = status === "connected" ? "bg-success" : status === "checking" ? "bg-yellow-500" : "bg-danger";

  return <div className="flex min-w-48 items-center gap-3 rounded-lg border border-line bg-canvas px-3 py-2"><Database size={18} className="text-primary" /><div className="min-w-0"><p className="truncate text-xs font-semibold text-ink">{label}</p><p className="truncate text-[11px] text-muted">{connection?.url ?? "Configure a connection in Settings"}</p><p className="mt-0.5 text-[10px] font-semibold text-muted">{state}</p></div><span className={`h-2.5 w-2.5 shrink-0 rounded-full ${indicator}`} aria-label={state} /></div>;
}
