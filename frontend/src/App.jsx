import { useEffect, useMemo, useState } from "react";

import { getServerHealth, runAssessment } from "./services/api";

const symptomOptions = ["fatigue", "nocturia", "ankle_swelling"];
const historyOptions = ["diabetes", "hypertension", "family_kidney_disease"];

export default function App() {
  const [question, setQuestion] = useState("What should be my next kidney screening steps?");
  const [symptoms, setSymptoms] = useState(["fatigue"]);
  const [history, setHistory] = useState(["diabetes"]);
  const [egfr, setEgfr] = useState("58");
  const [uacr, setUacr] = useState("36");

  const [serverHealth, setServerHealth] = useState(null);
  const [loadingHealth, setLoadingHealth] = useState(true);
  const [healthError, setHealthError] = useState("");

  const [loadingAssessment, setLoadingAssessment] = useState(false);
  const [assessmentError, setAssessmentError] = useState("");
  const [assessment, setAssessment] = useState(null);

  const llmReachable = useMemo(() => {
    return Boolean(serverHealth?.data?.llm?.reachable);
  }, [serverHealth]);

  useEffect(() => {
    async function loadHealth() {
      setLoadingHealth(true);
      setHealthError("");
      try {
        const result = await getServerHealth();
        setServerHealth(result);
      } catch (error) {
        setHealthError(error.message);
      } finally {
        setLoadingHealth(false);
      }
    }

    loadHealth();
  }, []);

  function toggleItem(list, setList, value) {
    setList((prev) => {
      if (prev.includes(value)) {
        return prev.filter((item) => item !== value);
      }
      return [...prev, value];
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setLoadingAssessment(true);
    setAssessmentError("");

    const payload = {
      question,
      symptoms,
      history,
      labs: {
        ...(egfr.trim() !== "" && { egfr: Number(egfr) }),
        ...(uacr.trim() !== "" && { uacr: Number(uacr) }),
      },
      demographics: {
        age: 45,
        sex: "not_specified",
      },
    };

    try {
      const result = await runAssessment(payload);
      setAssessment(result?.data || null);
    } catch (error) {
      setAssessmentError(error.message);
    } finally {
      setLoadingAssessment(false);
    }
  }

  return (
    <div className="page">
      <div className="orb orb-a" />
      <div className="orb orb-b" />

      <header className="hero glass">
        <h1>KEDS Screening Console</h1>
        <p>Early kidney risk support with deterministic scoring and LLM explanation.</p>
      </header>

      <section className="grid">
        <article className="panel glass">
          <h2>Server State</h2>
          {loadingHealth && <p className="muted">Checking backend and LLM status...</p>}
          {healthError && <p className="error">{healthError}</p>}
          {!loadingHealth && !healthError && serverHealth && (
            <div className="stats">
              <div>
                <span>Server</span>
                <strong>{serverHealth?.data?.server?.status || "unknown"}</strong>
              </div>
              <div>
                <span>LLM</span>
                <strong className={llmReachable ? "ok" : "warn"}>{llmReachable ? "reachable" : "unreachable"}</strong>
              </div>
              <div>
                <span>LLM latency</span>
                <strong>{String(serverHealth?.data?.llm?.response_time_ms ?? "n/a")} ms</strong>
              </div>
            </div>
          )}
        </article>

        <article className="panel glass">
          <h2>Assessment Input</h2>
          <form onSubmit={handleSubmit} className="form">
            <label>
              Question
              <textarea value={question} onChange={(e) => setQuestion(e.target.value)} rows={3} />
            </label>

            <div>
              <span className="group-title">Symptoms</span>
              <div className="chips">
                {symptomOptions.map((item) => (
                  <button
                    key={item}
                    type="button"
                    className={symptoms.includes(item) ? "chip active" : "chip"}
                    onClick={() => toggleItem(symptoms, setSymptoms, item)}
                  >
                    {item}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <span className="group-title">History</span>
              <div className="chips">
                {historyOptions.map((item) => (
                  <button
                    key={item}
                    type="button"
                    className={history.includes(item) ? "chip active" : "chip"}
                    onClick={() => toggleItem(history, setHistory, item)}
                  >
                    {item}
                  </button>
                ))}
              </div>
            </div>

            <div className="inline-fields">
              <label>
                eGFR
                <input type="number" value={egfr} onChange={(e) => setEgfr(e.target.value)} />
              </label>
              <label>
                uACR
                <input type="number" value={uacr} onChange={(e) => setUacr(e.target.value)} />
              </label>
            </div>

            <button type="submit" className="submit" disabled={loadingAssessment}>
              {loadingAssessment ? "Running..." : "Run Assessment"}
            </button>
            {assessmentError && <p className="error">{assessmentError}</p>}
          </form>
        </article>
      </section>

      <section className="panel glass output">
        <h2>Assessment Result</h2>
        {!assessment && <p className="muted">Run an assessment to view risk and guidance.</p>}
        {assessment && (
          <div className="result-grid">
            <div>
              <span>Risk score</span>
              <strong>{assessment.risk_score}</strong>
            </div>
            <div>
              <span>Risk level</span>
              <strong className="risk-level">{assessment.risk_level}</strong>
            </div>
            <div>
              <span>Top factors</span>
              <strong>{(assessment.top_factors || []).join(", ") || "none"}</strong>
            </div>
            {(assessment.risk_flags || []).some((f) => f.startsWith("emergency:")) && (
              <div className="wide alert" role="alert">
                Possible urgent symptoms detected. Seek emergency care now.
              </div>
            )}
            <div className="wide">
              <span>Guidance ({assessment.answer_mode || "n/a"})</span>
              <strong className="answer">{assessment.llm_explanation}</strong>
            </div>
            <div className="wide">
              <span>Verified sources</span>
              {(assessment.sources || []).length === 0 && <strong>No verified source was used for this answer.</strong>}
              <ol className="sources">
                {(assessment.sources || []).map((src) => (
                  <li key={src.n}>
                    <a href={src.url} target="_blank" rel="noopener noreferrer">
                      {src.title}
                    </a>
                    <small>
                      {" "}
                      {src.publisher}
                      {src.locator ? `, ${src.locator}` : ""}
                    </small>
                  </li>
                ))}
              </ol>
            </div>
            {assessment.confidence_note && (
              <div className="wide">
                <span>Note</span>
                <strong>{assessment.confidence_note}</strong>
              </div>
            )}
            <div className="wide">
              <span>Disclaimer</span>
              <strong>{assessment.disclaimer}</strong>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
