"use client";

import { useEffect, useState } from "react";
import type { ReportDocument } from "@/types";
import { downloadReport, getReport } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { ChartCard } from "@/components/ChartCard";
import { InvestigationTimeline } from "@/components/InvestigationTimeline";
import { MarkdownMessage } from "@/components/MarkdownMessage";

export function ReportViewer({ reportId }: { reportId: string }) {
  const [report, setReport] = useState<ReportDocument>();
  const [error, setError] = useState<string>();

  useEffect(() => {
    setReport(undefined);
    setError(undefined);
    void getReport(reportId).then(setReport).catch((reason: unknown) => setError(reason instanceof Error ? reason.message : "Report could not be loaded."));
  }, [reportId]);

  async function exportFile(format: "html" | "pdf") {
    try { await downloadReport(reportId, format); } catch (reason) { setError(reason instanceof Error ? reason.message : "The report export could not be downloaded."); }
  }

  if (error && !report) return <div className="p-8 text-danger">{error}</div>;
  if (!report) return <div className="p-8 text-muted" role="status">Loading report…</div>;

  return <div className="space-y-6 p-5 pb-10 md:p-8 animate-fade-up"><div className="flex flex-wrap items-center justify-between gap-4"><div><p className="text-sm uppercase tracking-wider text-primary">{report.template}</p><h2 className="mt-2 text-3xl font-bold">{report.title}</h2></div><div className="flex gap-3"><Button variant="secondary" onClick={() => exportFile("html")}>Download HTML</Button><Button onClick={() => exportFile("pdf")}>Download PDF</Button></div></div>{error && <p className="text-sm text-danger" role="alert">{error}</p>}<Card className="p-6 transition hover:-translate-y-0.5 hover:shadow-card"><h3 className="text-xl font-semibold">Executive Summary</h3><div className="mt-3 leading-7 text-muted"><MarkdownMessage content={report.executive_summary} /></div><p className="mt-5 text-sm text-muted">{report.investigation_scope}</p></Card><InvestigationTimeline events={report.timeline} /><section className="grid gap-6 lg:grid-cols-2"><Card className="p-6 transition hover:-translate-y-0.5 hover:shadow-card"><h3 className="text-xl font-semibold">Findings</h3><ul className="mt-4 list-disc space-y-2 pl-5 text-muted">{(report.findings.length ? report.findings : ["No findings recorded."]).map((finding) => <li key={finding}>{finding}</li>)}</ul></Card><Card className="p-6 transition hover:-translate-y-0.5 hover:shadow-card"><h3 className="text-xl font-semibold">Recommendations</h3><ul className="mt-4 list-disc space-y-2 pl-5 text-muted">{(report.recommendations.length ? report.recommendations : ["No recommendations recorded."]).map((item) => <li key={item}>{item}</li>)}</ul></Card></section><section className="grid gap-6 lg:grid-cols-2">{report.charts.map((chart) => <ChartCard key={chart.chart_id} chart={chart} />)}</section><Card className="p-6"><h3 className="text-xl font-semibold">AI Analysis</h3><div className="mt-3 leading-7 text-muted"><MarkdownMessage content={report.ai_analysis} /></div><h3 className="mt-7 text-xl font-semibold">Statistics</h3><pre className="mt-3 overflow-auto rounded-lg bg-canvas p-4 text-sm">{JSON.stringify(report.statistics, null, 2)}</pre></Card></div>;
}
