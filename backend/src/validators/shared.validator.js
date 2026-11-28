import { body } from "express-validator";

const toTrimmedLower = (value) => String(value).trim().toLowerCase();

export const baseAssessmentValidators = [
  body().isObject().withMessage("Request body must be a JSON object"),
  body("symptoms")
    .optional()
    .isArray({ max: 30 })
    .withMessage("symptoms must be an array with up to 30 items"),
  body("symptoms.*")
    .optional()
    .isString()
    .isLength({ min: 1, max: 80 })
    .withMessage("each symptom must be a non-empty string"),
  body("symptoms.*")
    .optional()
    .customSanitizer((value) => toTrimmedLower(value)),
  body("history")
    .optional()
    .isArray({ max: 30 })
    .withMessage("history must be an array with up to 30 items"),
  body("history.*")
    .optional()
    .isString()
    .isLength({ min: 1, max: 80 })
    .withMessage("each history item must be a non-empty string"),
  body("history.*")
    .optional()
    .customSanitizer((value) => toTrimmedLower(value)),
  body("labs")
    .optional()
    .isObject()
    .withMessage("labs must be an object"),
  body("labs.egfr")
    .customSanitizer((value) => (typeof value === "string" && value.trim() === "" ? null : value))
    .optional({ values: "null" })
    .isFloat({ min: 0, max: 200 })
    .withMessage("labs.egfr must be a number between 0 and 200")
    .toFloat(),
  body("labs.uacr")
    .customSanitizer((value) => (typeof value === "string" && value.trim() === "" ? null : value))
    .optional({ values: "null" })
    .isFloat({ min: 0, max: 10000 })
    .withMessage("labs.uacr must be a number between 0 and 10000")
    .toFloat(),
  body("demographics")
    .optional()
    .isObject()
    .withMessage("demographics must be an object"),
];

export const assessmentValidators = [
  ...baseAssessmentValidators,
  body("question")
    .optional()
    .isString()
    .trim()
    .isLength({ min: 4, max: 600 })
    .withMessage("question must be a string between 4 and 600 characters"),
];

export const riskValidators = [...baseAssessmentValidators];
