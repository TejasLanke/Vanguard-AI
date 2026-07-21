import type { NavItem } from "@/types";

export const primaryNavigation: NavItem[] = [
  { label: "Analysis", href: "/dashboard", icon: "analysis" },
  { label: "Reports", href: "/reports", icon: "reports" },
  { label: "Schema", href: "/settings", icon: "schema" },
];

export const utilityNavigation: NavItem[] = [
  { label: "History", href: "/dashboard", icon: "history" },
  { label: "Settings", href: "/settings", icon: "settings" },
];
