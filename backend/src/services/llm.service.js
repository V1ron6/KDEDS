import axios from "axios";

import { env } from "../config/env.js";

export const getLlmHealthStatus = async () => {
  const started = Date.now();

  try {
    const response = await axios.get(`${env.llmServiceUrl}/health`, {
      timeout: Math.min(env.llmTimeoutMs, 5000),
    });

    return {
      configured_url: env.llmServiceUrl,
      reachable: response.status >= 200 && response.status < 300,
      status_code: response.status,
      response_time_ms: Date.now() - started,
      error: null,
    };
  } catch (error) {
    return {
      configured_url: env.llmServiceUrl,
      reachable: false,
      status_code: error?.response?.status || null,
      response_time_ms: null,
      error: error?.code || error?.message || "llm_unreachable",
    };
  }
};

export const askKidneyLlm = async (question, patientContext = {}) => {
  try {
    const response = await axios.post(
      `${env.llmServiceUrl}/ask`,
      {
        question,
        patient_context: patientContext,
      },
      {
        timeout: env.llmTimeoutMs,
      }
    );

    return response.data;
  } catch (error) {
    const errorCode = error?.code || "llm_request_failed";
    const statusCode = error?.response?.status;

    return {
      answer:
        "LLM guidance is temporarily unavailable. Please rely on clinical screening tests and clinician review.",
      sources: [],
      risk_flags: ["llm_unavailable", errorCode],
      confidence_note: "Low confidence: fallback response used.",
      disclaimer:
        "This response is educational decision support and not a diagnosis.",
      meta: {
        llm_status_code: statusCode || null,
      },
    };
  }
};
