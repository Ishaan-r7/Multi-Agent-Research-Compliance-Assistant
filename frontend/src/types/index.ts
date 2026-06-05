export type Role = "analyst" | "reviewer" | "admin";

export interface User {
  id: string;
  username: string;
  email: string;
  role: Role;
}

export interface ResearchJob {
  id: string;
  title: string;
  query: string;
  domain: string;
  status: "pending" | "running" | "awaiting_review" | "completed" | "failed";
  created_at: string;
}

export interface AgentStep {
  agent: string;
  status: "pending" | "running" | "completed" | "error";
  summary?: string;
  timestamp?: string;
}

export interface Citation {
  claim: string;
  source: string;
  excerpt: string;
}

export interface HITLReview {
  id: string;
  job: string;
  triggered_by: string;
  agent_output: {
    verified_analysis: string;
    confidence: number;
    citations: Citation[];
  };
  decision: "pending" | "approved" | "rejected" | "modified";
  reviewer_note: string;
  modified_output: { text: string } | null;
  created_at: string;
  resolved_at: string | null;
}

export interface Finding {
  section: string;
  finding: string;
  risk_level: "High" | "Medium" | "Low";
  citations: string[];
}

export interface ComplianceReport {
  id: string;
  job: string;
  executive_summary: string;
  findings: Finding[];
  recommendations: { action: string; priority: string; citation: string }[];
  citations: Citation[];
  confidence_score: number;
  hitl_interventions: number;
  created_at: string;
}
