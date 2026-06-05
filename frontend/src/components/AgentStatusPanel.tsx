import { useJobStore } from "../store/jobStore";

const AGENT_ORDER = [
  "planner",
  "retriever",
  "analyst",
  "verifier",
  "confidence_check",
  "synthesizer",
];

function StatusIcon({ status }: { status: string }) {
  if (status === "running")
    return (
      <span className="inline-block w-5 h-5 rounded-full border-2 border-blue-500 border-t-transparent animate-spin" />
    );
  if (status === "completed")
    return <span className="text-green-500 text-lg">✓</span>;
  if (status === "error")
    return <span className="text-red-500 text-lg">✗</span>;
  return <span className="w-5 h-5 rounded-full border-2 border-slate-300 inline-block" />;
}

export default function AgentStatusPanel({ jobId }: { jobId: string }) {
  const steps = useJobStore((s) => s.agentSteps[jobId] ?? []);
  const stepMap = Object.fromEntries(steps.map((s) => [s.agent, s]));

  return (
    <div className="bg-white border rounded-lg p-5 space-y-1">
      <h2 className="font-semibold text-slate-700 mb-3">Agent Pipeline</h2>
      <ol className="relative border-l border-slate-200 ml-2 space-y-4">
        {AGENT_ORDER.map((agent) => {
          const step = stepMap[agent];
          const status = step?.status ?? "pending";
          return (
            <li key={agent} className="ml-5">
              <span className="absolute -left-3 flex items-center justify-center w-6 h-6 bg-white rounded-full ring-1 ring-slate-200">
                <StatusIcon status={status} />
              </span>
              <p className="font-medium text-slate-800 capitalize">
                {agent.replace("_", " ")}
              </p>
              {step?.timestamp && (
                <time className="text-xs text-slate-400">
                  {new Date(step.timestamp).toLocaleTimeString()}
                </time>
              )}
              {step?.summary && (
                <p className="text-sm text-slate-500 mt-0.5 line-clamp-2">{step.summary}</p>
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}
