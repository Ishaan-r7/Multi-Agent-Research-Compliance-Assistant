import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import client from "../api/client";
import type { HITLReview } from "../types";

interface Props {
  reviewId: string;
  jobId: string;
}

export default function HITLPanel({ reviewId, jobId }: Props) {
  const qc = useQueryClient();
  const [editing, setEditing] = useState(false);
  const [editText, setEditText] = useState("");
  const [note, setNote] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const { data: review, isLoading } = useQuery<HITLReview>({
    queryKey: ["hitl-review", reviewId],
    queryFn: () => client.get(`/hitl/reviews/${reviewId}/`).then((r) => r.data),
  });

  if (isLoading) return <div className="text-sm text-slate-500">Loading review…</div>;
  if (!review) return null;
  if (review.decision !== "pending")
    return (
      <div className="bg-green-50 border border-green-200 rounded p-4 text-sm text-green-700">
        Review resolved: <strong>{review.decision}</strong>
      </div>
    );

  const resolve = async (decision: string, modifiedOutput?: string) => {
    setSubmitting(true);
    try {
      await client.post(`/hitl/reviews/${reviewId}/resolve/`, {
        decision,
        note,
        ...(modifiedOutput ? { modified_output: { text: modifiedOutput } } : {}),
      });
      qc.invalidateQueries({ queryKey: ["job", jobId] });
      qc.invalidateQueries({ queryKey: ["hitl-review", reviewId] });
    } finally {
      setSubmitting(false);
    }
  };

  const confidence = review.agent_output?.confidence ?? 0;

  return (
    <div className="bg-amber-50 border border-amber-200 rounded-lg p-5 space-y-4">
      <h2 className="font-semibold text-amber-800">Human Review Required</h2>

      <div>
        <div className="flex items-center justify-between mb-1">
          <span className="text-sm text-slate-600">Confidence</span>
          <span className="text-sm font-medium text-slate-700">
            {(confidence * 100).toFixed(0)}%
          </span>
        </div>
        <div className="w-full bg-slate-200 rounded-full h-2">
          <div
            className="h-2 rounded-full bg-amber-400"
            style={{ width: `${confidence * 100}%` }}
          />
        </div>
      </div>

      <div>
        <p className="text-xs font-medium text-slate-500 uppercase mb-1">Agent Output</p>
        {editing ? (
          <textarea
            className="w-full border rounded p-2 text-sm h-40 font-mono"
            value={editText}
            onChange={(e) => setEditText(e.target.value)}
          />
        ) : (
          <div className="bg-white border rounded p-3 text-sm text-slate-700 max-h-48 overflow-y-auto whitespace-pre-wrap">
            {review.agent_output?.verified_analysis}
          </div>
        )}
      </div>

      {review.agent_output?.citations?.length > 0 && (
        <div>
          <p className="text-xs font-medium text-slate-500 uppercase mb-1">Citations</p>
          <ul className="text-sm space-y-1">
            {review.agent_output.citations.map((c, i) => (
              <li key={i} className="text-slate-600">
                <span className="font-medium">{c.source}</span> — {c.excerpt}
              </li>
            ))}
          </ul>
        </div>
      )}

      <div>
        <label className="text-xs font-medium text-slate-500 uppercase block mb-1">
          Reviewer Note
        </label>
        <input
          className="w-full border rounded px-3 py-1.5 text-sm"
          placeholder="Optional note…"
          value={note}
          onChange={(e) => setNote(e.target.value)}
        />
      </div>

      <div className="flex gap-2 flex-wrap">
        {editing ? (
          <>
            <button
              disabled={submitting}
              onClick={() => resolve("modified", editText)}
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-1.5 rounded text-sm disabled:opacity-50"
            >
              Submit Edit
            </button>
            <button
              onClick={() => setEditing(false)}
              className="border px-4 py-1.5 rounded text-sm"
            >
              Cancel
            </button>
          </>
        ) : (
          <>
            <button
              disabled={submitting}
              onClick={() => resolve("approved")}
              className="bg-green-600 hover:bg-green-700 text-white px-4 py-1.5 rounded text-sm disabled:opacity-50"
            >
              Approve
            </button>
            <button
              disabled={submitting}
              onClick={() => resolve("rejected")}
              className="bg-red-600 hover:bg-red-700 text-white px-4 py-1.5 rounded text-sm disabled:opacity-50"
            >
              Reject
            </button>
            <button
              onClick={() => {
                setEditText(review.agent_output?.verified_analysis ?? "");
                setEditing(true);
              }}
              className="border border-slate-300 hover:bg-slate-50 px-4 py-1.5 rounded text-sm"
            >
              Edit & Approve
            </button>
          </>
        )}
      </div>
    </div>
  );
}
