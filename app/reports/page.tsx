import { NavigationRail } from "@/components/NavigationRail";
import { SessionHistory } from "@/components/SessionHistory";
import { TopAppBar } from "@/components/TopAppBar";

export default function ReportsPage() { return <div className="min-h-screen"><NavigationRail active="Reports" /><TopAppBar title="Reports" showConnections={false} /><div className="lg:ml-28"><main className="max-w-4xl bg-canvas p-5 md:p-8"><h1 className="text-3xl font-bold">Investigation Reports</h1><p className="mt-3 text-muted">Select a recorded investigation session to review its generated report.</p><div className="mt-8"><SessionHistory /></div></main></div></div>; }
