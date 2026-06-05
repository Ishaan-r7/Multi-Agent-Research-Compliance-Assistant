import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import client from "../api/client";
import { useAuthStore } from "../store/authStore";
import Navbar from "../components/layout/Navbar";
import type { ResearchJob, HITLReview } from "../types";

const STATUS_STYLES: Record<string, string> = {
  pending: "bg-slate-100 text-slate-600",
  running: "bg-blue-100 text-blue-700 animate-pulse",
  awaiting_review: "bg-amber-100 text-amber-700",
  completed: "bg-green-100 text-green-700",
  failed: "bg-red-100 text-red-700",
};

export default function DashboardPage() {
  const user = useAuthStore((s) => s.user);

  const { data: jobs = [], isLoading } = useQuery<ResearchJob[]>({
    queryKey: ["jobs"],
    queryFn: () => client.get("/jobs/").then((r) => r.data),
  });

  const { data: reviews = [] } = useQuery<HITLReview[]>({
    queryKey: ["hitl-reviews"],
    queryFn: () => client.get("/hitl/reviews/").then((r) => r.data),
    enabled: user?.role === "reviewer" || user?.role === "admin",
  });

  const pendingCount = reviews.filter((r) => r.decision === "pending").length;

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="max-w-5xl mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-semibold text-slate-800">Research Jobs</h1>
          <div className="flex items-center gap-3">
            {(user?.role === "reviewer" || user?.role === "admin") && pendingCount > 0 && (
              <Link
                to="/reviews"
                className="bg-amber-100 text-amber-700 px-3 py-1.5 rounded-full text-sm font-medium hover:bg-amber-200"
              >
                {pendingCount} pending review{pendingCount > 1 ? "s" : ""}
              </Link>
            )}
            <Link
              to="/jobs/new"
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded text-sm font-medium"
            >
              + New Job
            </Link>
          </div>
        </div>

        {isLoading && <p className="text-slate-500">Loading…</p>}

        {!isLoading && jobs.length === 0 && (
          <div className="text-center py-16 text-slate-400">
            <p className="text-lg">No jobs yet.</p>
            <Link to="/jobs/new" className="text-blue-600 hover:underline mt-2 inline-block text-sm">
              Create your first research job →
            </Link>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {jobs.map((job) => (
            <Link
              key={job.id}
              to={`/jobs/${job.id}`}
              className="bg-white rounded-lg border p-5 hover:shadow-md transition-shadow"
            >
              <div className="flex items-start justify-between gap-2 mb-2">
                <h2 className="font-medium text-slate-800 line-clamp-2">{job.title}</h2>
                <span className="shrink-0 text-xs font-medium bg-slate-100 text-slate-600 px-2 py-0.5 rounded">
                  {job.domain}
                </span>
              </div>
              <span
                className={`inline-block text-xs font-medium px-2 py-0.5 rounded-full mb-3 ${STATUS_STYLES[job.status] ?? ""}`}
              >
                {job.status.replace("_", " ")}
              </span>
              <p className="text-xs text-slate-400">
                {new Date(job.created_at).toLocaleDateString()}
              </p>
            </Link>
          ))}
        </div>
      </main>
    </div>
  );
}
