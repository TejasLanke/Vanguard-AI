import { ContextPanel } from "@/components/ContextPanel";
import { InvestigationWorkspace } from "@/components/InvestigationWorkspace";
import { NavigationRail } from "@/components/NavigationRail";
import { TopAppBar } from "@/components/TopAppBar";
export interface DashboardPageProps { }
export default function DashboardPage(_: DashboardPageProps) { return <div className="min-h-screen"><NavigationRail active="Analysis" /><TopAppBar /><div className="grid min-h-[calc(100vh-88px)] lg:ml-28 xl:grid-cols-[minmax(0,1fr)_400px]"><InvestigationWorkspace /><ContextPanel /></div></div>; }
