import { InvestigationWorkspace } from "@/components/InvestigationWorkspace";
import { NavigationRail } from "@/components/NavigationRail";
import { TopAppBar } from "@/components/TopAppBar";
import { SessionHistory } from "@/components/SessionHistory";
export interface DashboardPageProps { }
export default function DashboardPage(_: DashboardPageProps) { return <div className="min-h-screen"><NavigationRail active="Analysis" /><TopAppBar /><div className="min-h-[calc(100vh-88px)] lg:ml-28"><InvestigationWorkspace /><div className="bg-canvas px-5 pb-8 md:px-8"><SessionHistory /></div></div></div>; }
