"""
LLM Router for the Homm 30-Factor Model -- Claude Code CLI transport.

Every qualitative call in this project now goes through the `claude` CLI on a
Pro/Max subscription (src/router/cli_client.py), replacing the previous
Groq + Gemini provider pair. That pair failed three ways at once and each fault
hid the next: pinned model IDs the providers retired, client libraries that were
never declared as project dependencies, and an availability check that tested
for the presence of a key *string* rather than a working client. The result was
a layer that reported itself available, returned None in 0.0s on every call, and
let all 30 factors fall back to deterministic scoring with nothing logged.

Step intensity is expressed here as a TIER, not as a provider. See
src/router/cli_config.py for what each tier maps to and why no dated model ID
is ever pinned.
"""

import hashlib
import json
import logging
import re
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Sequence, Tuple

from .. import config_env  # noqa: F401  -- loads PROJECT_ROOT/.env on import
from . import carry_forward
from . import step_tools
from .cli_client import (ClaudeCLIError, ClaudeCLIMaxTurns, StepToolsConfig, cli_complete, cli_resume,
                         extract_first_json_object)
from . import cli_config
from . import llm_steps
from . import step_check
from .homm_method import EVALUABILITY_VALUES
from .masking import MASK_NAME, MASK_TICKER, Mask
from .prompts import (
    build_factor_prompt,
    build_archetype_prompt,
    build_metric_ideation_prompt,
    build_unconstrained_factor_prompt,
    build_company_profile_prompt,
    build_step_check_prompt,
    build_step_redo_prompt,
    step_inputs,
    StepInputs,
    step1_evidence,
    STEP1_FILING_NOTE,
    STEP1_NO_FILING_NOTE,
    STEP1_TOOLS_NOTE,
)
from ..schemas.core import DataWanted, PremiseCategory, StepCheck, StructuredPremise, StepConclusion
from ..schemas.factor import FactorEvaluationObject

from ..dal.sec_text_fetcher import FILING_TEXT_BEGIN, FILING_TEXT_END

if TYPE_CHECKING:
    from ..dal.sec_text_fetcher import QuotableDocument, SECFilingSections

logger = logging.getLogger(__name__)


# Minimum length of one span inside an elided quote. Shorter than the
# whole-quote floor because the spans are checked jointly, but long enough that
# a span cannot match by coincidence in a 60k-character dossier.
_MIN_SPAN_LEN = 20

# Every evaluator indexes premises[0..2] when building its evidence list, so
# fewer than three premises is not a usable answer for any of the 30 steps.
_MIN_PREMISES = 3


def _verified_quote(candidate: Optional[str], dossier_text: str, min_len: int = 25) -> str:
    """Return the quote only if it genuinely occurs in the dossier, else "".

    Whitespace is normalised on both sides before comparing, because the dossier
    is assembled from stripped HTML and line breaks land differently -- but
    nothing else is relaxed. A near-match is not a match: the whole point of a
    citation is that a reader can find the sentence.

    Short fragments are rejected outright; a handful of words will coincidentally
    appear in any long document and would make the check meaningless.
    """
    if not candidate or not dossier_text:
        return ""
    q = re.sub(r"\s+", " ", str(candidate)).strip()
    if len(q) < min_len:
        return ""
    haystack = re.sub(r"\s+", " ", dossier_text)
    if q in haystack:
        return q

    # A quote that elides material between two real sentences -- "...we
    # delivered 120 aircraft ... We have 35 international customers..." -- is
    # still checkable, span by span, and models write them constantly: on a
    # measured LMT run 45 of 112 quotes were rejected and most were this shape.
    # Every span must occur, and each must be long enough to be a real locator,
    # so this relaxes the FORM of the citation and not the requirement that a
    # reader can find each piece. The ellipses are preserved in what is
    # returned, so the citation never claims the spans were contiguous.
    spans = [sp.strip() for sp in re.split(r"\s*(?:\.\.\.|\u2026)\s*", q)]
    spans = [sp for sp in spans if sp]
    if len(spans) < 2:
        return ""
    for sp in spans:
        if len(sp) < _MIN_SPAN_LEN or sp not in haystack:
            return ""
    return " ... ".join(spans)


def _grounded_quote(candidate: Optional[str], dossier_text: str,
                    documents: "Optional[Sequence[QuotableDocument]]") -> "Tuple[str, Optional[QuotableDocument]]":
    """(quote, the document it was found in).

    Given the step's documents, a quote counts only when one of them contains
    it (SOURCING_PLAN.md 1.2). The dossier's other lines are this engine's own
    measurements and the archetype classifier's hypotheses; a "quote" of one
    used to pass as a citation of the 10-K. Without documents -- a caller that
    hands over text alone -- the dossier is the text, and no document is known.
    """
    if documents is None:
        return _verified_quote(candidate, dossier_text), None
    for doc in documents:
        quote = _verified_quote(candidate, doc.text)
        if quote:
            return quote, doc
    return "", None


# THE FILING AS A SHARED SYSTEM PROMPT (SOURCING_PLAN.md 1.4, 2026-10-12).
# Every step reads the company's whole filing. Inside one user message the
# prompt cache reused none of it -- each step paid for the whole filing again
# ($1.00 a call on Lockheed's 10-K); sent as the system prompt, identical for
# every call about the company, the next call read it back for $0.08. So the
# transport lifts the block between the markers into the system prompt. The
# prompt itself is unchanged everywhere else: its cache key, the quote checks
# and the step check's figure matching all still see the filing in it.
SHARED_SYSTEM_PREAMBLE = ("The text below is the full filing of the company the request is about, as filed "
                          "on or before the analysis date, followed by the other filings of the year up to that "
                          "date (Form 8-K, 6-K, 10-Q, proxy statement), where there are any. The request refers to "
                          "it as the company's filing; quote from it exactly as it is written.\n")
FILING_IN_SYSTEM_NOTE = ("[The company's filing text, uncut, and its other filings of the year are given in full in "
                         "the system prompt above -- quote from them exactly as they are written there.]")


def _relocate_filing(prompt: str, system_message: Optional[str]) -> "Tuple[str, Optional[str]]":
    """(user prompt, system prompt) for one call. A prompt carrying the
    filing between FILING_TEXT_BEGIN and FILING_TEXT_END sends that block as
    the system prompt, and the call's own system message goes first in the
    user prompt. A resumed call (no system message) has the block in its
    session already, so it is only taken out of the message."""
    start = prompt.find(FILING_TEXT_BEGIN)
    end = prompt.find(FILING_TEXT_END, start + len(FILING_TEXT_BEGIN)) if start >= 0 else -1
    if start < 0 or end < 0:
        return prompt, system_message
    block = prompt[start + len(FILING_TEXT_BEGIN):end]
    user = prompt[:start] + "\n" + FILING_IN_SYSTEM_NOTE + "\n" + prompt[end + len(FILING_TEXT_END):]
    if system_message is None:
        return user, None
    return f"{system_message}\n\n{user}", SHARED_SYSTEM_PREAMBLE + FILING_TEXT_BEGIN + block + FILING_TEXT_END


def _shown_documents(documents: "Optional[Sequence[QuotableDocument]]", mask: Optional[Mask]):
    """The documents as the model saw them: masked like the dossier."""
    if documents is None or mask is None:
        return documents
    return [d.model_copy(update={"text": mask.apply(d.text)}) for d in documents]


def step1_filing_text(filing: "Optional[SECFilingSections]", as_of_date: Optional[str],
                      shown: Optional[Mask]) -> str:
    """What Step 1's filing arm appends (HOMM_STEP1_EVIDENCE=filing): the
    document's line and its text between the filing markers, as the dossier
    prints them, masked as the dossier is (`shown`) -- so _relocate_filing sends
    the same system prompt the thirty steps share. A filing with no text says so."""
    text = filing.document_text(as_of_date) if filing is not None else ""
    if filing is None or not text:
        return STEP1_NO_FILING_NOTE
    line = filing.document_line(as_of_date, with_url=shown is None)
    block = FILING_TEXT_BEGIN + text + FILING_TEXT_END
    return (STEP1_FILING_NOTE.format(document=shown.apply(line) if shown else line)
            + (shown.apply(block) if shown else block))


