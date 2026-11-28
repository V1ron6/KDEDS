import pytest
from fastapi.testclient import TestClient

from src.config import settings
from src.kb import KnowledgeBaseError, load_kb
from src.llm_engine import KidneyLLMEngine


@pytest.fixture(scope="module")
def engine():
    return KidneyLLMEngine()


def test_kb_loads_and_every_entry_cites_registered_source():
    kb = load_kb(settings.kb_dir)
    assert len(kb.entries) >= 30
    assert all(e.source in kb.sources for e in kb.entries)
    assert all(s.url.startswith("https://") for s in kb.sources.values())


def test_kb_rejects_unknown_source(tmp_path):
    (tmp_path / "sources.json").write_text('[{"id":"a","title":"t","publisher":"p","url":"https://x.org","retrieved":"2026-01-01"}]')
    (tmp_path / "entries.json").write_text('[{"id":"e","topic":"t","question":"q?","text":"' + "x" * 50 + '","source":"missing"}]')
    with pytest.raises(KnowledgeBaseError):
        load_kb(tmp_path)


@pytest.mark.parametrize(
    "question,expected_entry",
    [
        ("What eGFR value suggests kidney disease?", "gfr-thresholds"),
        ("What is a normal UACR level?", "uacr-thresholds"),
        ("Are NSAID painkillers safe with kidney disease?", "nephrotoxins"),
        ("When are SGLT2 inhibitors recommended?", "sglt2-kdigo"),
        ("What is acute kidney injury?", "aki-definition"),
        ("Who should get tested for kidney disease?", "who-to-test"),
    ],
)
def test_retrieval_finds_right_entry(engine, question, expected_entry):
    result = engine.ask(question)
    assert result.mode == "extractive"
    assert expected_entry in [c.entry_id for c in result.sources]
    assert all(c.url.startswith("https://") for c in result.sources)
    assert "[1]" in result.answer


def test_answer_text_comes_only_from_kb(engine):
    result = engine.ask("What blood pressure target applies in kidney disease?")
    for c in result.sources:
        assert c.passage in result.answer


def test_out_of_scope_returns_no_source(engine):
    result = engine.ask("Who won the football world cup in 1998?")
    assert result.mode == "no_source" and result.sources == []


@pytest.mark.parametrize("text", ["I have chest pain and swollen ankles", "I can't breathe properly", "my father had a seizure", "I am not passing any urine"])
def test_emergency_short_circuits(engine, text):
    result = engine.ask(text)
    assert result.mode == "safety"
    assert any(f.startswith("emergency:") for f in result.risk_flags)
    assert result.sources == []


def test_prompt_care_prefixes_but_still_cites(engine):
    result = engine.ask("I noticed blood in my urine, what tests are used for kidney disease?")
    assert result.mode == "extractive"
    assert "promptly" in result.answer
    assert any(f.startswith("prompt_care:") for f in result.risk_flags)


def test_emergency_patterns_are_word_bounded(engine):
    assert engine.risk_flags("Is chestnut flour fine?") == []
    assert engine.risk_flags("What is the best exercise routine?") == []


def test_context_breaks_ties_not_overrides(engine):
    ctx = {"history": ["diabetes"], "labs": {"egfr": 58}}
    result = engine.ask("What should be my next kidney screening steps?", ctx)
    assert result.sources, "default assessment question must still retrieve something"


def test_generator_output_rejected_when_it_invents_numbers():
    bad = lambda prompt, n: "Your eGFR must be above 99 [1]."
    eng = KidneyLLMEngine(generator=bad)
    result = eng.ask("What eGFR value suggests kidney disease?")
    assert result.mode == "extractive"


def test_generator_output_rejected_without_citation():
    eng = KidneyLLMEngine(generator=lambda p, n: "Kidneys filter blood.")
    assert eng.ask("What is chronic kidney disease?").mode == "extractive"


def test_grounded_generator_output_accepted():
    eng = KidneyLLMEngine(generator=lambda p, n: "A GFR below 60 may indicate kidney disease [1].")
    result = eng.ask("What eGFR value suggests kidney disease?")
    assert result.mode == "generated"


def test_generator_crash_falls_back():
    def boom(p, n):
        raise RuntimeError("model failed")
    assert KidneyLLMEngine(generator=boom).ask("What is chronic kidney disease?").mode == "extractive"


def test_api_contract():
    from src.api import app

    with TestClient(app) as client:
        health = client.get("/health").json()
        assert health["status"] == "ok" and health["kb_entries"] >= 30
        assert len(client.get("/sources").json()) == 7
        r = client.post("/ask", json={"question": "What are early signs of CKD?", "patient_context": {"history": ["diabetes"]}})
        assert r.status_code == 200
        body = r.json()
        assert body["sources"] and body["disclaimer"]
        assert client.post("/ask", json={"question": "hi"}).status_code == 422
        assert client.post("/ask", json={"question": "x" * 601}).status_code == 422


@pytest.mark.parametrize(
    "question,expected_entry",
    [
        ("Can I take ibuprofen?", "nephrotoxins"),
        ("Is kidney disease curable?", "early-no-symptoms"),
        ("how much protein should i eat", "diet-kdigo"),
    ],
)
def test_lay_terms_map_to_source_vocabulary(engine, question, expected_entry):
    assert expected_entry in [c.entry_id for c in engine.ask(question).sources]


def test_context_cannot_make_unrelated_question_answerable(engine):
    result = engine.ask("Who won the football world cup in 1998?", {"history": ["diabetes"], "labs": {"egfr": 50}})
    assert result.mode == "no_source"
