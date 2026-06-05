import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import client from "../api/client";
import Navbar from "../components/layout/Navbar";
import type { ComplianceReport } from "../types";

const RISK_STYLES: Record<string, string> = {
  High: "bg-red-100 text-red-700",
  Medium: "bg-amber-100 text-amber-700",
  Low: "bg-green-100 text-green-700",
};

export default function ReportPage() {
  const { jobId } = useParams<{ jobId: string }>();

  const { data: report, isLoading, error } = useQuery<ComplianceReport>({
    queryKey: ["report", jobId],
    queryFn: () => client.get(`/reports/${jobId}/`).then((r) => r.data),
  });

  if (isLoading) return <div className="p-8 text-slate-500">Loading report…</div>;
  if (error || !report)
    return (
      <div className="p-8 text-slate-500">
        Report not ready yet — the job may still be running.
      </div>
    );

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="max-w-4xl mx-auto px-4 py-8 space-y-8">
        <div className="flex items-start justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-2xl font-semibold text-slate-800">Compliance Report</h1>
            <p className="text-sm text-slate-500 mt-1">
              Generated {new Date(report.created_at).toLocaleString()}
            </p>
          </div>
          <div className="flex items-center gap-3 flex-wrap">
            <span className="bg-blue-100 text-blue-700 text-sm font-medium px-3 py-1 rounded-full">
              Confidence: {(report.confidence_score * 100).toFixed(0)}%
            </span>
            {report.hitl_interventions > 0 && (
              <span className="bg-amber-100 text-amber-700 text-sm font-medium px-3 py-1 rounded-full">
                {report.hitl_interventions} HITL intervention
                {report.hitl_interventions > 1 ? "s" : ""}
              </span>
            )}
            <a
              href={`/api/reports/${jobId}/export/`}
              target="_blank"
              rel="noreferrer"
              className="bg-slate-800 hover:bg-slate-700 text-white px-4 py-1.5 rounded text-sm font-medium"
            >
              Export PDF
            </a>
          </div>
        </div>

        <section className="bg-white border rounded-lg p-6">
          <h2 className="text-lg font-semibold text-slate-700 mb-3">Executive Summary</h2>
          <p className="text-slate-600 leading-relaxed">{report.executive_summary}</p>
        </section>

        <section className="bg-white border rounded-lg p-6">
          <h2 className="text-lg font-semibold text-slate-700 mb-4">Key Findings</h2>
          {report.findings.length === 0 ? (
            <p className="text-slate-500 text-sm">No findings recorded.</p>
          ) : (
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b text-left text-xs font-medium text-slate-500 uppercase">
                  <th className="pb-2 pr-4 w-1/2">Finding</th>
                  <th className="pb-2 pr-4 w-24">Risk</th>
                  <th className="pb-2">Citations</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {report.findings.map((f, i) => (
                  <tr key={i} className="align-top">
                    <td className="py-3 pr-4 text-slate-700">{f.finding}</td>
                    <td className="py-3 pr-4">
                      <span
                        className={`text-xs font-medium px-2 py-0.5 rounded-full ${RISK_STYLES[f.risk_level] ?? "bg-slate-100 text-slate-600"}`}
                      >
                        {f.risk_level}
                      </span>
                    </td>
                    <td className="py-3 text-slate-500 text-xs">
                      {f.citations?.join(", ") || "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>

        <section className="bg-white border rounded-lg p-6">
          <h2 className="text-lg font-semibold text-slate-700 mb-3">Recommendations</h2>
          {report.recommendations.length === 0 ? (
            <p className="text-slate-500 text-sm">No recommendations recorded.</p>
          ) : (
            <ol className="list-decimal list-inside space-y-2 text-slate-600 text-sm">
              {report.recommendations.map((r, i) => (
                <li key={i}>
                  <span className="font-medium">{r.action}</span>
                  {r.priority && (
                    <span className="ml-2 text-xs text-slate-400">({r.priority})</span>
                  )}
                </li>
              ))}
            </ol>
          )}
        </section>

        <section className="bg-white border rounded-lg p-6">
          <h2 className="text-lg font-semibold text-slate-700 mb-3">Citations</h2>
          {report.citations.length === 0 ? (
            <p className="text-slate-500 text-sm">No citations recorded.</p>
          ) : (
            <ol className="list-decimal list-inside space-y-3 text-sm">
              {report.citations.map((c, i) => (
                <li key={i} className="text-slate-600">
                  <span className="font-medium">{c.source}</span>
                  {c.excerpt && <span className="text-slate-500"> — {c.excerpt}</span>}
                </li>
              ))}
            </ol>
          )}
        </section>

        <Link to={`/jobs/${jobId}`} className="text-sm text-blue-600 hover:underline block">
          ← Back to Job
        </Link>
      </main>
    </div>
  );
}
