import { InvestigationShell } from "@/components/InvestigationShell";
import { NavigationRail } from "@/components/NavigationRail";
export interface DashboardPageProps { }
export default function DashboardPage(_: DashboardPageProps) { return <div className="min-h-screen"><NavigationRail active="Analysis" /><div className="lg:ml-28"><InvestigationShell /></div></div>; }
