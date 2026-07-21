import { BarChart3, Bookmark, BrainCircuit, ChevronRight, CircleUserRound, Database, FileText, History, LayoutDashboard, Lightbulb, Network, Settings, Shield, Sparkles, UserRound, Workflow } from "lucide-react";
import type { IconName } from "@/types";
export interface IconProps { name: IconName; size?: number; }
export function Icon({ name, size = 22 }: IconProps) { const icons = { analysis: LayoutDashboard, reports: Bookmark, schema: Network, settings: Settings, history: History, profile: CircleUserRound }; const Component = icons[name]; return <Component size={size} strokeWidth={2} />; }
export { BarChart3, BrainCircuit, ChevronRight, Database, FileText, History, LayoutDashboard, Lightbulb, Network, Settings, Shield, Sparkles, UserRound, Workflow };
