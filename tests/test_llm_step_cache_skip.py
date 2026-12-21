"""HOMM_LLM_STEP_CACHE_SKIP (src/router/llm_steps.py, 2026-10-18): the named
steps, with their check, redo and recheck calls, neither read nor write the
step cache; every other step replays."""

from src.router import llm_steps
from src.router.llm_steps import LLMStepCache, cache_skipped


def test_a_skipped_step_and_its_check_miss_and_leave_the_cache_alone(monkeypatch, tmp_path):
    monkeypatch.setattr(llm_steps, "cli_version", lambda: "test")
    cache = LLMStepCache(cache_dir=tmp_path)
    monkeypatch.delenv("HOMM_LLM_STEP_CACHE_SKIP", raising=False)
    for sid in ("Factor 15", "Factor 15 check", "Factor 1"):
        cache.put("XYZ", "2021-02-11", sid, f"prompt {sid}", {"answer": sid})
    monkeypatch.setenv("HOMM_LLM_STEP_CACHE_SKIP", "Factor 15")
    assert cache_skipped("Factor 15") and cache_skipped("Factor 15 recheck")
    assert not cache_skipped("Factor 1"), "Factor 1 is not a prefix match of Factor 15"
    assert cache.get("XYZ", "2021-02-11", "Factor 15", "prompt Factor 15") is None
    assert cache.get("XYZ", "2021-02-11", "Factor 15 check", "prompt Factor 15 check") is None
    assert cache.get("XYZ", "2021-02-11", "Factor 1", "prompt Factor 1") == {"answer": "Factor 1"}
    cache.put("XYZ", "2021-02-11", "Factor 15", "prompt Factor 15", {"answer": "fresh"})
    monkeypatch.delenv("HOMM_LLM_STEP_CACHE_SKIP")
    assert cache.get("XYZ", "2021-02-11", "Factor 15", "prompt Factor 15") == {"answer": "Factor 15"}, \
        "a skipped step's fresh answer never replaces the cached one"
