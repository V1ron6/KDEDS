import { Router } from "express";

import { env } from "../config/env.js";
import { getLlmHealthStatus } from "../services/llm.service.js";

export const serverHealthRouter = Router();

const ENDPOINTS = [
  {
    method: "GET",
    path: "/health",
    description: "Basic service heartbeat",
  },
  {
    method: "GET",
    path: "/serverhealth",
    description: "Detailed server and dependency status",
  },
  {
    method: "POST",
    path: "/api/risk",
    description: "Deterministic kidney risk scoring",
  },
  {
    method: "POST",
    path: "/api/assessment",
    description: "Combined risk + LLM explanation",
  },
];

serverHealthRouter.get("/", async (req, res) => {
  const started = Date.now();
  const llm = await getLlmHealthStatus();

  const server = {
    status: "active",
    app_name: env.appName,
    node_env: env.nodeEnv,
    uptime_seconds: Math.round(process.uptime()),
    timestamp: new Date().toISOString(),
    response_time_ms: Date.now() - started,
  };

  res.json({
    success: true,
    data: {
      server,
      llm,
      endpoints: ENDPOINTS,
    },
  });
});
