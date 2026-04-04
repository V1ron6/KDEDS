const clamp01 = (value) => Math.max(0, Math.min(1, value));
const normalizeToken = (value) => String(value || "").trim().toLowerCase();
const toNumberOrNull = (value) => {
  const n = Number(value);
  return Number.isFinite(n) ? n : null;
};

export const calculateRisk = (payload = {}) => {
  const symptoms = Array.isArray(payload.symptoms)
    ? payload.symptoms.map(normalizeToken)
    : [];
  const history = Array.isArray(payload.history)
    ? payload.history.map(normalizeToken)
    : [];
  const labs = payload.labs || {};
  const egfr = toNumberOrNull(labs.egfr);
  const uacr = toNumberOrNull(labs.uacr);

  let score = 0.05;
  const factors = [];

  const hasHistory = (name) => history.includes(normalizeToken(name));

  const hasSymptom = (name) => symptoms.includes(normalizeToken(name));

  if (hasHistory("diabetes")) {
    score += 0.2;
    factors.push("history:diabetes");
  }

  if (hasHistory("hypertension")) {
    score += 0.2;
    factors.push("history:hypertension");
  }

  if (hasHistory("family_kidney_disease")) {
    score += 0.1;
    factors.push("history:family_kidney_disease");
  }

  if (hasSymptom("ankle_swelling")) {
    score += 0.12;
    factors.push("symptom:ankle_swelling");
  }

  if (hasSymptom("fatigue")) {
    score += 0.08;
    factors.push("symptom:fatigue");
  }

  if (hasSymptom("nocturia")) {
    score += 0.08;
    factors.push("symptom:nocturia");
  }

  if (uacr !== null && uacr >= 30) {
    score += 0.18;
    factors.push("lab:uacr_elevated");
  }

  if (egfr !== null && egfr < 60) {
    score += 0.22;
    factors.push("lab:egfr_reduced");
  }

  const riskScore = clamp01(Number(score.toFixed(4)));
  let riskLevel = "low";
  if (riskScore >= 0.65) {
    riskLevel = "high";
  } else if (riskScore >= 0.35) {
    riskLevel = "moderate";
  }

  return {
    riskScore,
    riskLevel,
    topFactors: factors.slice(0, 5),
  };
};
