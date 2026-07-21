"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Bell, CircleUserRound, Shield } from "lucide-react";

import { logout } from "@/lib/api";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";

export interface TopAppBarProps { showConnections?: boolean; title?: string; }

export function TopAppBar({ showConnections = true, title }: TopAppBarProps) {
  const router = useRouter();
  function signOut() { logout(); router.push("/login"); }
  return <header className="flex min-h-[88px] items-center justify-between border-b border-line bg-surface px-6 lg:pl-36 lg:pr-8"><Link href="/dashboard" className="flex items-center gap-3 text-primary"><Shield size={32} fill="currentColor" /><span className="text-2xl font-bold tracking-tight">Vanguard AI</span></Link>{title && <span className="hidden text-lg font-semibold text-muted md:block">{title}</span>}{showConnections && <div className="flex items-center gap-5"><div className="hidden items-center gap-7 text-sm font-semibold md:flex"><span className="border-b-2 border-primary py-4 text-primary">Elastic</span><span className="text-muted">Wazuh</span></div><Badge tone="success">Connection Status: Healthy</Badge><Bell className="text-muted" /><CircleUserRound className="text-muted" size={34} /><Button variant="ghost" onClick={signOut}>Logout</Button></div>}</header>;
}
