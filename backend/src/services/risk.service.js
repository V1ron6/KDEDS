const clamp01 = (value) => Math.max(0, Math.min(1, value));
const normalizeToken = (value) => String(value || "").trim().toLowerCase();
const toNumberOrNull = (value) => {
  if (value === null || value === undefined || String(value).trim() === "") return null;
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
    factors.push({ name: "history:diabetes", weight: 0.2 });
  }

  if (hasHistory("hypertension")) {
    score += 0.2;
    factors.push({ name: "history:hypertension", weight: 0.2 });
  }

  if (hasHistory("family_kidney_disease")) {
    score += 0.1;
    factors.push({ name: "history:family_kidney_disease", weight: 0.1 });
  }

  if (hasSymptom("ankle_swelling")) {
    score += 0.12;
    factors.push({ name: "symptom:ankle_swelling", weight: 0.12 });
  }

  if (hasSymptom("fatigue")) {
    score += 0.08;
    factors.push({ name: "symptom:fatigue", weight: 0.08 });
  }

  if (hasSymptom("nocturia")) {
    score += 0.08;
    factors.push({ name: "symptom:nocturia", weight: 0.08 });
  }

  if (uacr !== null && uacr >= 30) {
    score += 0.18;
    factors.push({ name: "lab:uacr_elevated", weight: 0.18 });
  }

  if (egfr !== null && egfr < 60) {
    score += 0.22;
    factors.push({ name: "lab:egfr_reduced", weight: 0.22 });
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
    topFactors: factors
      .sort((a, b) => b.weight - a.weight)
      .slice(0, 5)
      .map((f) => f.name),
  };
};