# NOTE ON MODEL PINNING -- this block used to define GROQ_MODEL / GEMINI_MODEL.
# Both providers retired their pinned defaults (`llama-3.3-70b-versatile`,
# `gemini-2.5-flash` -> 404), and because every call site swallowed the
# exception, the whole layer degraded silently for ten days. The tier/model
# decision now lives in src/router/cli_config.py, which pins no dated ID at all:
# the default tier omits --model and takes the CLI's own configured model, and
# the cheap tier uses a CLI ALIAS. Sampling temperature is not set here -- the
# offline (router=None) path is what carries the reproducibility
# contract, and it always did.


def _parse_conclusion(raw_res: Dict[str, Any], premise_ids: List[str], default_datasets: List[str],
                      calculation_ids: Optional[List[str]]) -> Optional[StepConclusion]:
    """The step's conclusion from the model's answer, or None -- no usable
    answer -- when it gave no conclusion summary, no valid state, or a state
    other than EVALUATED without its reason (user decision 2026-09-27 (b)).

    A grade or verdict the model writes unasked is not read: the engine grades
    nothing (user decision 2026-10-15).
    """
    raw_state = raw_res.get("evaluability")
    state = raw_state.strip().upper() if isinstance(raw_state, str) else None
    reason = str(raw_res.get("evaluability_reason") or "").strip()
    if state not in EVALUABILITY_VALUES or (state != "EVALUATED" and not reason):
        return None
    raw = raw_res.get("conclusion")
    summary = str(raw.get("summary") or "").strip() if isinstance(raw, dict) else ""
    if not summary:
        return None
    return StepConclusion(
        evaluability=state,
        evaluability_reason=reason if state != "EVALUATED" else "",
        referenced_premise_ids=premise_ids,
        referenced_dataset_tags=default_datasets,
        referenced_calculation_ids=calculation_ids or [],
        summary=summary,
        data_wanted=_data_wanted(raw_res.get("data_wanted")),
    )


def _data_wanted(raw: Any) -> List[DataWanted]:
    """What the step says it lacked, up to three items; anything unreadable
    is left out rather than guessed at."""
    out: List[DataWanted] = []
    for item in (raw if isinstance(raw, list) else [])[:3]:
        if isinstance(item, dict) and str(item.get("data") or "").strip():
            status = str(item.get("status") or "").strip().upper()
            out.append(DataWanted(data=str(item["data"]).strip(), question=str(item.get("question") or "").strip(),
                                  status="UNAVAILABLE" if status == "UNAVAILABLE" else "MISSING"))
        elif isinstance(item, str) and item.strip():
            out.append(DataWanted(data=item.strip()))
    return out


# How many times a step is asked for its second answer, after the check found
# something, before its first answer is kept (FLAGGED).
REDO_ATTEMPTS = 2


def _with_check(answer: Dict[str, Any], check: StepCheck) -> Dict[str, Any]:
    """The answer with the independent check's record on its conclusion."""
    return {**answer, "conclusion": answer["conclusion"].model_copy(update={"check": check})}


def _unmasked_answer(answer: Dict[str, Any], mask: Mask, dossier_text: str, inputs_text: str) -> Dict[str, Any]:
    """A step's answer, written in the masked vocabulary, with the company's
    name and ticker put back for the report (src/router/masking.py). Each
    quote is mapped back to the unmasked text it was copied from, so it still
    occurs, word for word, where a reader looks for it. Only done once the
    check is over: the check reads what the step read."""
    premises = [p.model_copy(update={
        "empirical_fact": mask.restore(p.empirical_fact),
        "core_assertion": mask.restore(p.core_assertion),
        "economic_mechanism": mask.restore(p.economic_mechanism),
        "decision_implication": mask.restore(p.decision_implication),
        "claimed_implication": mask.restore(p.claimed_implication),
        "source_quote": mask.restore_quote(p.source_quote, dossier_text),
        "source_section": mask.restore(p.source_section),
    }) for p in answer["structured_premises"]]
    c = answer["conclusion"]
    update: Dict[str, Any] = {k: mask.restore(getattr(c, k)) for k in ("evaluability_reason", "summary")}
    update["data_wanted"] = [d.model_copy(update={"data": mask.restore(d.data), "question": mask.restore(d.question)})
                             for d in c.data_wanted]
    if c.check is not None:
        # A finding quotes the answer as the check read it, masked; its words
        # are found again in the answer as the report shows it.
        shown = step_check.render_answer({**answer, "structured_premises": premises,
                                          "conclusion": c.model_copy(update=update)})
        update["check"] = _unmasked_check(c.check, mask, inputs_text, shown)
    return {**answer, "structured_premises": premises, "conclusion": c.model_copy(update=update)}


def _unmasked_check(check: StepCheck, mask: Mask, inputs_text: str, answer_text: Optional[str] = None) -> StepCheck:
    """A check record with the company's names put back: each quote of the
    inputs found again in their unmasked text, each quote of the answer in the
    answer as the report shows it (or with its names restored)."""
    def finding(f):
        said = mask.restore_quote(f.answer_says, answer_text) if answer_text else mask.restore(f.answer_says)
        return f.model_copy(update={
            "answer_says": said,
            "inputs_say": mask.restore_quote(f.inputs_say, inputs_text),
            "problem": mask.restore(f.problem),
            "step_response": mask.restore(f.step_response)})
    return check.model_copy(update={
        "first_findings": [finding(f) for f in check.first_findings],
        "findings": [finding(f) for f in check.findings],
        "reason": mask.restore(check.reason),
        "unmatched_figures": [mask.restore(x) for x in check.unmatched_figures]})


