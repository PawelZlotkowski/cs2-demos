"""Coach jobs (AI Coach plan §6.2, T25–T27): moment selection, explanations, Ask.

Every job ends in something the verifier accepted or in a code fallback:

- selection: model picks → ``select_moments`` tool (verifies and stores) →
  a near miss is fitted to the clip rules in code (``repair_moments``); only
  unusable output is sent back to the model once → else the code ranker's
  moments stay.
- explanation (moment or on-demand round): tool loop → ``verify_text`` →
  one repair → else the finding templates in the requested language.
- Ask: same as explanation with 1–3 sentences; progress is reported per tool
  step, and the answer is sent only once verified (never a claim that is
  withdrawn afterwards).

The jobs are async (the MCP client is async); ``run_sync`` runs one from a
worker thread or a sync endpoint.
"""

from __future__ import annotations

import asyncio
import functools
import hashlib
import json
import logging
import re
import subprocess
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TypeVar

from app.analysis.policy import policy_description
from app.analysis.ranker import MIN_EACH, MIN_MOMENTS, TARGET, rank_moments
from app.coach.agent import AgentRun, CoachAgent, StepCallback, TraceWriter, run_record
from app.coach.examples import EXAMPLE_RULE, example_context
from app.coach.backends import InProcessTools, MCPTools
from app.coach.llm_client import LLM, LLMClient, LLMError, json_schema_format
from app.coach.prompts import load_prompt
from app.coach.review import (
    ReviewPart,
    fallback_summary,
    fallback_wrapup,
    practice_drills,
    review_findings,
    review_numbers,
)
from app.coach.tools import TOOLS, MomentPick, _finding_row, _map_key, cross_match_findings, player_match_refs, to_json
from app.coach.verify import (
    CITATION_RE,
    LANGUAGE_NAMES,
    VerifyContext,
    autocite,
    citations_in,
    fallback_text,
    repair_moments,
    verify_text,
)
from app.core.config import settings
from app.rag.aliases import expand, fold
from app.rag.index import default_index, infer_map, infer_side
from app.rag.ingest import shown_text
from app.models.contracts import (
    AskRequest,
    CoachAskRequest,
    Finding,
    MomentExplanation,
    PracticePlan,
    SelectedMoment,
)

logger = logging.getLogger(__name__)

T = TypeVar("T")
# Coach page (doc 29 R05): only tools that work without a current match
ACROSS_TOOLS = {"list_matches", "find_moments", "get_player_history", "search_knowledge"}

# Candidates shown to the selection model (plan §6.2: top ~40 by severity)
MAX_CANDIDATES = 40
# Thinking for moment selection, capped. Measured 1 Dec 2026 with Gemma 26B on three matches: full
# thinking took 70-130 s per attempt; none took 10-12 s but wrote zero-length windows; 2048 tokens took
# 31-35 s and every first answer passed the rules after repair_moments.
SELECT_THINKING = True
SELECT_THINKING_BUDGET = 2048  # tokens of reasoning, then the JSON
MIN_GOOD_CANDIDATES = 12
# Extra prompt rules per answer language (first live run, 26 Sep: weak Polish)
LANGUAGE_NOTES = {
    "en": "",
    "pl": (
        "\n- Polish: write correct Polish grammar with the right case endings (dobrej wymiany, szybkiej śmierci)."
        "\n- Polish: avoid gendered past-tense verbs (zginąłeś/zginęłaś); use noun phrases such as"
        " 'śmierć od P5' or 'twoja śmierć'. A player killed in the game 'ginie', never 'umiera' or 'zmarł'."
        "\n- Polish: kills are 'zabójstwa' or 'eliminacje', never 'ciosy' or 'uderzenia'."
    ),
    "nl": "\n- Dutch: address the player as 'je', and keep callout names in English.",
}

EXPLAIN_TOOLS = {
    "get_finding",
    "list_findings",
    "get_round_stats",
    "get_round_timeline",
    "get_player_state",
    "get_player_history",
    "get_match_totals",
    "search_knowledge",
}


# A Studio question belongs to one round: these tools see only that round (it is bound, not chosen)
ROUND_TOOLS = {"get_finding", "list_findings", "get_round_stats", "get_round_timeline", "get_player_state", "search_knowledge"}

# Knowledge cards searched by the app before an Ask run: live models often answer without calling
# search_knowledge. About 230 tokens a card; 4 in a round-bound Ask, whose round data is larger.
KNOWLEDGE_K = 5
KNOWLEDGE_K_ROUND = 4
KNOWLEDGE_HEADER = "Knowledge cards for the question (cite each piece of advice as [K..]):"
# Findings put in a Coach page question before the run: live Gemma answered without calling find_moments
ACROSS_K = 12
# Question words -> finding templates (each starts with its detector). Folded words; a key of four or
# more letters also matches longer words, as in aliases.py, whose Polish words reach these through expand.
_DEATHS = ("untraded_death", "dry_peek", "unused_utility", "repeated_death_zone", "opening_duel.lost")
_ECONOMY = ("economy_mismatch",)
FINDING_WORDS: dict[str, tuple[str, ...]] = {
    "flash": ("team_flash",),
    "trade": ("untraded_death", "good_plays.trade_kill"),
    "utility": ("unused_utility",),
    "grenade": ("unused_utility",),
    "peek": ("dry_peek",),
    **dict.fromkeys(("die", "died", "dying", "dead", "death", "smierc"), _DEATHS),
    "multi": ("good_plays.multi_kill",),
    "entry": ("good_plays.entry_kill", "opening_duel"),
    "opening": ("opening_duel", "good_plays.entry_kill"),
    "clutch": ("good_plays.clutch",),
    **dict.fromkeys(("move", "moving"), ("shot_while_moving",)),
    "rotat": ("late_rotation",),
    **dict.fromkeys(("eco", "econ", "buy", "save", "force"), _ECONOMY),
}
MISTAKE_WORDS = ("mistake", "error", "wrong", "bad", "worst", "weak", "blad", "bled", "zle", "slab")
GOOD_WORDS = ("good", "well", "best", "strong", "dobr", "najlep", "mocn")
# How-to answers that cite a card may be longer than match answers
HOWTO_SENTENCES = 8
# The whole answer to a question about the player's own play before they have an analysed match;
# the verifier lets it through uncited (``NO_NOTES_RE``), like "no notes on that"
ADD_MATCH_SENTENCE = {
    "en": "Add a match first, and the coach can answer about your own play.",
    "pl": "Najpierw dodaj mecz, a trener odpowie na pytania o twoją grę.",
    "nl": "Voeg eerst een wedstrijd toe, dan kan de coach over je eigen spel antwoorden.",
}
# A how-to question ("how do I hold B?", "jak wejść na A?") asks how to play, not about the open round.
# shortcut: word cues in English and Polish (folded); upgrade to a model call if real questions slip through.
HOWTO_CUE_RE = re.compile(
    r"\b(how (do|to|should|can|much|many)|what (should|do) (i|we) (do|buy|throw|use)|what (is|are|does)\b|"
    r"where (do|should) (i|we)|when (do|should) (i|we)|which|"
    r"jak|co (robic|kupic|kupowac|rzucic|rzucac)|gdzie|kiedy|ile|czym jest|co to|ktor[yae])\b"
)
MATCH_REF_RE = re.compile(
    r"\b(this|that|here|there|did|was|were|have|wrong|mistake|moment|clip|situation|played|round \d+|f\d+|"
    r"tej|tym|tutaj|tu|wtedy|tamtej|zle|blad|bledy|moment|klip|rundzie \d+|t[ea] runde|rozegrac|sytuacj\w*|"
    r"zginal\w*|zginel\w*|zrobil\w*|mogl\w*|powinien\w* byl\w*|przegral\w*)\b"
)


