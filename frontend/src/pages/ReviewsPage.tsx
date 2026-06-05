import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import client from "../api/client";
import Navbar from "../components/layout/Navbar";
import type { HITLReview } from "../types";

export default function ReviewsPage() {
  const { data: reviews = [], isLoading } = useQuery<HITLReview[]>({
    queryKey: ["hitl-reviews"],
    queryFn: () => client.get("/hitl/reviews/").then((r) => r.data),
  });

  const pending = reviews.filter((r) => r.decision === "pending");

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="max-w-5xl mx-auto px-4 py-8">
        <h1 className="text-2xl font-semibold text-slate-800 mb-6">Pending Reviews</h1>

        {isLoading && <p className="text-slate-500">Loading…</p>}

        {!isLoading && pending.length === 0 && (
          <p className="text-slate-400 py-12 text-center">No pending reviews.</p>
        )}

        {pending.length > 0 && (
          <div className="bg-white border rounded-lg overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 border-b">
                <tr className="text-left text-xs font-medium text-slate-500 uppercase">
                  <th className="px-4 py-3">Job ID</th>
                  <th className="px-4 py-3">Triggered By</th>
                  <th className="px-4 py-3">Confidence</th>
                  <th className="px-4 py-3">Created</th>
                  <th className="px-4 py-3" />
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {pending.map((review) => (
                  <tr key={review.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-mono text-xs text-slate-500">
                      {review.job.slice(0, 8)}…
                    </td>
                    <td className="px-4 py-3 text-slate-700">{review.triggered_by}</td>
                    <td className="px-4 py-3 text-slate-700">
                      {review.agent_output?.confidence != null
                        ? `${(review.agent_output.confidence * 100).toFixed(0)}%`
                        : "—"}
                    </td>
                    <td className="px-4 py-3 text-slate-500">
                      {new Date(review.created_at).toLocaleString()}
                    </td>
                    <td className="px-4 py-3">
                      <Link
                        to={`/jobs/${review.job}`}
                        className="text-blue-600 hover:underline text-sm font-medium"
                      >
                        Review →
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </main>
    </div>
  );
}
