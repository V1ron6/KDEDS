const dotenv = require("dotenv");

dotenv.config();

const env = {
  port: Number(process.env.PORT || 4000),
  nodeEnv: process.env.NODE_ENV || "development",
  llmServiceUrl: process.env.LLM_SERVICE_URL || "http://127.0.0.1:8010",
  llmTimeoutMs: Number(process.env.LLM_TIMEOUT_MS || 20000),
};

module.exports = { env };
