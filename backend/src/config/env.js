import dotenv from "dotenv";

dotenv.config();

export const env = {
  appName: process.env.APP_NAME || "KEDS Backend",
  port: Number(process.env.PORT || 4000),
  nodeEnv: process.env.NODE_ENV || "development",
  llmServiceUrl: process.env.LLM_SERVICE_URL || "http://127.0.0.1:8010",
  corsOrigin: process.env.CORS_ORIGIN ? process.env.CORS_ORIGIN.split(",") : true,
  llmTimeoutMs: Number(process.env.LLM_TIMEOUT_MS || 20000),
};