def is_howto(question: str) -> bool:
    q = fold(question)
    return bool(HOWTO_CUE_RE.search(q)) and not MATCH_REF_RE.search(q)


def run_sync(coro: Awaitable[T]) -> T:
    """Run a job from sync code (worker threads, sync FastAPI routes)."""
    return asyncio.run(coro)  # type: ignore[arg-type]


@dataclass
class SelectionOutcome:
    moments: list[SelectedMoment]
    source: str  # agent | ranker
    errors: list[str] = field(default_factory=list)
    # agent | repaired (the coach's picks fitted to the clip rules in code) | rules (its picks broke them,
    # so the ranker's stay) | unavailable (no answer from the model)
    reason: str = ""


@dataclass
class AskOutcome:
    answer: str
    citations: list[str]
    source: str  # agent | template
    errors: list[str] = field(default_factory=list)


class CoachJobs:
    def __init__(
        self,
        repo: Any,
        llm: LLM | None = None,
        tools_factory: Callable[[], Any] | None = None,
        traces: TraceWriter | None = None,
        max_steps: int | None = None,
    ) -> None:
        self.repo = repo
        self.llm = llm or LLMClient()
        self.tools_factory = tools_factory or default_tools_factory
        self.traces = traces if traces is not None else TraceWriter(settings.resolved_traces_dir())
        self.max_steps = max_steps or settings.coach_max_steps

    @asynccontextmanager
    async def _agent(self) -> AsyncIterator[CoachAgent]:
        async with self.tools_factory() as tools:
            yield CoachAgent(self.llm, tools, max_steps=self.max_steps)

    def _trace(self, record: dict[str, Any]) -> None:
        run_info = {"policyVersion": policy_description(settings.analysis_profile)["version"], "gitSha": git_sha()}
        try:
            self.traces.write({**record, **run_info})
        except OSError:
            logger.exception("Could not write coach trace")

    # --- helpers -------------------------------------------------------------

    def _player_name(self, match_id: str, player_id: str) -> str:
        record = self.repo.get(match_id) or {}
        for p in (record.get("match") or {}).get("players") or []:
            if p["id"] == player_id:
                return p["name"]
        return player_id

    def _map(self, match_id: str) -> str:
        record = self.repo.get(match_id) or {}
        match = record.get("match") or {}
        return match.get("mapName") or match.get("map") or "unknown map"

    def _round_durations(self, match_id: str) -> dict[int, float]:
        record = self.repo.get(match_id) or {}
        return {int(r["number"]): float(r.get("durationSec") or 0) for r in record.get("rounds") or []}

    def _sampling(self, thinking: bool) -> dict[str, Any] | None:
        """The sampling values the client sends (None for a scripted test model)."""
        values = getattr(self.llm, "sampling_values", None)
        return {"profile": self.llm.sampling, **values(thinking)} if values else None  # type: ignore[attr-defined]

    def _verify_context(
        self, match_id: str, player_id: str, extra: set[float] | None = None, round_no: int | None = None
    ) -> VerifyContext:
        a = self.repo.analysis
        return VerifyContext.build(
            a.findings(match_id, player_id, round_no=round_no),
            a.round_stats(match_id, player_id),
            a.moments(match_id, player_id),
            self._round_durations(match_id),
            extra,
        )

    # --- T25 moment selection ----------------------------------------------------

    async def select_moments(self, match_id: str, player_id: str) -> SelectionOutcome:
        a = self.repo.analysis
        findings = a.findings(match_id, player_id)
        prompt = load_prompt("select_moments")
        # Scarce findings allow fewer moments; the ranker's count is what fits the rules
        need = max(1, min(MIN_MOMENTS, len(rank_moments(findings))))
        system = prompt.render(min_moments=need, max_moments=max(need, TARGET), min_each=MIN_EACH)
        user = self._selection_table(match_id, player_id, findings)
        messages: list[dict[str, Any]] = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        schema = {
            "type": "object",
            "properties": {
                "moments": {
                    "type": "array",
                    "items": MomentPick.model_json_schema(),
                    "minItems": 1,
                    "maxItems": TARGET,
                }
            },
            "required": ["moments"],
        }
        record: dict[str, Any] = {
            "job": "select_moments",
            "matchId": match_id,
            "playerId": player_id,
            "model": getattr(self.llm, "model", "unknown"),
            "promptVersion": prompt.version,
            "promptHash": hashlib.sha256(system.encode("utf-8")).hexdigest()[:12],
            "thinking": SELECT_THINKING,
            "thinkingBudget": SELECT_THINKING_BUDGET,
            "sampling": self._sampling(SELECT_THINKING),
            "tools": ["select_moments"],
            "candidates": user.count("\nF"),
            "candidateIds": re.findall(r"^(F\d+) \|", user, re.M),
            "attempts": [],
        }
        errors: list[str] = []
        reason = "rules"
        try:
            async with self.tools_factory() as tools:
                record["toolsBackend"] = tools.kind

                async def store(moments: list[Any]) -> list[str]:
                    stored = json.loads(await tools.call(
                        "select_moments", {"match_id": match_id, "player_id": player_id, "moments": moments}
                    ))
                    return stored.get("errors") or ([stored["error"]] if "error" in stored else [])

                for attempt in range(2):
                    result = await asyncio.to_thread(
                        lambda: self.llm.chat(
                            messages,
                            response_format=json_schema_format("moments", schema),
                            thinking=SELECT_THINKING,
                            thinking_budget=SELECT_THINKING_BUDGET,
                        )
                    )
                    messages.append(result.assistant_message())
                    picks = parse_json_object(result.content)
                    fix = None
                    if picks is None or not isinstance(picks.get("moments"), list):
                        errors = ["Answer with a JSON object {\"moments\": [...]}."]
                    else:
                        errors = await store(picks["moments"])
                        # A near miss (each pick valid, only the clip rules between them broken) is fixed in code
                        fix = repair_moments(picks["moments"], findings) if errors else None
                    tried: dict[str, Any] = {
                        "output": result.content, "reasoningChars": len(result.reasoning or ""), "errors": errors,
                        "latencyS": round(result.latency_s, 3), "usage": result.usage,
                    }
                    record["attempts"].append(tried)
                    if fix is not None:
                        tried["repaired"], tried["repairErrors"] = fix[1], await store(fix[0])
                        errors = errors if tried["repairErrors"] else []
                    if not errors:
                        moments = a.moments(match_id, player_id)
                        repaired = tried.get("repaired")
                        record.update(source="agent", ok=True, **({"repaired": repaired} if repaired else {}))
                        self._trace(record)
                        return SelectionOutcome(moments, "agent", reason="repaired" if repaired else "agent")
                    # Asking again costs another model run: only for output code cannot repair
                    if fix is not None:
                        break
                    if attempt == 0:
                        messages.append({"role": "user", "content": repair_message(errors, json_only=True)})
        except LLMError as exc:
            errors, reason = [str(exc)], "unavailable"
            logger.warning("Moment selection fell back to the ranker: %s", exc)
        record.update(source="ranker", ok=False, errors=errors)
        self._trace(record)
        return SelectionOutcome(a.moments(match_id, player_id), "ranker", errors, reason=reason)

    def _selection_table(self, match_id: str, player_id: str, findings: list[Finding]) -> str:
        good = sorted((f for f in findings if f.kind == "good"), key=lambda f: -f.severity)
        rest = sorted((f for f in findings if f.kind != "good"), key=lambda f: -f.severity)
        n_good = min(len(good), max(MIN_GOOD_CANDIDATES, MAX_CANDIDATES - len(rest)))
        chosen = good[:n_good] + rest[: MAX_CANDIDATES - n_good]
        chosen.sort(key=lambda f: (f.round, f.t))
        lines = [
            f"Match on {self._map(match_id)}. Coached player: {self._player_name(match_id, player_id)}.",
            f"Personal review focus: {self.repo.review_options(match_id).get('focus', 'overall')}. Prioritise this focus; do not invent findings or fill a quota.",
            f"{len(chosen)} of {len(findings)} findings (highest severity first, then kept in round order):",
            "",
            "id | kind | detector | round | t | zone | severity | summary",
        ]
        for f in chosen:
            lines.append(
                f"{f.id} | {f.kind} | {f.detector} | {f.round} | {f.t:.1f} | {f.zone or '-'} | {f.severity:.2f} | {f.summary}"
            )
        stats = self.repo.analysis.round_stats(match_id, player_id)
        if stats:
            lines += ["", "Rounds (round side result K/D damage):"]
            lines.append(
                ", ".join(
                    f"{s.round} {s.side.value if s.side else '?'} {'W' if s.won else 'L' if s.won is False else '-'} "
                    f"{s.kills}/{s.deaths} {s.damage}"
                    for s in stats
                )
            )
        return "\n".join(lines)

    # --- T26 explanations ------------------------------------------------------

    async def explain(
        self, match_id: str, player_id: str, target: str, lang: str, *, store: bool = True
    ) -> MomentExplanation:
        """Analysis text for a moment ("m3"), any round ("r12") or a bookmarked window ("w5:12.0-24.0")."""
        a = self.repo.analysis
        all_findings = a.findings(match_id, player_id)
        by_id = {f.id: f for f in all_findings}
        if target.startswith("m"):
            moment = next((m for m in a.moments(match_id, player_id) if m.id == target), None)
            if moment is None:
                raise KeyError(target)
            findings = [by_id[i] for i in moment.finding_ids if i in by_id]
            round_no = moment.round
            focus = (
                f"Explain moment {moment.id}: round {moment.round}, {moment.t0:.1f}-{moment.t1:.1f} s "
                f"on the round clock, a {kind_text(moment.kind)}. Picked because: {moment.picked_because}"
            )
        elif target.startswith("w"):
            # A window the player bookmarked (doc 29 R08): "w5:12.0-24.0"
            round_no, t0, t1 = parse_window(target)
            findings = [f for f in all_findings if f.round == round_no and t0 <= f.t <= t1]
            focus = (
                f"Explain what the player did in round {round_no} between {t0:.1f} and {t1:.1f} s on the round "
                "clock. The player bookmarked this window, so say what went right or wrong in it."
            )
        else:
            round_no = int(target.lstrip("r"))
            findings = [f for f in all_findings if f.round == round_no]
            focus = f"Explain round {round_no} for the player: the most useful mistake or good play in it."
        prompt = load_prompt("explain_moment")
        record: dict[str, Any] = {
            "job": "explain",
            "matchId": match_id,
            "playerId": player_id,
            "target": target,
            "lang": lang,
        }

        if not findings or not self.llm_enabled():
            text = fallback_text(findings, lang)
            expl = MomentExplanation(
                target=target, lang=lang, text=text, citations=citations_in(text),
                finding_ids=[f.id for f in findings], source="template",
                verifier_errors=[] if findings else [f"No findings in this {'window' if target.startswith('w') else 'round'}."],
            )
            if store:
                a.save_explanation(match_id, player_id, expl)
            return expl

        system = prompt.render(
            language=LANGUAGE_NAMES[lang], sentences="2 to 4", language_notes=LANGUAGE_NOTES[lang]
        )
        user = "\n".join(
            [
                self._context_line(match_id, player_id, round_no),
                focus,
                "",
                "Findings (evidence holds the numbers you may quote):",
                *(_finding_json(f) for f in findings),
                "",
                f"Write the explanation in {LANGUAGE_NAMES[lang]}.",
            ]
        )
        ctx = self._verify_context(match_id, player_id)
        examples = await example_context(match_id, self._map(match_id), findings, lang, record)
        if examples:
            system += EXAMPLE_RULE
            user += "\n\n" + examples
        outcome = await self._answer(
            job="explain",
            prompt_version=prompt.version,
            system=system,
            user=user,
            bound={"match_id": match_id, "player_id": player_id},
            ctx=ctx,
            lang=lang,
            max_sentences=4,
            require_citation=True,
            fallback=lambda: fallback_text(findings, lang),
            record=record,
            cite_candidates=[f.id for f in findings],
        )
        expl = MomentExplanation(
            target=target,
            lang=lang,
            text=outcome.answer,
            citations=outcome.citations,
            finding_ids=[c for c in outcome.citations if c.startswith("F")] or [f.id for f in findings],
            source=outcome.source,  # type: ignore[arg-type]
            verifier_errors=outcome.errors,
            model=getattr(self.llm, "model", None),
            prompt_version=prompt.version,
        )
        if store:
            a.save_explanation(match_id, player_id, expl)
        return expl

    async def explain_all_moments(self, match_id: str, player_id: str, lang: str) -> list[MomentExplanation]:
        return [
            await self.explain(match_id, player_id, m.id, lang)
            for m in self.repo.analysis.moments(match_id, player_id)
        ]

    # --- Review summary and wrap-up (design plan items 2 and 3) ----------------------

    async def review(
        self, match_id: str, player_id: str, part: ReviewPart, lang: str, *, store: bool = True
    ) -> MomentExplanation:
        """The overview's pattern summary ("summary") or the closing wrap-up ("wrapup")."""
        a = self.repo.analysis
        moments = a.moments(match_id, player_id)
        all_findings = a.findings(match_id, player_id)
        findings = review_findings(moments, all_findings)
        fallback = fallback_summary if part == "summary" else fallback_wrapup
        prompt = load_prompt("match_summary" if part == "summary" else "review_wrapup")
        sentences = "2 or 3" if part == "summary" else "3 to 5"
        max_sentences = 3 if part == "summary" else 5

        if not findings or not self.llm_enabled():
            text = fallback(moments, all_findings, lang)
            expl = MomentExplanation(
                target=part, lang=lang, text=text, citations=citations_in(text),
                finding_ids=[f.id for f in findings], source="template",
                verifier_errors=[] if findings else ["No moments to review."],
            )
            if store:
                a.save_explanation(match_id, player_id, expl)
            return expl

        moment_lines = [
            f"- {m.id}: round {m.round}, {kind_text(m.kind)}, findings {', '.join(m.finding_ids)}. {m.picked_because}"
            for m in moments
        ]
        user_lines = [
            self._context_line(match_id, player_id, None),
            f"The review has {len(moments)} moments:",
            *moment_lines,
            "",
            "Findings of those moments (evidence holds the numbers you may quote):",
            *(_finding_json(f) for f in findings),
        ]
        if part == "wrapup":
            drills = practice_drills(moments, all_findings)
            if drills:
                user_lines += ["", "Mistake types to give a drill for: " + ", ".join(d.detector for d in drills) + "."]
        user_lines += ["", f"Write it in {LANGUAGE_NAMES[lang]}."]
        record: dict[str, Any] = {"job": part, "matchId": match_id, "playerId": player_id, "lang": lang}
        outcome = await self._answer(
            job=part,
            prompt_version=prompt.version,
            system=prompt.render(
                language=LANGUAGE_NAMES[lang], sentences=sentences, language_notes=LANGUAGE_NOTES[lang]
            ),
            user="\n".join(user_lines),
            bound={"match_id": match_id, "player_id": player_id},
            ctx=self._verify_context(match_id, player_id, review_numbers(moments, all_findings)),
            lang=lang,
            max_sentences=max_sentences,
            require_citation=True,
            fallback=lambda: fallback(moments, all_findings, lang),
            record=record,
            cite_candidates=[f.id for f in findings],
        )
        expl = MomentExplanation(
            target=part,
            lang=lang,
            text=outcome.answer,
            citations=outcome.citations,
            finding_ids=[c for c in outcome.citations if c.startswith("F")] or [f.id for f in findings],
            source=outcome.source,  # type: ignore[arg-type]
            verifier_errors=outcome.errors,
            model=getattr(self.llm, "model", None),
            prompt_version=prompt.version,
        )
        if store:
            a.save_explanation(match_id, player_id, expl)
        return expl

    # --- T27 Ask ------------------------------------------------------------------

    async def ask(
        self, match_id: str, player_id: str, req: AskRequest, on_step: StepCallback | None = None
    ) -> AskOutcome:
        a = self.repo.analysis
        prompt = load_prompt("answer_question")
        moment = None
        if req.moment_id:
            moment = next((m for m in a.moments(match_id, player_id) if m.id == req.moment_id), None)
        round_no = req.round or (moment.round if moment else None)
        if is_howto(req.question):
            # Live Gemma refused how-to questions when a round was open ("this round only"); answer them unbound
            moment, round_no = None, None
        all_findings = a.findings(match_id, player_id)
        in_view = (
            [f for f in all_findings if f.id in moment.finding_ids]
            if moment
            else [f for f in all_findings if round_no is not None and f.round == round_no]
        )
        extra = {float(n) for n in re.findall(r"\d+(?:\.\d+)?", req.question)}
        if round_no is not None:
            extra.add(float(round_no))
        if req.t is not None:
            extra.update({round(req.t, 1), float(round(req.t))})
        record: dict[str, Any] = {
            "job": "ask",
            "matchId": match_id,
            "playerId": player_id,
            "lang": req.language,
            "question": req.question,
            "round": round_no,
            "momentId": req.moment_id,
        }

        def fallback() -> str:
            if in_view:
                return fallback_text(in_view, req.language, limit=2)
            return {
                "en": "The coach model is not available, and there is no finding in view to answer from.",
                "pl": "Model trenera jest niedostępny i nie ma tu ustalenia, na którym można oprzeć odpowiedź.",
                "nl": "Het coachmodel is niet beschikbaar en er is hier geen bevinding om op te antwoorden.",
            }[req.language]

        if not self.llm_enabled():
            text = fallback()
            return AskOutcome(text, citations_in(text), "template", ["Coach model disabled."])

        context = self._context_line(match_id, player_id, round_no, t=req.t, moment=moment, view=req.view)
        lines = [context]
        if in_view:
            lines += ["Findings in view (evidence holds the numbers you may quote):", *(_finding_json(f) for f in in_view)]
        mentioned = set(re.findall(r"\bF\d+\b", req.question.upper()))
        explicit = [f for f in all_findings if f.id in mentioned and round_no in (None, f.round)]
        relevant = explicit or in_view
        if req.t is not None and not explicit:
            relevant = sorted(relevant, key=lambda f: abs(f.t - req.t))
        examples = await example_context(match_id, self._map(match_id), relevant, req.language, record)
        if examples:
            lines.append(examples)
        bound: dict[str, Any] = {"match_id": match_id, "player_id": player_id}
        if round_no is not None:
            bound["round"] = round_no
            lines.append(f"Answer about round {round_no} only; your tools can only see this round.")
            lines += _round_data(match_id, player_id, round_no, relevant[0].t if relevant else req.t)
        # The question's own wording wins over the round's side: a T-side player may ask how to hold a site
        side = None if infer_side(req.question) else next(
            (s.side.value for s in a.round_stats(match_id, player_id) if s.round == round_no and s.side), None
        )
        # A map the question names wins over the match's map ("how do I hold B on Anubis" from an Ancient match)
        map_name = infer_map(req.question) or infer_map(self._map(match_id))
        lines += _knowledge_cards(req.question, map_name, side, KNOWLEDGE_K_ROUND if round_no is not None else KNOWLEDGE_K)
        lines += ["", f"Question: {req.question}", f"Answer in {LANGUAGE_NAMES[req.language]}."]
        system = prompt.render(language=LANGUAGE_NAMES[req.language], language_notes=LANGUAGE_NOTES[req.language])
        return await self._answer(
            job="ask",
            prompt_version=prompt.version,
            system=system + EXAMPLE_RULE if examples else system,
            user="\n".join(lines),
            bound=bound,
            allow_tools=ROUND_TOOLS if round_no is not None else None,
            # A round-bound answer may cite only that round's findings
            ctx=self._verify_context(match_id, player_id, extra, round_no),
            lang=req.language,
            max_sentences=5,
            howto_sentences=HOWTO_SENTENCES,
            require_citation=False,
            fallback=fallback,
            record=record,
            on_step=on_step,
            cite_candidates=[f.id for f in in_view],
        )

    async def ask_across(
        self, player_id: str | None, req: CoachAskRequest, on_step: StepCallback | None = None
    ) -> AskOutcome:
        """Coach page question over every analysed match of the player (doc 29 R05).

        Findings are cited as [M2:F3]: the match ref from ``list_matches`` and the
        finding id in that match, so the verifier checks them like single-match ones.
        With no player (no analysed match yet) only the knowledge cards and search_knowledge are there."""
        prompt = load_prompt("answer_across")
        across = cross_match_findings(player_id) if player_id else []
        found = [f for _ref, _record, f in across]
        ctx = VerifyContext.build(found, extra_numbers={float(n) for n in re.findall(r"\d+(?:\.\d+)?", req.question)})
        ctx.match_refs = set(player_match_refs(player_id)) if player_id else set()
        record: dict[str, Any] = {"job": "ask_across", "playerId": player_id, "lang": req.language, "question": req.question}

        def fallback() -> str:
            recent = sorted((f for f in found if f.kind in ("mistake", "good")), key=lambda f: -f.severity)[:2]
            if recent:
                return fallback_text(recent, req.language, limit=2)
            return {
                "en": "The coach model is not available, and there are no findings across your matches yet.",
                "pl": "Model trenera jest niedostępny, a w twoich meczach nie ma jeszcze ustaleń.",
                "nl": "Het coachmodel is niet beschikbaar en er zijn nog geen bevindingen in je wedstrijden.",
            }[req.language]

        if not self.llm_enabled():
            text = fallback()
            return AskOutcome(text, citations_in(text), "template", ["Coach model disabled."])

        lines = [
            f"Coached player: {player_id}. Their matches, history and the findings most relevant to the question follow."
            if player_id
            else "This player has no analysed matches yet, so there are no findings and no match tools. "
            "Answer a how-to question from the knowledge cards. If the question is about their own play or matches, "
            f'answer with this one sentence only: "{ADD_MATCH_SENTENCE[req.language]}"',
            *(_match_evidence(player_id, req.question, across, ctx.summary_numbers) if player_id else []),
            # No current match: the map comes from the question's wording, the side from its words
            *_knowledge_cards(req.question, None, None, KNOWLEDGE_K),
            "",
            f"Question: {req.question}",
            f"Answer in {LANGUAGE_NAMES[req.language]}.",
        ]
        return await self._answer(
            job="ask_across",
            prompt_version=prompt.version,
            system=prompt.render(language=LANGUAGE_NAMES[req.language], language_notes=LANGUAGE_NOTES[req.language]),
            user="\n".join(lines),
            bound={"player_id": player_id, "match_id": None},  # no current match: hide the argument
            ctx=ctx,
            lang=req.language,
            max_sentences=4,
            howto_sentences=HOWTO_SENTENCES,
            require_citation=False,
            fallback=fallback,
            record=record,
            on_step=on_step,
            allow_tools=ACROSS_TOOLS if player_id else {"search_knowledge"},
        )

    async def practice_plan(self, player_id: str, lang: str) -> PracticePlan:
        """Coach page Plan (doc 29 R09): code picks the items, the model writes the note on top."""
        from app.coach.plan import fallback_plan_text, plan_items, plan_numbers
        from app.coach.tools import player_match_refs
        from app.repositories.extras import extras

        items = plan_items(player_id, extras().ticks(player_id))
        refs = player_match_refs(player_id)
        found = [f for _ref, _record, f in cross_match_findings(player_id)]
        ctx = VerifyContext.build(found)
        ctx.summary_numbers.update(plan_numbers(items))
        ctx.knowledge.update({i.drill_id: i.drill_text or "" for i in items if i.drill_id})
        prompt = load_prompt("practice_plan")
        record: dict[str, Any] = {"job": "practice_plan", "playerId": player_id, "lang": lang}

        def fallback() -> str:
            return fallback_plan_text(items, lang)

        if not items or not self.llm_enabled():
            text, citations, source = fallback(), None, "template"
        else:
            lines = [
                f"Coached player: {player_id}, {len(refs)} analysed matches.",
                "What to practise, most widespread first (code picked these; keep this order):",
            ]
            for i in items:
                trend = (
                    f" Per 10 rounds: {i.per10_recent} in the last 3 matches, {i.per10_before} before."
                    if i.per10_recent is not None
                    else ""
                )
                lines.append(
                    f"- {i.detector}: in {i.matches_with} of {i.matches_total} matches.{trend}"
                    + (f" Example finding [{i.example}]." if i.example else "")
                    + (f" Drill [{i.drill_id}] {i.drill_title}: {i.drill_text}" if i.drill_id else "")
                )
            lines += ["", f"Write it in {LANGUAGE_NAMES[lang]}."]
            outcome = await self._answer(
                job="practice_plan",
                prompt_version=prompt.version,
                system=prompt.render(language=LANGUAGE_NAMES[lang], language_notes=LANGUAGE_NOTES[lang]),
                user="\n".join(lines),
                bound={"player_id": player_id, "match_id": None},
                ctx=ctx,
                lang=lang,
                max_sentences=4,
                require_citation=True,
                fallback=fallback,
                record=record,
                cite_candidates=[i.example for i in items if i.example],
                allow_tools=ACROSS_TOOLS,
            )
            text, citations, source = outcome.answer, outcome.citations, outcome.source
        citations = citations if citations is not None else citations_in(text)
        cited = {c.split(":", 1)[0] for c in citations if ":F" in c} | {
            i.example.split(":", 1)[0] for i in items if i.example
        }
        return PracticePlan(
            player_id=player_id,
            lang=lang,  # type: ignore[arg-type]
            text=text,
            citations=citations,
            source=source,  # type: ignore[arg-type]
            matches={r: refs[r] for r in sorted(cited) if r in refs},
            items=items,
            created_at=datetime.now(UTC).isoformat(),
        )

    # --- shared: tool loop → verify → one repair → fallback ----------------------------

    async def _answer(
        self,
        *,
        job: str,
        prompt_version: str,
        system: str,
        user: str,
        bound: dict[str, Any],
        ctx: VerifyContext,
        lang: str,
        max_sentences: int,
        require_citation: bool,
        fallback: Callable[[], str],
        record: dict[str, Any],
        on_step: StepCallback | None = None,
        cite_candidates: list[str] | None = None,
        allow_tools: set[str] | None = None,
        howto_sentences: int | None = None,
    ) -> AskOutcome:
        cite_candidates = cite_candidates or []
        allow_tools = allow_tools or EXPLAIN_TOOLS
        # Kept even when no run finished, so every trace says what the job ran with
        record = {**record, "model": getattr(self.llm, "model", "unknown"), "promptVersion": prompt_version,
                  "tools": sorted(allow_tools), "sampling": self._sampling(False)}
        messages: list[dict[str, Any]] = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        runs: list[AgentRun] = []
        errors: list[str] = []
        try:
            async with self._agent() as agent:
                for attempt in range(2):
                    run = await agent.run(
                        job=job,
                        prompt_version=prompt_version,
                        messages=messages,
                        bound=bound,
                        thinking=False,
                        allow_tools=allow_tools,
                        max_steps=None if attempt == 0 else 2,
                        on_step=on_step,
                    )
                    runs.append(run)
                    # Passages the model looked up, or the app put in the question, may be cited as [K..]
                    ctx.knowledge.update(knowledge_in(run.messages))
                    # History counts (owner decision, 26 Sep) and match totals may be quoted
                    ctx.summary_numbers.update(summary_numbers_in(run.messages))
                    text = autocite(run.text, ctx, cite_candidates)
                    if job == "ask_across":
                        text = drop_bare_match_refs(text)
                    howto = howto_sentences and any(c.startswith("K") for c in citations_in(text))
                    check = verify_text(
                        text, ctx, lang, require_citation=require_citation,
                        max_sentences=howto_sentences if howto else max_sentences,
                    )
                    errors = check.errors
                    if check.ok:
                        # autocite also normalises whitespace, so compare citations, not text
                        added = len(CITATION_RE.findall(text)) > len(CITATION_RE.findall(run.text))
                        verdict = {"ok": True, "errors": [], "autocited": added}
                        self._trace({**record, **_runs_record(runs), "verifier": verdict, "source": "agent"})
                        return AskOutcome(text, check.citations, "agent")
                    messages = run.messages + [{"role": "user", "content": repair_message(errors)}]
        except LLMError as exc:
            errors = [str(exc)]
            logger.warning("%s fell back to templates: %s", job, exc)
        except Exception as exc:  # an odd model reply must still end in the fallback and a trace
            errors = [f"{type(exc).__name__}: {exc}"]
            logger.exception("%s failed; fell back to templates", job)
        text = fallback()
        self._trace({**record, **_runs_record(runs), "verifier": {"ok": False, "errors": errors}, "source": "template", "fallback": text})
        return AskOutcome(text, citations_in(text), "template", errors)

    def _context_line(
        self,
        match_id: str,
        player_id: str,
        round_no: int | None,
        *,
        t: float | None = None,
        moment: SelectedMoment | None = None,
        view: Any = None,
    ) -> str:
        parts = [f"Match on {self._map(match_id)}.", f"Coached player: {self._player_name(match_id, player_id)}."]
        parts.append(f"Personal review focus: {self.repo.review_options(match_id).get('focus', 'overall')}.")
        if round_no is not None:
            parts.append(f"Round {round_no}" + (f" at [t:{t:.1f}]." if t is not None else "."))
        if moment is not None:
            parts.append(f"Moment {moment.id} with findings {', '.join(moment.finding_ids)}.")
        if view is not None:
            parts.append(f"View: {getattr(view, 'value', view)}.")
        return " ".join(parts)

    def llm_enabled(self) -> bool:
        return settings.llm_enabled or not isinstance(self.llm, LLMClient)