class LLMRouter:
    """Routes factor prompts to the Claude CLI, tiered by how hard the step is."""

    # Tier -> (model, effort, price_in, price_out). Since 2026-10-06 every tier
    # is the same -- Opus at extra-high effort (user decision; see cli_config).
    # The tier names stay, so STEP_TIERS and session reuse keep working, but no
    # step runs on a smaller model or at lower effort any more.
    TIER_DEFAULT = "default"
    TIER_CHEAP = "cheap"
    TIER_DEEP = "deep"

    _ONE_TIER = (cli_config.CLAUDE_CLI_MODEL, cli_config.CLAUDE_CLI_EFFORT,
                 cli_config.PRICE_INPUT, cli_config.PRICE_OUTPUT)
    _TIERS = {TIER_CHEAP: _ONE_TIER, TIER_DEFAULT: _ONE_TIER, TIER_DEEP: _ONE_TIER}

    def __init__(self):
        self._warned: set = set()
        self._available: Optional[bool] = None
        # Real per-run accounting, so "how expensive is the qualitative layer"
        # is a measured number rather than an estimate.
        self.calls_attempted = 0
        self.calls_succeeded = 0
        self.total_cost = 0.0
        self.cost_unreported_calls = 0
        self.cache_read_tokens = 0
        self.cache_write_tokens = 0
        self.last_session_id = ""
        # Per-step result cache and the session map that lets a step continue an
        # earlier step's conversation instead of re-sending the same document.
        self.step_cache = llm_steps.LLMStepCache()
        self._sessions: Dict[str, str] = {}
        self.cache_hits = 0
        # For the run manifest (src/run_manifest.py): the CLI's own version
        # string, the models the last call reported answering with, and one
        # record per step of this run -- its prompt's hash, its tier, and
        # whether the answer came from the step cache or the model.
        self.cli_version: Optional[str] = None
        self.last_models: Optional[List[str]] = None
        self.step_calls: Dict[str, Dict[str, Any]] = {}
        # Every factor's analysis is checked once more by a call that did not
        # write it (src/router/step_check.py); HOMM_STEP_CHECK=0 turns that off.
        self.check_steps = step_check.checks_enabled()

    def begin_run(self) -> None:
        """Start a new analysis's step log (the pipeline calls it per run;
        the cumulative counters are differenced by the manifest instead)."""
        self.step_calls = {}

    def _log_step(self, step_id: str, prompt: str, tier: Optional[str], source: str) -> None:
        """Record one step's call for the run manifest. A retried step keeps
        its latest outcome and counts its attempts."""
        prev = self.step_calls.get(step_id)
        self.step_calls[step_id] = {
            "tier": tier,
            "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            "source": source,
            "attempts": (prev["attempts"] + 1) if prev else 1,
            "models": self.last_models if source == "model" else None,
        }

    def author_company_profile(
        self,
        company_name: Optional[str],
        ticker: str,
        dossier_text: str,
        financial_facts: str,
        as_of_date: Optional[str] = None,
        anonymize: bool = False,
        former_names: Sequence[str] = (),
        documents: "Optional[Sequence[QuotableDocument]]" = None,
    ) -> Optional[Dict[str, Any]]:
        """Write Homm's Chapter 2 "Einleitung" from the dossier.

        Returns None whenever it cannot be written honestly -- no LLM, no
        response, or a response with no business description -- so the caller
        falls back explicitly rather than shipping a half-empty profile.

        Quotes are verified against the dossier exactly as premise quotes are,
        and a disclosure the filing does not make comes back as "Not disclosed
        in the filing". That is the whole point of the step: the hand-written
        table it replaces stated "U.S. Government / Department of Defense:
        ~74%" as fact, in a section whose neighbouring revenue and EBITDA
        lines were genuinely measured.
        """
        if not self.is_llm_available():
            return None

        # Anonymised, the profile is written from the masked dossier like the
        # steps, and the names are put back in what it wrote.
        mask = Mask(company_name, ticker, former_names, as_of_date=as_of_date) if anonymize else None
        shown_dossier = mask.apply(dossier_text) if mask else dossier_text
        prompt = build_company_profile_prompt(
            company_name=MASK_NAME if mask else company_name, ticker=MASK_TICKER if mask else ticker,
            as_of_date=as_of_date or "", dossier_text=shown_dossier,
            financial_facts=mask.apply(financial_facts) if mask else financial_facts,
        )
        cached = self.step_cache.get(ticker, as_of_date, "Chapter2", prompt)
        if cached is not None:
            self.cache_hits += 1
            raw = cached
            self._log_step("Chapter2", prompt, self.TIER_CHEAP, "cache")
        else:
            raw = self._call_cli(
                prompt,
                "You are an institutional equity research AI. Output strictly valid JSON "
                "conforming to the requested structure.",
                tier=self.TIER_CHEAP,
            )
            self._log_step("Chapter2", prompt, self.TIER_CHEAP, "model" if raw else "no_usable_answer")
            if raw is not None:
                self.step_cache.put(ticker, as_of_date, "Chapter2", prompt, raw)
        if not raw:
            return None

        desc = str(raw.get("business_description") or "").strip()
        if not desc:
            return None
        shown_documents = _shown_documents(documents, mask)
        quotes = [q for q in (_grounded_quote(q, shown_dossier, shown_documents)[0]
                              for q in (raw.get("source_quotes") or []) if isinstance(q, str)) if q]
        out = {
            "business_description": desc,
            "customer_breakdown": str(raw.get("customer_breakdown") or "").strip(),
            "geographic_breakdown": str(raw.get("geographic_breakdown") or "").strip(),
            "source_quotes": quotes,
        }
        if mask is None:
            return out
        return {**{k: mask.restore(v) for k, v in out.items() if k != "source_quotes"},
                "source_quotes": [mask.restore_quote(q, dossier_text) for q in quotes]}

    def run_summary(self) -> Dict[str, Any]:
        """What the qualitative layer actually did this run.

        Exists because the previous layer's defining failure was being
        indistinguishable from success: it returned None in 0.0s on every call
        and every factor quietly fell back, with nothing reported. A run that
        degraded should be visible in one line, not inferred from the report.
        """
        return {
            "llm_available": self._available,
            "calls_attempted": self.calls_attempted,
            "calls_succeeded": self.calls_succeeded,
            "calls_failed": self.calls_attempted - self.calls_succeeded,
            "cache_hits": self.cache_hits,
            "estimated_cost_usd": round(self.total_cost, 4),
            # Calls whose cost the CLI did not report; estimated_cost_usd excludes them.
            "cost_unreported_calls": self.cost_unreported_calls,
            # The prompt cache's share of the input (2026-10-12): every step
            # reads the whole filing, served from cache after the first call.
            "cache_read_tokens": self.cache_read_tokens,
            "cache_write_tokens": self.cache_write_tokens,
            "warned": sorted(self._warned),
        }

    def _add_cost(self, usage: Optional[Dict[str, Any]]) -> None:
        """Add a call's cost when the CLI reported every token count it needs.
        A missing cost is left out of the total rather than counted as 0.0;
        `cost_unreported_calls` says how many were."""
        usage = usage or {}
        self.cache_read_tokens += usage.get("cache_read_tokens") or 0
        self.cache_write_tokens += usage.get("cache_write_tokens") or 0
        # The CLI's own figure first: it prices cache writes and reads, which
        # the formula in cli_client prices at what the caller passed -- nothing.
        cost = usage.get("cli_cost")
        if cost is None:
            cost = usage.get("cost")
        if cost is None:
            self.cost_unreported_calls += 1
            return
        self.total_cost += cost

    def _warn_once(self, provider: str, exc: Exception) -> None:
        """Report a transport failure the first time it happens in this process.

        Without this, an unusable CLI is indistinguishable from "the model chose
        not to answer": every factor quietly falls back to its deterministic
        baseline and the final report still looks complete. That is exactly how
        the previous provider pair stayed broken for ten days.
        """
        if provider in self._warned:
            return
        self._warned.add(provider)
        logger.warning(
            "Claude CLI transport '%s' failed: %s: %s. There is nothing to fall back "
            "on: a step the model cannot answer is asked once more and is otherwise "
            "INCOMPLETE, and so is the run. Check "
            "that `claude` is on PATH and authenticated (`claude setup-token`), and "
            "the account's usage limit.",
            provider, type(exc).__name__, str(exc)[:300],
        )

    def is_llm_available(self) -> bool:
        """Whether the `claude` CLI is present and executable.

        A key string is not availability, and neither is an installed package --
        this resolves and runs the actual binary once per process. Callers use it
        to decide whether to attempt the qualitative path at all, so it has to
        reflect whether that path can really run.
        """
        if self._available is not None:
            return self._available
        import shutil
        import subprocess
        exe = shutil.which("claude")
        if not exe:
            self._available = False
            self._warn_once("claude-cli", FileNotFoundError("`claude` not found on PATH"))
            return False
        try:
            proc = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=30)
            self._available = proc.returncode == 0
            self.cli_version = (proc.stdout or "").strip() or None if self._available else None
            if not self._available:
                self._warn_once("claude-cli", RuntimeError(f"`claude --version` exited {proc.returncode}"))
        except Exception as exc:
            self._available = False
            self._warn_once("claude-cli", exc)
        return self._available

    def _call_cli(
        self,
        prompt: str,
        system_message: str = "You are an institutional financial analyst. Output valid JSON only.",
        tier: str = TIER_DEFAULT,
        resume_session_id: Optional[str] = None,
        tools: Optional[Tuple[str, str, str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """One JSON-returning CLI call at the given tier. None on failure, never raises.

        Failure is counted and warned about exactly once per process, so a run that
        silently degraded is visible in `calls_attempted` vs `calls_succeeded`.
        """
        if not self.is_llm_available():
            return None
        model, effort, price_in, price_out = self._TIERS.get(tier, self._TIERS[self.TIER_DEFAULT])
        self.calls_attempted += 1
        self.last_models = None
        # The step's own tools (src/router/step_tools.py): `tools` is (analysis
        # date, step, ticker). Their calls, each with its whole result, come back on
        # the parsed answer as "_tool_calls" -- cached with it, read by the
        # check and the quote verifier.
        tool_cfg: Optional[StepToolsConfig] = None
        tool_log: Optional[str] = None
        if tools is not None:
            mcp_config, tool_log, allowed = step_tools.session(*tools)
            tool_cfg = StepToolsConfig(mcp_config, allowed, step_tools.MAX_TURNS, step_tools.TIMEOUT_SECONDS,
                                       step_tools.RESULT_TOKEN_LIMIT)
        try:
            if resume_session_id:
                user_prompt, _ = _relocate_filing(prompt, None)
                raw, usage, sid = cli_resume(resume_session_id, user_prompt, model, price_in, price_out,
                                             effort=effort, tools=tool_cfg)
            else:
                user_prompt, system_prompt = _relocate_filing(prompt, system_message)
                try:
                    raw, usage, sid = cli_complete(user_prompt, system_prompt or system_message, model, price_in,
                                                   price_out, effort=effort, tools=tool_cfg)
                except ClaudeCLIMaxTurns as turns:
                    # Every tool round used and no answer (2026-10-25): the
                    # session holds what was fetched, so it is asked once, with
                    # no tools, to answer from that -- not run again from the start.
                    if turns.usage:
                        self._add_cost(turns.usage)
                    if not turns.session_id:
                        raise
                    raw, usage, sid = cli_resume(turns.session_id, step_tools.ANSWER_NOW_NOTE, model, price_in,
                                                 price_out, effort=effort, tools=None)
            parsed = None
            try:
                parsed = json.loads(extract_first_json_object(raw))
            except json.JSONDecodeError as exc:
                # BOUNDED SCHEMA-CORRECTION ROUND (added 2026-09-01).
                # cli_resume was ported for exactly this and then never used.
                # Observed live: with Homm's own German questions in the rubric,
                # the model writes German prose containing quotes and occasionally
                # emits malformed JSON -- "Expecting ',' delimiter: line 35". The
                # analysis itself was fine; only the envelope was broken, and the
                # whole step fell back to deterministic scoring over a comma.
                #
                # Resuming costs a follow-up message rather than the dossier
                # again, so the retry is cheap. Bounded by MAX_SCHEMA_CORRECTIONS
                # so a persistently malformed step degrades instead of looping.
                for _ in range(cli_config.MAX_SCHEMA_CORRECTIONS):
                    if not sid:
                        break
                    fix = (
                        f"Your previous reply was not parseable as JSON: {exc}. "
                        "Resend the SAME analysis as a single valid JSON object and nothing else. "
                        "No prose before or after, no markdown fences. Escape every double quote "
                        "inside a string value."
                    )
                    try:
                        raw, usage2, sid = cli_resume(sid, fix, model, price_in, price_out, effort=effort,
                                                      tools=tool_cfg)
                        self._add_cost(usage2)
                        parsed = json.loads(extract_first_json_object(raw))
                        break
                    except (ClaudeCLIError, json.JSONDecodeError) as exc2:
                        exc = exc2
                        continue
                if parsed is None:
                    raise exc
            if not isinstance(parsed, dict):
                raise ValueError(f"CLI returned {type(parsed).__name__}, expected a JSON object")
            if tool_log is not None:
                parsed["_tool_calls"] = step_tools.read_calls(tool_log)
            self.calls_succeeded += 1
            self._add_cost(usage)
            self.last_session_id = sid
            self.last_models = (usage or {}).get("models")
            return parsed
        except (ClaudeCLIError, json.JSONDecodeError, ValueError) as exc:
            self._warn_once(f"claude-cli:{tier}", exc)
            return None
        except Exception as exc:  # transport bug, not a model refusal -- still must not crash a run
            self._warn_once(f"claude-cli:{tier}:unexpected", exc)
            return None

    # -- Backwards-compatible shims -------------------------------------
    # These were `_call_groq` / `_call_gemini` back when two providers really
    # existed. Both had already been rewired to the same CLI transport at
    # different tiers, so the names described a routing decision the code no
    # longer makes -- and a reader had no way to tell which calls left the
    # machine for Groq. There is one provider; the only choice is the tier.
    def _call_default_tier(self, prompt: str, system_message: str = "You are an institutional financial analyst. Output valid JSON only.") -> Optional[Dict[str, Any]]:
        return self._call_cli(prompt, system_message, tier=self.TIER_DEFAULT)

    def _call_cheap_tier(self, prompt: str) -> Optional[Dict[str, Any]]:
        return self._call_cli(prompt, tier=self.TIER_CHEAP)

    def evaluate_factor_structured(
        self,
        factor_id: str,
        factor_name: str,
        data_context: str,
        premise_ids: List[str],
        default_datasets: List[str],
        premise_category: PremiseCategory = "VALUATION_MISMATCH",
        calculation_ids: Optional[List[str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Query LLM to dynamically author structured premises and the step's conclusion in a single call.
        Returns dict with keys: 'structured_premises', 'conclusion'.

        The no-dossier fallback; the pipeline takes evaluate_universal_dossier_factor.
        """
        if not self.is_llm_available():
            return None
        return self._structured_analysis(factor_id, factor_name, data_context, premise_ids, default_datasets,
                                         premise_category, calculation_ids)

    def _structured_analysis(self, factor_id: str, factor_name: str, data_context: str, premise_ids: List[str],
                             default_datasets: List[str], premise_category: PremiseCategory,
                             calculation_ids: Optional[List[str]]) -> Optional[Dict[str, Any]]:
        prompt = build_factor_prompt(factor_id, factor_name, data_context)

        raw_res = self._call_cli(
            prompt,
            "You are an institutional equity research AI. You output strictly valid JSON "
            "conforming to the requested schema with no extra text.",
            tier=self.TIER_DEFAULT,
        )
        if not raw_res:
            return None

        llm_premises = raw_res.get("structured_premises", [])
        parsed_premises: List[StructuredPremise] = []

        if isinstance(llm_premises, list) and len(llm_premises) > 0:
            for idx, p in enumerate(llm_premises):
                pid = f"P{idx+1}"  # by its place in the answer, as the check counts (2026-11-14)
                if isinstance(p, dict):
                    fact = str(p.get("empirical_fact") or p.get("core_assertion") or p.get("fact") or p.get("assertion") or "").strip()
                    mech = str(p.get("economic_mechanism") or p.get("mechanism") or p.get("causality") or "").strip()
                    dec = str(p.get("decision_implication") or p.get("claimed_implication") or p.get("implication") or "").strip()
                    emergent = bool(p.get("is_emergent_insight", False))
                    # This surface has no dossier -- it is the fallback used
                    # when a step has only a data_context -- so there is nothing
                    # to check a quote against. An unverifiable quote is dropped
                    # for the same reason a wrong one is: it looks checkable and
                    # is not. The line used to reference `dossier_text`, which
                    # is not a parameter here, so any response carrying a
                    # source_quote (the prompt asks for one) raised NameError
                    # and took the step out. Reached only because the pipeline
                    # prefers evaluate_universal_dossier_factor.
                    quote = ""
                    parsed_premises.append(
                        StructuredPremise(
                            premise_id=pid,
                            premise_category=premise_category,
                            empirical_fact=fact or f"Metric observation: {default_datasets[0]}",
                            economic_mechanism=mech,
                            decision_implication=dec,
                            is_emergent_insight=emergent,
                            source_quote=quote,
                            source_section=str(p.get("source_section") or "").strip() if quote else "",
                            citation_ids=p.get("citation_ids") or default_datasets,
                            calculation_ids=calculation_ids or [],
                        )
                    )
                elif isinstance(p, str):
                    parsed_premises.append(
                        StructuredPremise(
                            premise_id=pid,
                            premise_category=premise_category,
                            empirical_fact=p.strip(),
                            economic_mechanism="",
                            decision_implication="",
                            citation_ids=default_datasets,
                            calculation_ids=calculation_ids or [],
                        )
                    )

        elif "reasoning" in raw_res and isinstance(raw_res["reasoning"], list):
            for idx, r_text in enumerate(raw_res["reasoning"][:len(premise_ids)]):
                pid = f"P{idx+1}"  # by its place in the answer, as the check counts (2026-11-14)
                parsed_premises.append(
                    StructuredPremise(
                        premise_id=pid,
                        premise_category=premise_category,
                        empirical_fact=str(r_text).strip(),
                        economic_mechanism="",
                        decision_implication="",
                        citation_ids=default_datasets,
                        calculation_ids=calculation_ids or [],
                    )
                )

        conclusion = _parse_conclusion(raw_res, [p.premise_id for p in parsed_premises], default_datasets,
                                       calculation_ids)
        return {"structured_premises": parsed_premises, "conclusion": conclusion}

    def classify_archetype_and_catalysts(
        self, market: Any, fin: Any, anonymize: bool = False, as_of_date: Optional[str] = None,
        filing: "Optional[SECFilingSections]" = None, former_names: Sequence[str] = (),
    ) -> Optional[Dict[str, Any]]:
        """
        Classify the company into his investment categories (course-pdf-32 S3-4; since
        2026-11-25, src/schemas/archetype.py) and discover 3-5 company-specific
        catalysts and kill-factors. The prompt carries the measured figures; under
        HOMM_STEP1_EVIDENCE (2026-11-25, prompts.step1_evidence) also the company's
        filing (`filing`, the dossier's document, read before this step) or the
        date-locked tools, that filing bound to them. `former_names` are masked
        with the company's name, as in the dossier.

        Cached like the 30 analytical steps, and for the same reason. This one
        result is embedded in the dossier every step reads, so resampling it
        resampled all 30 prompts: a rerun of identical code reported
        `cache=0h/31m` and moved 14 of 30 step scores. It was the only LLM call
        in the pipeline that was not cached.
        """
        if not self.is_llm_available():
            return None

        evidence = step1_evidence()
        prompt = build_archetype_prompt(market, fin, anonymize=anonymize, as_of_date=as_of_date)
        ticker = getattr(market, "ticker", "") or ""
        company_name = getattr(market, "company_name", None)
        tools: Optional[Tuple[str, str, str]] = None
        if evidence == "filing":
            # Masked as the dossier masks it (prompts._step_parts).
            shown = Mask(company_name, ticker, former_names) if anonymize else None
            prompt = prompt + step1_filing_text(filing, as_of_date, shown)
        elif evidence == "tools" and as_of_date:
            prompt = prompt + STEP1_TOOLS_NOTE + (step_tools.TARGET_NOTE if anonymize else "")
            tools = (as_of_date, step_tools.STEP1, ticker)
        # Anonymised, the answer is written in the masked vocabulary; the
        # report and the dossier get the names back (the steps mask them again).
        mask = Mask(company_name, ticker, former_names, as_of_date=as_of_date) if anonymize else None
        cached = self.step_cache.get(ticker, as_of_date, "Step1Archetype", prompt)
        if cached is not None:
            self.cache_hits += 1
            self._log_step("Step1Archetype", prompt, self.TIER_DEFAULT, "cache")
            return mask.restore_all(cached) if mask else cached

        if tools is not None:
            # The company under its mask, and its own filing, for the tools.
            if anonymize:
                step_tools.bind_target(step_tools.STEP1, as_of_date or "", ticker, {
                    "ticker": ticker, "company_name": company_name, "former_names": list(former_names or [])})
            step_tools.bind_filing(step_tools.STEP1, as_of_date or "", ticker,
                                   step_tools.filing_payload(filing, ticker))
        try:
            res = self._call_cli(
                prompt,
                "You are an institutional hedge fund strategist specializing in Florian Homm's "
                "investment methodology. Output strictly valid JSON only.",
                tier=self.TIER_DEFAULT,
                tools=tools,
            )
        finally:
            if tools is not None:
                step_tools.bind_target(step_tools.STEP1, as_of_date or "", ticker, None)
                step_tools.bind_filing(step_tools.STEP1, as_of_date or "", ticker, None)
        self._log_step("Step1Archetype", prompt, self.TIER_DEFAULT, "model" if res else "no_usable_answer")
        if res is not None:
            self.step_cache.put(ticker, as_of_date, "Step1Archetype", prompt, res)
        return mask.restore_all(res) if (mask and res is not None) else res

    def ideate_and_discover_metrics(
        self,
        company_name: Optional[str],
        ticker: str,
        sector: Optional[str] = None,
        industry: Optional[str] = None,
        archetype_name: str = "",
        catalysts: Optional[List[str]] = None,
        kill_factors: Optional[List[str]] = None,
        discovery_service: Optional[Any] = None,
        market: Optional[Any] = None,
        fin: Optional[Any] = None,
        macro: Optional[Any] = None,
        anonymize: bool = False,
        former_names: Sequence[str] = (),
        as_of_date: Optional[str] = None,
    ) -> List[Any]:
        """
        AI autonomously ideates 2 to 4 specialized industry/macro metrics beyond default set
        and resolves them via discovery_service into DiscoveredMetricItem objects.

        WHICH metrics get ideated is cached per (ticker, as_of_date), like the
        archetype above. It was the one model call in the run that was not, and
        it is the one whose answer is embedded in all thirty downstream step
        prompts -- so a fresh draw ("FCF Yield on Market Cap" instead of "Share
        Repurchase Cash Outflow") changed every prompt, changed every prompt
        hash, and missed the entire step cache. SAX accumulated five distinct
        Factor 1 entries that way, and a re-run that should have replayed from
        disk paid for all thirty steps again.

        Only the SELECTION is pinned. Each metric's value is still resolved live
        through discovery_service, so point-in-time correctness is untouched.
        """
        discovered_items = []
        # An unresolved sector or industry reads UNAVAILABLE, never "None".
        dossier_summary = (f"Sector: {sector or 'UNAVAILABLE'}, Industry: {industry or 'UNAVAILABLE'}, "
                           f"Archetype: {archetype_name}.")
        if catalysts:
            dossier_summary += f" Catalysts: {', '.join(catalysts)}."
        if kill_factors:
            dossier_summary += f" Kill Factors: {', '.join(kill_factors)}."

        if self.is_llm_available():
            prompt = build_metric_ideation_prompt(ticker, company_name, sector, industry, dossier_summary,
                                                  anonymize=anonymize, former_names=former_names)
            res = self.step_cache.get(ticker, as_of_date, "Step1_5Discovery", prompt)
            if res is not None:
                self.cache_hits += 1
                self._log_step("Step1_5Discovery", prompt, self.TIER_DEFAULT, "cache")
            else:
                res = self._call_default_tier(prompt, "You are a quantitative hedge fund analyst. Output valid JSON only.")
                tier_used = self.TIER_DEFAULT
                if not res:
                    # A retry at the cheap tier, not a second provider.
                    res = self._call_cheap_tier(prompt)
                    tier_used = self.TIER_CHEAP
                self._log_step("Step1_5Discovery", prompt, tier_used, "model" if res else "no_usable_answer")
                if res is not None:
                    self.step_cache.put(ticker, as_of_date, "Step1_5Discovery", prompt, res)

            if res and isinstance(res.get("requested_metrics"), list) and discovery_service:
                for req in res["requested_metrics"]:
                    if not isinstance(req, dict) or not req.get("metric_name"):
                        continue
                    prov = (req.get("provider") or "").upper()
                    ident = req.get("provider_identifier")
                    formula = req.get("derivation_formula")
                    name = req.get("metric_name")
                    # The model's own category label, or no request: a metric it
                    # did not classify is not filed under a default "INDUSTRY".
                    cat = req.get("category")
                    rat = req.get("strategic_rationale", "")

                    item = None
                    if prov and cat and (ident or formula):
                        try:
                            item = discovery_service.fetch_or_derive_metric(
                                requested_name=name,
                                category=cat,
                                ticker=ticker,
                                market=market,
                                fin=fin,
                                macro=macro,
                                provider=prov,
                                provider_identifier=ident,
                                custom_derivation=formula,
                                # LLM-proposed metric names are free text and can accidentally
                                # keyword-match the commodity/peer-basket/FX branches, which still
                                # resolve through fabricated fixture data -- see
                                # open_multi_asset_engine_fake_commodity_data_gap.md and
                                # open_multi_asset_engine_peer_fx_scope_gap.md. Block that path here
                                # until those are fixed independently.
                                allow_multi_asset_resolution=False,
                            )
                        except Exception:
                            logger.warning(
                                "ideate_and_discover_metrics: fetch_or_derive_metric failed for metric=%r provider=%r",
                                name, prov, exc_info=True,
                            )
                            item = None

                    if item:
                        discovered_items.append(item)

        # Ensure at least standard baseline metrics are discovered if AI returned fewer than 2
        if len(discovered_items) < 2 and discovery_service:
            baseline = discovery_service.discover_extended_company_metrics(market, fin, macro)
            for b_item in baseline:
                if not any(d.metric_name == b_item.metric_name for d in discovered_items):
                    discovered_items.append(b_item)

        return discovered_items

    def evaluate_factor_unconstrained(
        self,
        factor_id: str,
        factor_name: str,
        company_name: str,
        ticker: str,
        dossier_text: str,
        premise_ids: List[str],
        default_datasets: List[str],
        premise_category: PremiseCategory = "VALUATION_MISMATCH",
        calculation_ids: Optional[List[str]] = None,
        custom_rubric: Optional[str] = None,
        anonymize: bool = False,
        as_of_date: Optional[str] = None,
        former_names: Sequence[str] = (),
        documents: "Optional[Sequence[QuotableDocument]]" = None,
    ) -> Optional[Dict[str, Any]]:
        """Alias for evaluate_universal_dossier_factor."""
        return self.evaluate_universal_dossier_factor(
            factor_id=factor_id,
            factor_name=factor_name,
            company_name=company_name,
            ticker=ticker,
            dossier_text=dossier_text,
            premise_ids=premise_ids,
            default_datasets=default_datasets,
            premise_category=premise_category,
            calculation_ids=calculation_ids,
            custom_rubric=custom_rubric,
            anonymize=anonymize,
            as_of_date=as_of_date,
            former_names=former_names,
            documents=documents,
        )

    def evaluate_universal_dossier_factor(
        self,
        factor_id: str,
        factor_name: str,
        company_name: str,
        ticker: str,
        dossier_text: str,
        premise_ids: List[str],
        default_datasets: List[str],
        premise_category: PremiseCategory = "VALUATION_MISMATCH",
        calculation_ids: Optional[List[str]] = None,
        custom_rubric: Optional[str] = None,
        anonymize: bool = False,
        as_of_date: Optional[str] = None,
        former_names: Sequence[str] = (),
        documents: "Optional[Sequence[QuotableDocument]]" = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Query LLM with the complete unconstrained dossier, allowing the AI to freely select
        the top 3 to 5 decisive metrics for this factor.

        Anonymised (src/router/masking.py), the step and its check read the
        masked inputs, quotes are verified against the masked dossier the step
        was shown, and the names go back into the answer only at the end.

        THE ANALYSIS ALONE (user decision 2026-10-15). A step is written,
        checked and read back with no grade in view, and nothing grades it
        afterwards; the grading call that read the finished analysis beside
        Homm's grading (since 2026-10-07) was removed.
        """
        if not self.is_llm_available():
            return None
        return self._analysis(factor_id, factor_name, company_name, ticker, dossier_text, premise_ids,
                              default_datasets, premise_category, calculation_ids, custom_rubric,
                              anonymize, as_of_date, former_names, documents)

    def _analysis(self, factor_id: str, factor_name: str, company_name: str, ticker: str, dossier_text: str,
                  premise_ids: List[str], default_datasets: List[str], premise_category: PremiseCategory,
                  calculation_ids: Optional[List[str]], custom_rubric: Optional[str], anonymize: bool,
                  as_of_date: Optional[str], former_names: Sequence[str],
                  documents: "Optional[Sequence[QuotableDocument]]" = None) -> Optional[Dict[str, Any]]:
        """The step's analysis -- premises, state, conclusion, the data it
        lacked -- checked against its inputs, with the company's names put back."""
        prompt = build_unconstrained_factor_prompt(
            factor_id=factor_id,
            factor_name=factor_name,
            company_name=company_name,
            ticker=ticker,
            dossier_text=dossier_text,
            custom_rubric=custom_rubric,
            anonymize=anonymize,
            former_names=former_names,
        )
        mask = Mask(company_name, ticker, former_names, as_of_date=as_of_date) if anonymize else None
        # The earlier steps of this analysis, in full, through the earlier-step
        # tool (HOMM_CARRY_FORWARD, 2026-10-17) -- masked like the dossier.
        earlier = carry_forward.tool_records(factor_id, ticker, as_of_date) if as_of_date else {}
        if earlier:
            step_tools.bind_earlier(factor_id, as_of_date or "", ticker, {
                k: {"text": mask.apply(v["text"]) if mask else v["text"],
                    "documents": [mask.apply(d) if mask else d for d in v["documents"]]}
                for k, v in earlier.items()})
        # Under masking a tool step can ask for the company by its mask
        # (2026-11-14): the tools read it and mask it in what they return.
        target = bool(mask and as_of_date and step_tools.enabled_for(factor_id))
        if target:
            step_tools.bind_target(factor_id, as_of_date or "", ticker, {
                "ticker": ticker, "company_name": company_name, "former_names": list(former_names or [])})
        try:
            return self._analysis_with_tools(
                prompt, mask, bool(earlier), factor_id, factor_name, company_name, ticker, dossier_text,
                premise_ids, default_datasets, premise_category, calculation_ids, custom_rubric, anonymize,
                as_of_date, former_names, documents)
        finally:
            if earlier:
                step_tools.bind_earlier(factor_id, as_of_date or "", ticker, None)
            if target:
                step_tools.bind_target(factor_id, as_of_date or "", ticker, None)

    def _analysis_with_tools(self, prompt: str, mask: Optional[Mask], earlier: bool, factor_id: str,
                             factor_name: str, company_name: str, ticker: str, dossier_text: str,
                             premise_ids: List[str], default_datasets: List[str],
                             premise_category: PremiseCategory, calculation_ids: Optional[List[str]],
                             custom_rubric: Optional[str], anonymize: bool, as_of_date: Optional[str],
                             former_names: Sequence[str],
                             documents: "Optional[Sequence[QuotableDocument]]" = None) -> Optional[Dict[str, Any]]:
        # The step's own tools, when HOMM_STEP_TOOLS names it (2026-10-15). The
        # note changes the prompt, so a tool answer is never a cached tool-less one.
        fetch = bool(as_of_date and step_tools.enabled_for(factor_id))
        tools = (as_of_date, factor_id, ticker) if (as_of_date and (fetch or earlier)) else None
        if fetch:
            prompt = prompt + step_tools.TOOLS_NOTE
            if step_tools.target_bound(factor_id, as_of_date or "", ticker):
                prompt = prompt + step_tools.TARGET_NOTE
            # The DCF tool, where the step bound the company's measured DCF
            # (2026-10-17, Factor 15).
            if step_tools.valuation_bound(factor_id, as_of_date or "", ticker):
                prompt = prompt + step_tools.VALUATION_NOTE
                if carry_forward.enabled():
                    prompt = prompt + step_tools.CENTRAL_NOTE
        if earlier:
            prompt = prompt + step_tools.EARLIER_NOTE
        shown_dossier = mask.apply(dossier_text) if mask else dossier_text
        shown_documents = _shown_documents(documents, mask)

        # The step's tier (src/router/llm_steps.py). Every tier has run the
        # same model at the same effort since 2026-10-06.
        tier = llm_steps.tier_for(factor_id)

        # Only an answer the step can use is cached (2026-09-28). The cache
        # used to store whatever came back, so an answer with too few premises
        # or no valid word was replayed on every later call with the same
        # prompt -- which would turn the step-level retry
        # (src/workflows/_step_kit.attempt_step) into asking the same broken
        # answer twice. For the same reason a cached answer that does not
        # parse under the current contract is asked again, not reused.
        # What the step fetched in its first answer stays quotable in its
        # second (the redo after a check finding keeps quotes from it).
        earlier_calls: List[Dict[str, Any]] = []

        def parse(raw: Dict[str, Any]) -> Optional[Dict[str, Any]]:
            own = (raw.get("_tool_calls") or []) if isinstance(raw, dict) else []
            calls = earlier_calls + [c for c in own if c not in earlier_calls]
            fetched = step_tools.fetched_text(calls)
            docs = shown_documents
            if calls and docs is not None:
                docs = list(docs) + step_tools.documents(calls)
            ans = self._dossier_answer(raw, factor_id=factor_id, premise_ids=premise_ids,
                                       default_datasets=default_datasets, premise_category=premise_category,
                                       calculation_ids=calculation_ids,
                                       dossier_text=shown_dossier + ("\n\n" + fetched if fetched else ""),
                                       documents=docs)
            if ans is not None and carry_forward.enabled():
                # The answer's own tool calls (for the later steps' earlier-step
                # tool) and Factor 15's chosen scenario travel with it.
                ans = {**ans, "_tool_calls": calls,
                       "central_scenario": str(raw.get("central_scenario") or "").strip()}
            return ans

        answer, raw_res = self._step_answer(factor_id, ticker, as_of_date, prompt, tier, parse, tools=tools)
        if raw_res is not None:
            earlier_calls.extend(raw_res.get("_tool_calls") or [])
        if answer is not None and raw_res is not None and self._checks(factor_id):
            inputs = step_inputs(factor_id, factor_name, company_name, ticker, dossier_text,
                                 custom_rubric=custom_rubric, anonymize=anonymize, former_names=former_names)
            fetched = step_tools.fetched_text(raw_res.get("_tool_calls") or [])
            if fetched:
                inputs = inputs._replace(text=inputs.text + "\n\n" + fetched)
            answer = self._checked_answer(factor_id, ticker, as_of_date, prompt, tier, inputs, answer, raw_res,
                                          parse, tools=tools)
        if answer is not None and carry_forward.enabled():
            self._record_central_scenario(factor_id, ticker, as_of_date, answer)
        if answer is None or mask is None:
            return answer
        unmasked_inputs = step_inputs(factor_id, factor_name, company_name, ticker, dossier_text,
                                      custom_rubric=custom_rubric).text
        return _unmasked_answer(answer, mask, dossier_text, unmasked_inputs)

    def _record_central_scenario(self, factor_id: str, ticker: str, as_of_date: Optional[str],
                                 answer: Dict[str, Any]) -> None:
        """Factor 15's chosen scenario, recomputed by the engine from the call
        that ran it, as this analysis's valuation (router/carry_forward.py).
        Nothing when the step named none, or a label it never ran: the
        measured DCF then stays the target."""
        base = step_tools.bound_valuation(factor_id, as_of_date or "", ticker)
        label = str(answer.get("central_scenario") or "").strip()
        if base is None or not label:
            return
        runs = [c for c in (answer.get("_tool_calls") or [])
                if c.get("tool") == step_tools.DCF_TOOL["name"] and not c.get("error")
                and str((c.get("arguments") or {}).get("label") or "").strip().casefold() == label.casefold()]
        if not runs:
            logger.warning("%s: central_scenario %r names no scenario the step ran; the measured DCF stays "
                           "the target", factor_id, label)
            return
        try:
            res, set_lines, schedule, ran_label = step_tools.dcf_scenario(base, runs[-1].get("arguments") or {})
        except ValueError as exc:
            logger.warning("%s: central scenario %r could not be recomputed (%s)", factor_id, label, exc)
            return
        if res is None or res.implied_fair_value_per_share is None or res.upside_downside_pct is None:
            return
        valuation = {
            "label": ran_label, "value_per_share": res.implied_fair_value_per_share, "price": base["price"],
            "currency": base.get("currency"), "upside_pct": res.upside_downside_pct,
            "set_in_call": "; ".join(set_lines), "schedule": schedule,
            "summary": res.model_assumptions_summary}
        if carry_forward.scenario_range_enabled():
            valuation["scenarios"] = self._every_scenario(base, answer)
        carry_forward.set_valuation(ticker, as_of_date, valuation)

    @staticmethod
    def _every_scenario(base: Dict[str, Any], answer: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Every scenario the step ran with its DCF tool -- the last run of each
        label -- recomputed by the engine (HOMM_SCENARIO_RANGE)."""
        last: Dict[str, Dict[str, Any]] = {}
        for c in answer.get("_tool_calls") or []:
            if c.get("tool") == step_tools.DCF_TOOL["name"] and not c.get("error"):
                label = str((c.get("arguments") or {}).get("label") or "").strip()
                if label:
                    last[label.casefold()] = c.get("arguments") or {}
        out = []
        for args in last.values():
            try:
                res, _lines, _schedule, ran_label = step_tools.dcf_scenario(base, args)
            except ValueError:
                continue
            if res is not None and res.implied_fair_value_per_share is not None and res.upside_downside_pct is not None:
                out.append({"label": ran_label, "value_per_share": res.implied_fair_value_per_share,
                            "upside_pct": res.upside_downside_pct})
        return sorted(out, key=lambda s: s["value_per_share"])

    _STEP_SYSTEM = ("You are an institutional equity research AI. Output strictly valid JSON "
                    "conforming to the requested structure.")
    def _step_answer(self, factor_id: str, ticker: str, as_of_date: Optional[str], prompt: str, tier: str,
                     parse, tools: Optional[Tuple[str, str, str]] = None) -> tuple:
        """(the step's usable answer, the raw reply it was parsed from), from
        the step cache or the model; (None, None) when there is none."""
        cached = self.step_cache.get(ticker, as_of_date, factor_id, prompt)
        if cached is not None:
            answer = parse(cached)
            if answer is not None:
                self.cache_hits += 1
                self._log_step(factor_id, prompt, tier, "cache")
                return answer, cached
            logger.warning("%s: the cached answer is not usable under the current contract; asking again",
                           factor_id)

        # If this step reasons over the same document as an earlier one,
        # continue that session: cli_resume sends only the follow-up
        # message, not the system prompt or the dossier again.
        # Not with the earlier steps carried forward (router/carry_forward.py):
        # the step then reads what they concluded explicitly, the same whether
        # they came from the cache or the model.
        parent = llm_steps.parent_step(factor_id) if not carry_forward.enabled() else None
        resume_id = self._sessions.get(parent) if parent else None
        raw_res = self._call_cli(prompt, self._STEP_SYSTEM, tier=tier, resume_session_id=resume_id, tools=tools)
        if raw_res is None and resume_id:
            # The parent session may have expired. One clean retry as a
            # fresh call, so session reuse can never make a step FAIL that
            # would otherwise have succeeded -- it is an optimisation only.
            raw_res = self._call_cli(prompt, self._STEP_SYSTEM, tier=tier, tools=tools)
        if not raw_res:
            self._log_step(factor_id, prompt, tier, "no_usable_answer")
            return None, None
        answer = parse(raw_res)
        self._log_step(factor_id, prompt, tier, "model" if answer is not None else "no_usable_answer")
        if answer is None:
            return None, None
        self._sessions[factor_id] = self.last_session_id
        self.step_cache.put(ticker, as_of_date, factor_id, prompt, raw_res)
        return answer, raw_res

    # ------------------------------------------------------------------
    # THE INDEPENDENT CHECK (src/router/step_check.py, 2026-10-06)
    # ------------------------------------------------------------------
    def _checks(self, factor_id: str) -> bool:
        return self.check_steps and factor_id in step_check.CHECKED_STEPS

    def _checked_answer(self, factor_id: str, ticker: str, as_of_date: Optional[str], prompt: str, tier: str,
                        inputs: StepInputs, answer: Dict[str, Any], raw_res: Dict[str, Any],
                        parse, tools: Optional[Tuple[str, str, str]] = None) -> Dict[str, Any]:
        """The step's answer after the independent check: the first answer
        when the check finds nothing; otherwise the step's second answer, made
        with the findings before it and checked again. The answer kept carries
        the record (StepConclusion.check). Never None: a check that cannot be
        completed leaves the answer standing, NOT_CHECKED."""
        first = self._run_check(f"{factor_id} check", ticker, as_of_date, tier, inputs, answer)
        if first is None:
            return _with_check(answer, StepCheck(
                status="NOT_CHECKED", reason="the check of this answer could not be completed"))
        findings, dropped, unmatched, quotes = first
        if not findings:
            return _with_check(step_check.mark_unmatched_quotes(answer, quotes), StepCheck(
                status="PASSED", unmatched_figures=unmatched, discarded_findings=dropped, unmatched_quotes=quotes))

        logger.info("%s: the check found %d problem(s); asking the step once more", factor_id, len(findings))
        redo_id = f"{factor_id} redo"
        first_raw = inputs.mask.apply_all(raw_res) if inputs.mask else raw_res
        redo_prompt = build_step_redo_prompt(prompt, first_raw, findings)
        redo_raw = self.step_cache.get(ticker, as_of_date, redo_id, redo_prompt)
        redo = parse(redo_raw) if redo_raw is not None else None
        if redo is not None:
            self.cache_hits += 1
            self._log_step(redo_id, redo_prompt, tier, "cache")
        else:
            # A fresh call, not the step's own session: the step's first
            # answer may have come from the cache, and this way the redo reads
            # the same whichever it did. Asked twice before the first answer is
            # kept (2026-10-07): on the Lockheed run of 2026-10-06 one second
            # answer that did not parse left Factor 2 FLAGGED on the very
            # answer its check had found wrong.
            for _ in range(REDO_ATTEMPTS):
                redo_raw = self._call_cli(redo_prompt, self._STEP_SYSTEM, tier=tier, tools=tools)
                redo = parse(redo_raw) if redo_raw else None
                self._log_step(redo_id, redo_prompt, tier, "model" if redo is not None else "no_usable_answer")
                if redo is not None and redo_raw is not None:
                    self._sessions[factor_id] = self.last_session_id
                    self.step_cache.put(ticker, as_of_date, redo_id, redo_prompt, redo_raw)
                    break
        if redo is None:
            return _with_check(step_check.mark_unmatched_quotes(answer, quotes), StepCheck(
                status="FLAGGED", first_findings=findings, findings=findings, unmatched_figures=unmatched,
                discarded_findings=dropped, unmatched_quotes=quotes,
                reason="the step could not answer again with the findings before it, so its first answer is kept"))

        responded = step_check.with_responses(findings, redo_raw)
        redo_fetched = step_tools.fetched_text((redo_raw or {}).get("_tool_calls") or [])
        if redo_fetched:
            inputs = inputs._replace(text=inputs.text + "\n\n" + redo_fetched)
        second = self._run_check(f"{factor_id} recheck", ticker, as_of_date, tier, inputs, redo)
        if second is None:
            redo_quotes = step_check.unmatched_quotes(step_check.answer_claims(redo), inputs.text)
            return _with_check(step_check.mark_unmatched_quotes(redo, redo_quotes), StepCheck(
                status="NOT_CHECKED", first_findings=responded, discarded_findings=dropped,
                unmatched_quotes=redo_quotes,
                reason="the step answered again on the check's findings, and the check of that second "
                       "answer could not be completed"))
        remaining, dropped2, unmatched2, quotes2 = second
        return _with_check(step_check.mark_unmatched_quotes(redo, quotes2), StepCheck(
            status="FLAGGED" if remaining else "RESOLVED", first_findings=responded, findings=remaining,
            unmatched_figures=unmatched2, discarded_findings=dropped + dropped2, unmatched_quotes=quotes2))

    def _run_check(self, check_id: str, ticker: str, as_of_date: Optional[str], tier: str,
                   inputs: StepInputs, answer: Dict[str, Any]):
        """(verified findings, findings dropped, figures the engine could not
        find) for one answer, or None when no check could be had. A fresh
        call every time -- never a session the step wrote in."""
        answer_text = step_check.render_answer(answer)
        if inputs.mask is not None:
            # The answer in the vocabulary the step was given, whatever names
            # the model wrote into it itself.
            answer_text = inputs.mask.apply(answer_text)
        unmatched = step_check.unmatched_figures(step_check.answer_claims(answer), inputs.text)
        quotes = step_check.unmatched_quotes(step_check.answer_claims(answer), inputs.text)
        n_premises = len(answer.get("structured_premises") or [])
        check_prompt = build_step_check_prompt(inputs, as_of_date, answer_text, unmatched, n_premises, quotes)

        def parse_check(raw: Any):
            return step_check.parse_findings(raw, answer_text, inputs.text, n_premises, quotes)

        cached = self.step_cache.get(ticker, as_of_date, check_id, check_prompt)
        parsed = parse_check(cached) if cached is not None else None
        if parsed is not None:
            self.cache_hits += 1
            self._log_step(check_id, check_prompt, tier, "cache")
        else:
            raw = self._call_cli(check_prompt, "You check an equity analysis step against its own inputs. "
                                 "Output strictly valid JSON.", tier=tier)
            parsed = parse_check(raw) if raw else None
            self._log_step(check_id, check_prompt, tier, "model" if parsed is not None else "no_usable_answer")
            if parsed is None or raw is None:
                logger.warning("%s: no usable check came back", check_id)
                return None
            self.step_cache.put(ticker, as_of_date, check_id, check_prompt, raw)
        findings, dropped = parsed
        if dropped:
            logger.info("%s: %d finding(s) dropped -- their quotes do not occur in the answer or the inputs",
                        check_id, dropped)
        return findings, dropped, unmatched, quotes

    def _dossier_answer(
        self,
        raw_res: Dict[str, Any],
        factor_id: str,
        premise_ids: List[str],
        default_datasets: List[str],
        premise_category: PremiseCategory,
        calculation_ids: Optional[List[str]],
        dossier_text: str,
        documents: "Optional[Sequence[QuotableDocument]]" = None,
    ) -> Optional[Dict[str, Any]]:
        """The step's answer -- premises with their quotes checked against the
        dossier, and its conclusion -- or None when it is not one a step can
        use."""
        if not isinstance(raw_res, dict):
            return None
        llm_premises = raw_res.get("structured_premises", [])
        parsed_premises: List[StructuredPremise] = []

        if isinstance(llm_premises, list) and len(llm_premises) > 0:
            for idx, p in enumerate(llm_premises):
                pid = f"P{idx+1}"  # by its place in the answer, as the check counts (2026-11-14)
                if isinstance(p, dict):
                    fact = str(p.get("empirical_fact") or p.get("core_assertion") or p.get("fact") or p.get("assertion") or "").strip()
                    mech = str(p.get("economic_mechanism") or p.get("mechanism") or p.get("causality") or "").strip()
                    dec = str(p.get("decision_implication") or p.get("claimed_implication") or p.get("implication") or "").strip()
                    emergent = bool(p.get("is_emergent_insight", False))
                    # VERIFY the quote against the dossier before storing it.
                    # This is the path the entire 30-step pipeline actually
                    # takes; the identical block in evaluate_factor_structured
                    # (the no-dossier fallback) is almost never reached, and
                    # carrying the quote only there left grounded citations at
                    # 0.00 on a run whose premises were genuinely quoting 10-K
                    # text. A quote the dossier does not contain is dropped:
                    # a citation that looks checkable and is not is worse than
                    # none at all.
                    quote, doc = _grounded_quote(p.get("source_quote"), dossier_text, documents)
                    parsed_premises.append(
                        StructuredPremise(
                            premise_id=pid,
                            premise_category=premise_category,
                            empirical_fact=fact or f"Dossier metric: {default_datasets[0]}",
                            economic_mechanism=mech,
                            decision_implication=dec,
                            is_emergent_insight=emergent,
                            source_quote=quote,
                            # The section it was FOUND in, where a document matched;
                            # the model's own label only without documents.
                            source_section=((doc.section if doc else str(p.get("source_section") or "").strip())
                                            if quote else ""),
                            source_document=doc.document if doc else "",
                            source_type=doc.source_type if doc else "",
                            source_url=doc.source_url if doc else None,
                            citation_ids=p.get("citation_ids") or default_datasets,
                            calculation_ids=calculation_ids or [],
                        )
                    )
                elif isinstance(p, str):
                    parsed_premises.append(
                        StructuredPremise(
                            premise_id=pid,
                            premise_category=premise_category,
                            empirical_fact=p.strip(),
                            economic_mechanism="",
                            decision_implication="",
                            citation_ids=default_datasets,
                            calculation_ids=calculation_ids or [],
                        )
                    )

        # Every one of the 30 evaluators builds its evidence list from
        # premises[0..2] by position, so a model that answers with two premises
        # instead of the three-to-five the prompt asks for raises IndexError and
        # takes the whole run down -- at roughly 50 minutes of live calls per
        # ticker, that is an expensive way to learn the model was terse. It is
        # no answer instead: the step is asked once more and is otherwise
        # INCOMPLETE (src/workflows/_step_kit.attempt_step). Padding with
        # blank premises was the alternative and is worse: it would ship an
        # empty premise as if it were analysis.
        if len(parsed_premises) < _MIN_PREMISES:
            logger.warning(
                "%s: model returned %d premises, need %d; not a usable answer",
                factor_id, len(parsed_premises), _MIN_PREMISES,
            )
            return None

        conclusion = _parse_conclusion(raw_res, [p.premise_id for p in parsed_premises], default_datasets,
                                       calculation_ids)
        if conclusion is None:
            logger.warning("%s: the answer carries no usable state or conclusion", factor_id)
            return None
        return {"structured_premises": parsed_premises, "conclusion": conclusion}
