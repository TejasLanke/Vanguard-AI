import { Suspense } from "react";
import { NavigationRail } from "@/components/NavigationRail";
import { ReportsWorkspace } from "@/components/ReportsWorkspace";

export default function ReportsPage() {
  return <div className="min-h-screen"><NavigationRail active="Reports" /><div className="lg:ml-28"><Suspense fallback={<main className="h-screen bg-canvas p-3 md:p-5"><div className="h-full animate-soft-pulse rounded-card border border-line bg-surface" /></main>}><ReportsWorkspace /></Suspense></div></div>;
}
