"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { primaryNavigation } from "@/lib/navigation";
import { Icon, Shield } from "@/components/ui/Icon";
import { SettingsPanel } from "@/components/SettingsPanel";

export interface NavigationRailProps { active?: string; }

export function NavigationRail({ active = "Analysis" }: NavigationRailProps) {
  const [settingsOpen, setSettingsOpen] = useState(false);
  useEffect(() => {
    const openSettings = () => setSettingsOpen(true);
    window.addEventListener("vanguard:open-settings", openSettings);
    return () => window.removeEventListener("vanguard:open-settings", openSettings);
  }, []);
  return <><aside className="fixed inset-y-0 left-0 z-20 hidden w-28 flex-col items-center border-r border-line bg-surface py-7 lg:flex"><Link href="/dashboard" aria-label="Vanguard AI home" className="mb-16 text-primary"><Shield size={35} fill="currentColor" /></Link><nav className="flex flex-1 flex-col items-center gap-5">{primaryNavigation.map((item) => <Link key={item.label} href={item.href} className={item.label === active ? "flex w-16 flex-col items-center gap-2 rounded-xl bg-primary py-3 text-white" : "flex w-16 flex-col items-center gap-2 rounded-xl py-3 text-muted hover:bg-primary/10"}><Icon name={item.icon} /><span className="text-xs font-semibold">{item.label}</span></Link>)}</nav></aside><SettingsPanel open={settingsOpen} onClose={() => setSettingsOpen(false)} /></>;
}
