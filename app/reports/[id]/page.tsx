import { NavigationRail } from "@/components/NavigationRail";
import { ReportViewer } from "@/components/ReportViewer";
import { TopAppBar } from "@/components/TopAppBar";
export interface ReportPageProps { params: Promise<{ id: string }>; }
export default async function ReportPage({ params }: ReportPageProps) { const { id } = await params; return <div className="min-h-screen"><NavigationRail active="Reports" /><TopAppBar title="Reports" showConnections={false} /><div className="lg:ml-28"><ReportViewer reportId={id} /></div></div>; }
