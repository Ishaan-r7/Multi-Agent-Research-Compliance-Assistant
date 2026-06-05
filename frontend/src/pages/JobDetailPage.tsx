import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import client from "../api/client";
import { useAuthStore } from "../store/authStore";
import { useJobStore } from "../store/jobStore";
import { useJobWebSocket } from "../hooks/useJobWebSocket";
import Navbar from "../components/layout/Navbar";
import AgentStatusPanel from "../components/AgentStatusPanel";
import HITLPanel from "../components/HITLPanel";
import type { ResearchJob } from "../types";

export default function JobDetailPage() {
  const { id } = useParams<{ id: string }>();
  const user = useAuthStore((s) => s.user);
  const wsStatus = useJobStore((s) => s.jobStatus[id!]);
  const hitlReviewId = useJobStore((s) => s.hitlReviewId[id!]);

  useJobWebSocket(id!);

  const { data: job, isLoading } = useQuery<ResearchJob>({
    queryKey: ["job", id],
    queryFn: () => client.get(`/jobs/${id}/`).then((r) => r.data),
  });

  if (isLoading) return <div className="p-8 text-slate-500">Loading…</div>;
  if (!job) return <div className="p-8 text-red-500">Job not found.</div>;

  const effectiveStatus = wsStatus ?? job.status;
  const canReview = user?.role === "reviewer" || user?.role === "admin";

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="max-w-4xl mx-auto px-4 py-8 space-y-6">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-semibold text-slate-800">{job.title}</h1>
            <p className="text-sm text-slate-500 mt-1">
              <span className="font-medium">{job.domain}</span> ·{" "}
              {new Date(job.created_at).toLocaleString()}
            </p>
          </div>
          <span className="text-sm font-medium bg-slate-100 text-slate-700 px-3 py-1 rounded-full capitalize">
            {effectiveStatus.replace("_", " ")}
          </span>
        </div>

        <div className="bg-white border rounded-lg p-5">
          <p className="text-xs font-medium text-slate-400 uppercase mb-1">Query</p>
          <p className="text-slate-700 text-sm">{job.query}</p>
        </div>

        <AgentStatusPanel jobId={id!} />

        {effectiveStatus === "awaiting_review" && (
          canReview && hitlReviewId ? (
            <HITLPanel reviewId={hitlReviewId} jobId={id!} />
          ) : (
            <div className="bg-amber-50 border border-amber-200 rounded-lg p-5 text-sm text-amber-700">
              Awaiting human review — a reviewer will evaluate this job before it continues.
            </div>
          )
        )}

        {effectiveStatus === "completed" && (
          <div className="flex items-center gap-3">
            <Link
              to={`/reports/${id}`}
              className="bg-green-600 hover:bg-green-700 text-white px-5 py-2 rounded text-sm font-medium"
            >
              View Report
            </Link>
          </div>
        )}

        {effectiveStatus === "failed" && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-sm text-red-700">
            This job failed. Check logs or retry from the dashboard.
          </div>
        )}

        <Link to="/dashboard" className="text-sm text-blue-600 hover:underline block">
          ← Back to Dashboard
        </Link>
      </main>
    </div>
  );
}
