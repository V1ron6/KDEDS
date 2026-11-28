import { Router } from "express";

import { validateRequest } from "../middleware/validate.middleware.js";
import { askKidneyLlm } from "../services/llm.service.js";
import { calculateRisk } from "../services/risk.service.js";
import { assessmentValidators } from "../validators/shared.validator.js";

export const assessmentRouter = Router();

assessmentRouter.post("/", assessmentValidators, validateRequest, async (req, res, next) => {
  try {
    const payload = req.body || {};
    const risk = calculateRisk(payload);

    const question =
      payload.question ||
      "Provide concise educational guidance for this kidney screening profile.";

    const llm = await askKidneyLlm(question, {
      demographics: payload.demographics || {},
      symptoms: payload.symptoms || [],
      history: payload.history || [],
      labs: payload.labs || {},
      risk,
    });

    res.json({
      success: true,
      data: {
        risk_score: risk.riskScore,
        risk_level: risk.riskLevel,
        top_factors: risk.topFactors,
        llm_explanation: llm.answer,
        answer_mode: llm.mode || "unknown",
        sources: llm.sources || [],
        risk_flags: llm.risk_flags || [],
        confidence_note: llm.confidence_note || "",
        disclaimer: llm.disclaimer || "",
      },
    });
  } catch (error) {
    next(error);
  }
});
