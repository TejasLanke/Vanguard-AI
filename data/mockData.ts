import type { ChartPoint, ConnectionConfig, InvestigationMessage, Metric, NavItem, ReportSection } from "@/types";

export const navItems: NavItem[] = [
  { label: "Analysis", href: "/dashboard", icon: "analysis" }, { label: "Reports", href: "/reports/malware-882", icon: "reports" }, { label: "Schema", href: "/settings", icon: "schema" },
];
export const utilityNavItems: NavItem[] = [{ label: "History", href: "/dashboard", icon: "history" }, { label: "Settings", href: "/settings", icon: "settings" }];
export const investigationMessages: InvestigationMessage[] = [
  { role: "user", text: "Show failed VPN logins from yesterday" },
  { role: "assistant", text: "I found 124 failed VPN logins across the fleet. The majority appear to be targeted at the edge gateway in Dublin. Here is the breakdown:", chips: ["Geo: Ireland (82)", "User: admin (44)", "Auth: RADIUS (124)"] },
];
export const investigationMetrics: Metric[] = [{ label: "Total alerts", value: "124" }, { label: "Critical", value: "12", status: "critical" }, { label: "Affected hosts", value: "8" }, { label: "Top source IP", value: "192.168.1.50", status: "neutral" }];
export const alertTrend: ChartPoint[] = [{ label: "00:00", value: 24 }, { label: "04:00", value: 38 }, { label: "08:00", value: 28 }, { label: "12:00", value: 64 }, { label: "16:00", value: 44 }, { label: "20:00", value: 56 }];
export const generatedQuery = `GET /security-events/_search\n{\n  "query": {\n    "bool": {\n      "must": [\n        { "match": { "event.type": "failed_login" } },\n        { "match": { "provider": "vpn" } }\n      ],\n      "filter": [{ "range": { "@timestamp": { "gte": "now-1d/d", "lt": "now/d" } } }]\n    }\n  },\n  "aggs": { "by_ip": { "terms": { "field": "source.ip" } } }\n}`;
export const contextExplanation = "The assistant mapped the natural-language time range to a 24-hour filter, identified VPN as the provider context, and resolved failed logins to the ECS event action schema.";
export const threatHint = "The source IP 192.168.1.50 has been seen in 4 other investigations this week. Recommend blocking at the perimeter.";
export const reportSections: ReportSection[] = [
  { title: "Executive Summary", body: "On October 23, 2023, at approximately 04:12 UTC, Vanguard AI detected anomalous egress traffic originating from the Finance Segment database cluster. Further analysis identified a sophisticated lateral movement attempt employing a variant of the BlackByte Ransomware. The attack targeted high-value assets with the intent of data exfiltration and encryption. Vanguard's automated response mitigated 85% of the primary threat vector within 4 minutes of detection." },
  { title: "Key Findings", body: "The investigation identified 14 affected nodes, 240 MB of suspected exfiltration, and an incident severity score of 9.2 CVSS. The primary attack path originated in the Finance Segment and moved laterally toward high-value database assets." },
  { title: "Impact Statistics", body: "Affected assets: 14 nodes. Data exfiltrated: 240 MB. Classification: Strictly confidential." },
  { title: "Attack Timeline", body: "04:12 UTC — anomalous egress detected. 04:14 UTC — lateral movement confirmed. 04:16 UTC — automated mitigation completed." },
  { title: "AI Recommendations", body: "Rotate credentials for affected service accounts, isolate the Finance Segment database cluster, and validate endpoint controls against the BlackByte ransomware family." },
];
export const connections: ConnectionConfig[] = [{ name: "Elastic", status: "Healthy", url: "https://elastic.sentinel.local:9200", defaultConnection: true }, { name: "Wazuh", status: "Not configured", url: "https://wazuh.sentinel.local", defaultConnection: false }];
export const settingsTabs = ["General", "SIEM Connections", "AI Settings", "User Preferences"] as const;
