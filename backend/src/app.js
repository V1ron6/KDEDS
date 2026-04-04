import cors from "cors";
import express from "express";
import helmet from "helmet";
import morgan from "morgan";
import rateLimit from "express-rate-limit";

import { assessmentRouter } from "./routes/assessment.routes.js";
import { healthRouter } from "./routes/health.routes.js";
import { riskRouter } from "./routes/risk.routes.js";

export const app = express();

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

app.use("/health", healthRouter);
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
