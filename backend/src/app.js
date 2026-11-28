import cors from "cors";
import express from "express";
import helmet from "helmet";
import morgan from "morgan";
import rateLimit from "express-rate-limit";
import { readFileSync } from "fs";
import { dirname, join } from "path";
import { fileURLToPath } from "url";

import { env } from "./config/env.js";
import { getLlmHealthStatus } from "./services/llm.service.js";

import { assessmentRouter } from "./routes/assessment.routes.js";
import { healthRouter } from "./routes/health.routes.js";
import { riskRouter } from "./routes/risk.routes.js";
import { serverHealthRouter } from "./routes/serverhealth.routes.js";

export const app = express();

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const homeTemplatePath = join(__dirname, "views", "index.html");
const homeTemplate = readFileSync(homeTemplatePath, "utf8");

const escapeHtml = (value) =>
  String(value).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const fill = (template, values) =>
  Object.entries(values).reduce(
    (html, [key, value]) => html.split(key).join(escapeHtml(value)),
    template
  );

app.use(helmet());
app.use(cors({ origin: env.corsOrigin }));
app.use(express.json({ limit: "1mb" }));
app.use(morgan("dev"));
app.use(
  rateLimit({
    windowMs: 60 * 1000,
    max: 120,
    standardHeaders: true,
    legacyHeaders: false,
  })
);

app.get("/", async (req, res) => {
  const llm = await getLlmHealthStatus();
  const llmReachable = llm.reachable ? "reachable" : "unreachable";
  const html = fill(homeTemplate, {
    __SERVER_STATUS__: "active",
    __TIME__: new Date().toISOString(),
    __UPTIME__: Math.round(process.uptime()),
    __NODE_ENV__: env.nodeEnv,
    __LLM_STATUS__: llmReachable,
    __LLM_STATUS_CLASS__: llm.reachable ? "ok" : "warn",
    __LLM_STATUS_CODE__: llm.status_code ?? "n/a",
    __LLM_LATENCY__: llm.response_time_ms ?? "n/a",
    __LLM_URL__: llm.configured_url,
    __LLM_ERROR__: llm.error ?? "none",
  });

  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.status(200).send(html);
});

app.use("/health", healthRouter);
app.use("/serverhealth", serverHealthRouter);
app.use("/api/risk", riskRouter);
app.use("/api/assessment", assessmentRouter);

app.use((req, res) => {
  res.status(404).json({
    success: false,
    message: "Route not found",
  });
});

app.use((err, req, res, next) => {
  console.error(err);
  const statusCode = Number(err?.statusCode || err?.status) || 500;
  res.status(statusCode).json({
    success: false,
    message: statusCode >= 500 ? "Unexpected server error" : err.message,
    request_path: req.originalUrl,
  });
});
