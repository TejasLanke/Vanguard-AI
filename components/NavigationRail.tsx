"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { LogOut, Moon, Settings, Sun, UserRound } from "lucide-react";
import { primaryNavigation } from "@/lib/navigation";
import { Icon, Shield } from "@/components/ui/Icon";
import { SettingsPanel } from "@/components/SettingsPanel";
import { getSettings, logout, updateSettings } from "@/lib/api";
import type { WorkspaceSettings } from "@/types";

export interface NavigationRailProps { active?: string; }

export function NavigationRail({ active = "Analysis" }: NavigationRailProps) {
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [settings, setSettings] = useState<WorkspaceSettings>();

  useEffect(() => {
    void getSettings().then((loaded) => {
      setSettings(loaded);
      document.documentElement.classList.toggle("dark", loaded.dark_mode);
    }).catch(() => undefined);
    const openSettings = () => setSettingsOpen(true);
    window.addEventListener("vanguard:open-settings", openSettings);
    return () => window.removeEventListener("vanguard:open-settings", openSettings);
  }, []);

  async function toggleTheme() {
    if (!settings) return;
    const updated = { ...settings, dark_mode: !settings.dark_mode };
    setSettings(updated);
    document.documentElement.classList.toggle("dark", updated.dark_mode);
    try { setSettings(await updateSettings(updated)); } catch { setSettings(settings); document.documentElement.classList.toggle("dark", settings.dark_mode); }
  }

  function openSettings() {
    setDrawerOpen(false);
    setSettingsOpen(true);
  }

  function signOut() {
    logout();
    window.location.assign("/login");
  }

  return <><aside className="fixed inset-y-0 left-0 z-20 hidden w-28 flex-col items-center border-r border-line bg-surface py-7 lg:flex"><Link href="/dashboard" aria-label="Vanguard AI home" className="mb-16 text-primary"><Shield size={35} fill="currentColor" /></Link><nav className="flex flex-1 flex-col items-center gap-5">{primaryNavigation.map((item) => <Link key={item.label} href={item.href} className={item.label === active ? "flex w-16 flex-col items-center gap-2 rounded-xl bg-primary py-3 text-white" : "flex w-16 flex-col items-center gap-2 rounded-xl py-3 text-muted hover:bg-primary/10"}><Icon name={item.icon} /><span className="text-xs font-semibold">{item.label}</span></Link>)}</nav><div className="relative"><button type="button" onClick={() => setDrawerOpen((current) => !current)} aria-label="Open profile and settings" aria-expanded={drawerOpen} className="flex h-12 w-12 items-center justify-center rounded-full border border-line bg-canvas text-primary hover:bg-primary/10"><UserRound size={22} /></button>{drawerOpen && <div className="absolute bottom-0 left-16 z-40 w-60 rounded-xl border border-line bg-surface p-2 shadow-xl"><button type="button" onClick={() => void toggleTheme()} className="flex w-full items-center justify-between rounded-lg px-3 py-3 text-left text-sm font-semibold text-ink hover:bg-primary/5"><span className="flex items-center gap-3">{settings?.dark_mode ? <Moon size={18} className="text-primary" /> : <Sun size={18} className="text-primary" />}Theme</span><span className={settings?.dark_mode ? "relative h-6 w-11 rounded-full bg-primary after:absolute after:right-1 after:top-1 after:h-4 after:w-4 after:rounded-full after:bg-white" : "relative h-6 w-11 rounded-full bg-line after:absolute after:left-1 after:top-1 after:h-4 after:w-4 after:rounded-full after:bg-white"} /></button><button type="button" onClick={openSettings} className="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm font-semibold text-ink hover:bg-primary/5"><Settings size={18} className="text-primary" />Settings</button><button type="button" onClick={signOut} className="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm font-semibold text-danger hover:bg-red-100"><LogOut size={18} />Logout</button></div>}</div></aside><SettingsPanel open={settingsOpen} onClose={() => setSettingsOpen(false)} /></>;
}
