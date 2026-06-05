import { useEffect, useRef } from "react";
import { useAuthStore } from "../store/authStore";
import { useJobStore } from "../store/jobStore";

const MAX_RETRIES = 3;

export function useJobWebSocket(jobId: string) {
  const accessToken = useAuthStore((s) => s.accessToken);
  const { addStep, updateStep, setHitlReviewId, setJobStatus } = useJobStore();
  const retries = useRef(0);
  const ws = useRef<WebSocket | null>(null);
  const unmounted = useRef(false);

  useEffect(() => {
    if (!accessToken || !jobId) return;
    unmounted.current = false;

    function connect() {
      const socket = new WebSocket(
        `ws://localhost:8000/ws/jobs/${jobId}/?token=${accessToken}`
      );
      ws.current = socket;

      socket.onmessage = (e) => {
        let msg: Record<string, unknown>;
        try {
          msg = JSON.parse(e.data as string);
        } catch {
          return;
        }
        const type = msg.type as string;

        if (type === "job_started") {
          addStep(jobId, { agent: "pipeline", status: "running", timestamp: new Date().toISOString() });
          setJobStatus(jobId, "running");
        } else if (type === "agent_node_update" || type === "agent_update") {
          const agent = (msg.node ?? msg.agent) as string;
          const payload = (msg.payload ?? msg.output ?? {}) as Record<string, unknown>;
          const summary = typeof payload.analysis === "string"
            ? payload.analysis.slice(0, 120)
            : typeof payload.verified_analysis === "string"
            ? payload.verified_analysis.slice(0, 120)
            : undefined;
          updateStep(jobId, agent, {
            status: "completed",
            summary,
            timestamp: new Date().toISOString(),
          });
        } else if (type === "hitl_required") {
          const reviewId = msg.review_id as string | undefined;
          if (reviewId) setHitlReviewId(jobId, reviewId);
          setJobStatus(jobId, "awaiting_review");
        } else if (type === "job_completed" || type === "completed") {
          setJobStatus(jobId, "completed");
        } else if (type === "job_failed" || type === "error") {
          setJobStatus(jobId, "failed");
        }
      };

      socket.onclose = () => {
        if (unmounted.current) return;
        if (retries.current < MAX_RETRIES) {
          retries.current += 1;
          setTimeout(connect, 3000);
        }
      };
    }

    connect();
    return () => {
      unmounted.current = true;
      ws.current?.close();
    };
  }, [jobId, accessToken, addStep, updateStep, setHitlReviewId, setJobStatus]);
}
