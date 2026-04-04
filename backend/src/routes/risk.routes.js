import { Router } from "express";

import { validateRequest } from "../middleware/validate.middleware.js";
import { calculateRisk } from "../services/risk.service.js";
import { riskValidators } from "../validators/shared.validator.js";

export const riskRouter = Router();

riskRouter.post("/", riskValidators, validateRequest, (req, res) => {
  const result = calculateRisk(req.body || {});

  res.json({
    success: true,
    data: result,
  });
});
