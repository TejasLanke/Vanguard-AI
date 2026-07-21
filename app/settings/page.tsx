import { NavigationRail } from "@/components/NavigationRail";
import { SettingsPanel } from "@/components/SettingsPanel";
import { TopAppBar } from "@/components/TopAppBar";
export interface SettingsPageProps { }
export default function SettingsPage(_: SettingsPageProps) { return <div className="min-h-screen"><NavigationRail active="Settings" /><TopAppBar title="Configuration" showConnections={false} /><div className="lg:ml-28"><SettingsPanel /></div></div>; }
