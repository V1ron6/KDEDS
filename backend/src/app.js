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

app.use(helmet());
app.use(cors());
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
  const html = homeTemplate
    .replace("__SERVER_STATUS__", "active")
    .replace("__TIME__", new Date().toISOString())
    .replace("__UPTIME__", String(Math.round(process.uptime())))
    .replace("__NODE_ENV__", env.nodeEnv)
    .replace("__LLM_STATUS__", llmReachable)
    .replace("__LLM_STATUS_CLASS__", llm.reachable ? "ok" : "warn")
    .replace("__LLM_STATUS_CODE__", String(llm.status_code ?? "n/a"))
    .replace("__LLM_LATENCY__", String(llm.response_time_ms ?? "n/a"))
    .replace("__LLM_URL__", llm.configured_url)
    .replace("__LLM_ERROR__", llm.error ?? "none");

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
  const statusCode = Number(err?.statusCode) || 500;
  res.status(statusCode).json({
    success: false,
    message: statusCode >= 500 ? "Unexpected server error" : err.message,
    request_path: req.originalUrl,
  });
});
