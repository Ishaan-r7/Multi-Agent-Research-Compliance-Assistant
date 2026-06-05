import { useState, type FormEvent, type ChangeEvent } from "react";
import { useNavigate } from "react-router-dom";
import client from "../api/client";
import Navbar from "../components/layout/Navbar";

const DOMAINS = ["HIPAA", "SOC2", "GDPR", "General"];

export default function NewJobPage() {
  const navigate = useNavigate();
  const [title, setTitle] = useState("");
  const [query, setQuery] = useState("");
  const [domain, setDomain] = useState("HIPAA");
  const [files, setFiles] = useState<File[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleFiles = (e: ChangeEvent<HTMLInputElement>) => {
    setFiles(Array.from(e.target.files ?? []));
  };

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const { data: job } = await client.post("/jobs/", { title, query, domain });
      for (const file of files) {
        const fd = new FormData();
        fd.append("file", file);
        await client.post(`/jobs/${job.id}/documents/`, fd);
      }
      await client.post(`/jobs/${job.id}/run/`);
      navigate(`/jobs/${job.id}`);
    } catch {
      setError("Failed to create job. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="max-w-2xl mx-auto px-4 py-8">
        <h1 className="text-2xl font-semibold text-slate-800 mb-6">New Research Job</h1>
        <form onSubmit={submit} className="bg-white rounded-xl border p-6 space-y-5">
          <div>
            <label className="block text-sm font-medium text-slate-600 mb-1">Title</label>
            <input
              className="w-full border rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. HIPAA PHI Handling Review"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-600 mb-1">
              Research Query
            </label>
            <textarea
              rows={4}
              className="w-full border rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Describe what you want to research…"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-600 mb-1">Domain</label>
            <select
              className="w-full border rounded px-3 py-2 text-sm"
              value={domain}
              onChange={(e) => setDomain(e.target.value)}
            >
              {DOMAINS.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-600 mb-1">
              Documents <span className="text-slate-400 font-normal">(optional)</span>
            </label>
            <input
              type="file"
              multiple
              accept=".pdf,.txt"
              onChange={handleFiles}
              className="block w-full text-sm text-slate-500 file:mr-3 file:py-1.5 file:px-3 file:rounded file:border-0 file:text-sm file:bg-slate-100 file:text-slate-700 hover:file:bg-slate-200"
            />
            {files.length > 0 && (
              <p className="text-xs text-slate-400 mt-1">{files.length} file(s) selected</p>
            )}
          </div>
          {error && <p className="text-red-500 text-sm">{error}</p>}
          <div className="flex gap-3 pt-1">
            <button
              type="submit"
              disabled={loading}
              className="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded text-sm font-medium disabled:opacity-50"
            >
              {loading ? "Submitting…" : "Run Analysis"}
            </button>
            <button
              type="button"
              onClick={() => navigate("/dashboard")}
              className="border px-5 py-2 rounded text-sm text-slate-600 hover:bg-slate-50"
            >
              Cancel
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}
