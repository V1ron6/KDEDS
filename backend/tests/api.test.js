import assert from "node:assert/strict";
import http from "node:http";
import { after, before, describe, it } from "node:test";

let llm, server, base;
let lastLlmBody = null;

const listen = (srv) => new Promise((resolve) => srv.listen(0, "127.0.0.1", () => resolve(srv.address().port)));

before(async () => {
  // Fake KDEDS_LLM so the backend tests are hermetic.
  llm = http.createServer((req, res) => {
    if (req.url === "/health") return res.end(JSON.stringify({ status: "ok" }));
    let raw = "";
    req.on("data", (c) => (raw += c));
    req.on("end", () => {
      lastLlmBody = JSON.parse(raw);
      res.setHeader("Content-Type", "application/json");
      res.end(JSON.stringify({ answer: "stub [1]", mode: "extractive", sources: [{ n: 1, url: "https://example.org" }], risk_flags: [], confidence_note: "n", disclaimer: "d" }));
    });
  });
  const llmPort = await listen(llm);
  process.env.LLM_SERVICE_URL = `http://127.0.0.1:${llmPort}`;
  const { app } = await import("../src/app.js");
  server = http.createServer(app);
  base = `http://127.0.0.1:${await listen(server)}`;
});

after(() => {
  server.close();
  llm.close();
});

const post = (path, body) =>
  fetch(base + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

describe("risk scoring", () => {
  it("does not treat missing labs as eGFR 0", async () => {
    const res = await post("/api/risk", { history: [], labs: { egfr: "", uacr: null } });
    const { data } = await res.json();
    assert.equal(res.status, 200);
    assert.deepEqual(data.topFactors, []);
    assert.equal(data.riskLevel, "low");
  });

  it("scores a high-risk profile", async () => {
    const res = await post("/api/risk", {
      symptoms: ["ankle_swelling", "fatigue", "nocturia"],
      history: ["diabetes", "hypertension", "family_kidney_disease"],
      labs: { egfr: 52, uacr: 45 },
    });
    const { data } = await res.json();
    assert.equal(data.riskLevel, "high");
    assert.ok(data.topFactors.includes("lab:egfr_reduced"));
  });

  it("rejects invalid labs", async () => {
    const res = await post("/api/risk", { labs: { egfr: 999 } });
    assert.equal(res.status, 400);
  });
});

describe("assessment", () => {
  it("passes LLM answer and structured sources through", async () => {
    const res = await post("/api/assessment", { question: "  What tests do I need?  ", history: ["diabetes"], labs: { egfr: 58 } });
    const { data } = await res.json();
    assert.equal(res.status, 200);
    assert.equal(lastLlmBody.question, "What tests do I need?");
    assert.equal(data.llm_explanation, "stub [1]");
    assert.equal(data.answer_mode, "extractive");
    assert.equal(data.sources[0].url, "https://example.org");
  });

  it("falls back safely when the LLM is down", async () => {
    // Re-import with a dead URL is awkward; exercise the service directly.
    const { askKidneyLlm } = await import("../src/services/llm.service.js");
    const { env } = await import("../src/config/env.js");
    const saved = env.llmServiceUrl;
    env.llmServiceUrl = "http://127.0.0.1:1";
    try {
      const out = await askKidneyLlm("anything", {});
      assert.deepEqual(out.sources, []);
      assert.ok(out.risk_flags.includes("llm_unavailable"));
    } finally {
      env.llmServiceUrl = saved;
    }
  });
});

describe("server", () => {
  it("serves health, homepage and 404", async () => {
    assert.equal((await fetch(`${base}/health`)).status, 200);
    const home = await fetch(`${base}/`);
    assert.match(await home.text(), /reachable/);
    assert.equal((await fetch(`${base}/nope`)).status, 404);
  });

  it("returns 400 on malformed JSON instead of 500", async () => {
    const res = await fetch(`${base}/api/risk`, { method: "POST", headers: { "Content-Type": "application/json" }, body: "{bad" });
    assert.equal(res.status, 400);
  });
});
