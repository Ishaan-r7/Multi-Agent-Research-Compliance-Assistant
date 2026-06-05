import { create } from "zustand";
import type { AgentStep } from "../types";

interface JobStore {
  agentSteps: Record<string, AgentStep[]>;
  hitlReviewId: Record<string, string>;
  jobStatus: Record<string, string>;
  addStep: (jobId: string, step: AgentStep) => void;
  updateStep: (jobId: string, agent: string, update: Partial<AgentStep>) => void;
  setHitlReviewId: (jobId: string, reviewId: string) => void;
  setJobStatus: (jobId: string, status: string) => void;
}

export const useJobStore = create<JobStore>((set) => ({
  agentSteps: {},
  hitlReviewId: {},
  jobStatus: {},

  addStep: (jobId, step) =>
    set((s) => ({
      agentSteps: {
        ...s.agentSteps,
        [jobId]: [...(s.agentSteps[jobId] ?? []), step],
      },
    })),

  updateStep: (jobId, agent, update) =>
    set((s) => {
      const steps = s.agentSteps[jobId] ?? [];
      const idx = steps.findIndex((st) => st.agent === agent);
      let updated: AgentStep[];
      if (idx >= 0) {
        updated = steps.map((st, i) => (i === idx ? { ...st, ...update } : st));
      } else {
        updated = [...steps, { agent, status: "running", ...update }];
      }
      return { agentSteps: { ...s.agentSteps, [jobId]: updated } };
    }),

  setHitlReviewId: (jobId, reviewId) =>
    set((s) => ({ hitlReviewId: { ...s.hitlReviewId, [jobId]: reviewId } })),

  setJobStatus: (jobId, status) =>
    set((s) => ({ jobStatus: { ...s.jobStatus, [jobId]: status } })),
}));
