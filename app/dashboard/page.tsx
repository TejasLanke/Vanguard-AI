import { InvestigationShell } from "@/components/InvestigationShell";
import { NavigationRail } from "@/components/NavigationRail";
import { TopAppBar } from "@/components/TopAppBar";
export interface DashboardPageProps { }
export default function DashboardPage(_: DashboardPageProps) { return <div className="min-h-screen"><NavigationRail active="Analysis" /><TopAppBar /><div className="lg:ml-28"><InvestigationShell /></div></div>; }