# --- module helpers --------------------------------------------------------------


def default_tools_factory() -> Any:
    if settings.coach_tools == "inprocess":
        return InProcessTools()
    return MCPTools.from_settings(settings.mcp_url, settings.mcp_command)


@functools.cache
def git_sha() -> str | None:
    """The checked-out commit, read once for the traces; None without git or a checkout."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=Path(__file__).parent, capture_output=True, text=True, timeout=5
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return (out.stdout.strip() or None) if out.returncode == 0 else None


def knowledge_in(messages: list[dict[str, Any]]) -> dict[str, str]:
    """``search_knowledge`` passages returned in a run, and the cards the app put in the question: id -> text."""
    found: dict[str, str] = {}
    for m in messages:
        if m.get("role") == "user" and KNOWLEDGE_HEADER in (m.get("content") or ""):
            for line in m["content"].splitlines():
                if line.startswith('{"id":"K'):
                    try:
                        card = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    found[card["id"]] = str(card.get("text") or "")
            continue
        if m.get("role") != "tool" or '"passages"' not in (m.get("content") or ""):
            continue
        try:
            body = json.loads(m["content"])
        except json.JSONDecodeError:
            continue
        for p in body.get("passages") or []:
            if isinstance(p, dict) and isinstance(p.get("id"), str):
                found[p["id"]] = str(p.get("text") or "")
    return found


def summary_numbers_in(messages: list[dict[str, Any]]) -> set[float]:
    """Numbers in ``get_player_history``, ``get_match_totals`` and ``list_matches`` results returned in a run."""
    found: set[float] = set()

    def walk(v: Any) -> None:
        if isinstance(v, bool):
            return
        if isinstance(v, int | float):
            found.add(float(v))
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)

    for m in messages:
        content = m.get("content") or ""
        if m.get("role") != "tool" or not any(k in content for k in ('"per10Rounds"', '"matchTotals"', '"playerMatches"')):
            continue
        try:
            walk(json.loads(content))
        except json.JSONDecodeError:
            continue
    return found


def repair_message(errors: list[str], *, json_only: bool = False) -> str:
    listed = "\n".join(f"- {e}" for e in errors[:10])
    tail = "Return the corrected JSON only." if json_only else "Rewrite the answer so it passes every check. Answer with the text only."
    return f"Your answer failed these checks:\n{listed}\n{tail}"


def parse_json_object(text: str) -> dict[str, Any] | None:
    """The first JSON object in the text (tolerates code fences and stray prose)."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start = text.find("{")
    while start >= 0:
        try:
            obj, _ = json.JSONDecoder().raw_decode(text[start:])
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
        start = text.find("{", start + 1)
    return None


def window_target(round_no: int, t0: float, t1: float) -> str:
    return f"w{round_no}:{t0:.1f}-{t1:.1f}"


def parse_window(target: str) -> tuple[int, float, float]:
    round_part, _, span = target[1:].partition(":")
    t0, _, t1 = span.partition("-")
    return int(round_part), float(t0), float(t1)


def _round_data(match_id: str, player_id: str, round_no: int, t: float | None) -> list[str]:
    """What a coach looks at before answering: the round's events, the player's numbers (money for eco
    context) and where everyone stood just before the moment. Live Qwen and Gemma runs answered Ask
    without calling a single tool, so the answer only restated the finding."""
    calls: list[tuple[str, str, dict[str, Any]]] = [
        ("Round timeline", "get_round_timeline", {"match_id": match_id, "round": round_no}),
        ("Your numbers this round", "get_round_stats", {"match_id": match_id, "player_id": player_id, "round": round_no}),
    ]
    if t is not None:
        # One second earlier, so the coached player is still alive in the sample.
        calls.append(("Everyone just before the moment", "get_player_state",
                      {"match_id": match_id, "round": round_no, "t": max(0.0, t - 1)}))
    # Plain labels: with tool names here the model cited "[get_round_timeline]".
    rows = [(label, TOOLS[name](**args)) for label, name, args in calls]
    rows = [f"{label}: {to_json(out)}" for label, out in rows if "error" not in out]
    return ["Round data (already looked up for you):", *rows] if rows else []


_BARE_REF = r"M\d+\b"
# (pattern, replacement), applied outside the citation brackets
BARE_REF_SUBS = (
    (re.compile(rf"\s*\({_BARE_REF}(?:\s*(?:,|and|i|oraz)\s*{_BARE_REF})*\)"), ""),  # "your Anubis match (M2)"
    (re.compile(rf"\s+(?:on|in|of|from)\s+(?:(?:the\s+)?match\s+)?{_BARE_REF}"), ""),  # "on M6", "of match M6"
    (re.compile(rf"\b(mecz\w*)\s+{_BARE_REF}"), r"\1"),  # "w meczu M2" keeps "w meczu"
    (re.compile(rf"\s+(?:na|w|z|ze)\s+{_BARE_REF}"), ""),  # "na M6"
)
# A source named in brackets as if it were a citation: "[history]", "[matches list]"
SOURCE_IN_BRACKETS_RE = re.compile(r"\s*\[(?:the\s+)?(?:history|historia|matches(?: list)?|lista mecz\w+|mecze)\]", re.I)
# "M7 [M7:F14]" or "match M7 [M7:F14]": the citation chip already names that match
OWN_REF_RE = re.compile(r"\b(?:[Mm]atch\s+)?(M\d+)\s*(?=\[[^\]]*?\b\1:F\d)")


def drop_bare_match_refs(text: str) -> str:
    """Live Gemma kept writing match numbers in the sentence ("in Ancient on M6") despite the prompt;
    they mean nothing to the player, so drop them outside the citation brackets. Any left over
    fail the verifier (``verify._match_claims``)."""
    text = SOURCE_IN_BRACKETS_RE.sub("", text)
    parts = re.split(r"(\[[^\]]*\])", text)
    for i in range(0, len(parts), 2):
        for rx, to in BARE_REF_SUBS:
            parts[i] = rx.sub(to, parts[i])
    return OWN_REF_RE.sub("", "".join(parts))


def _knowledge_cards(question: str, map_name: str | None, side: str | None, k: int) -> list[str]:
    """The knowledge cards for a question, searched before the model runs, one JSON line each
    (``knowledge_in`` reads them back, so they are citable and traced like tool results)."""
    cards = default_index().search(question, map_name=map_name, side=side, k=k)
    rows = [
        json.dumps({"id": p.id, "map": p.map, "side": p.side, "title": p.title, "text": shown_text(p.text)},
                   ensure_ascii=False, separators=(",", ":"))
        for p in cards
    ]
    return ["", KNOWLEDGE_HEADER, *rows] if rows else ["", "Knowledge cards for the question: none found."]


def _word_hits(words: list[str], keys: Any) -> list[str]:
    return [k for k in keys if any(w == k or (len(k) >= 4 and w.startswith(k)) for w in words)]


def select_across(
    question: str, across: list[tuple[str, dict[str, Any], Finding]], k: int = ACROSS_K
) -> tuple[list[tuple[str, dict[str, Any], Finding]], int]:
    """The findings a Coach page question is most likely about, and how many matched in all.

    A named map, mistake or good-play words and event words (``FINDING_WORDS``) narrow the list;
    then highest severity first, the newer match on ties. With no kind or event named, or nothing
    matching, the strongest mistakes and good plays share the list."""
    words = re.findall(r"\w+", fold(question))
    words += expand(words)
    map_key = _map_key(infer_map(question))
    templates = tuple(t for key in _word_hits(words, FINDING_WORDS) for t in FINDING_WORDS[key])
    kinds = {kind for kind, keys in (("mistake", MISTAKE_WORDS), ("good", GOOD_WORDS)) if _word_hits(words, keys)}
    pool = [
        (ref, record, f) for ref, record, f in across
        if (not map_key or _map_key((record.get("match") or {}).get("map")) == map_key)
        and (not kinds or f.kind in kinds)
        and (not templates or f.template.startswith(templates))
    ]
    if not pool:
        pool, kinds, templates = across, set(), ()
    ranked = sorted(pool, key=lambda x: (-x[2].severity, -int(x[0][1:])))
    if not kinds and not templates:
        lead = {x[2].id for kind in ("mistake", "good") for x in [y for y in ranked if y[2].kind == kind][: k // 2]}
        ranked = [x for x in ranked if x[2].id in lead] + [x for x in ranked if x[2].id not in lead]
    return ranked[:k], len(pool)


def _match_evidence(player_id: str, question: str, across: list[tuple[str, dict[str, Any], Finding]],
                    summary_numbers: set[float]) -> list[str]:
    """The player's matches, history and the findings most relevant to the question, looked up before the
    model runs, one JSON line each in the tools' own shapes. Their match and history numbers join
    ``summary_numbers`` as if the tools had returned them, so they may be quoted."""
    lines: list[str] = []
    # Plain labels, no tool names: Gemma cited "[get_player_history" as a source.
    for label, name in (("Your analysed matches, oldest first:", "list_matches"),
                        ("How often each detector fired: in all, per 10 rounds and per match, oldest first:",
                         "get_player_history")):
        out = TOOLS[name](player_id=player_id)
        if "error" not in out:
            lines += ["", label, to_json(out)]
            summary_numbers.update(summary_numbers_in([{"role": "tool", "content": to_json(out)}]))
    picked, total = select_across(question, across)
    if picked:
        lines += ["", f"Findings most relevant to the question, {len(picked)} of {total} that match "
                      "(the find_moments tool can fetch the others):"]
        lines += [to_json({**_finding_row(f), "match": ref, "map": (record.get("match") or {}).get("map"),
                           "evidence": f.evidence}) for ref, record, f in picked]
    return lines


def _finding_json(f: Finding) -> str:
    return json.dumps(
        {"id": f.id, "kind": f.kind, "detector": f.detector, "round": f.round, "t": round(f.t, 1),
         "zone": f.zone, "evidence": f.evidence, "summary": f.summary},
        ensure_ascii=False,
        separators=(",", ":"),
    )


def kind_text(kind: str) -> str:
    """How a prompt names a moment kind; a review moment must never read as a mistake."""
    return "moment worth a look, not a proven mistake" if kind == "review" else kind


def _runs_record(runs: list[AgentRun]) -> dict[str, Any]:
    if not runs:
        return {"runs": []}
    last = runs[-1]
    return {
        "model": last.model,
        "promptVersion": last.prompt_version,
        "toolsBackend": last.tools_backend,
        "repaired": len(runs) > 1,
        "latencyS": round(sum(r.latency_s for r in runs), 3),
        "runs": [run_record(r) for r in runs],
    }
