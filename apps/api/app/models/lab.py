"""Response shapes of the Lab (doc 29: R07, R11) and the few system and knowledge reads.

The web mirrors them in ``apps/web/src/lib/contracts`` under the same names.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from app.models.contracts import CamelModel, MomentPicks


class LabBookmark(CamelModel):
    """A note a player left in the Studio, for moment-selection evaluation."""

    match_id: str = Field(alias="matchId")
    round: int
    t: float
    note: str


class LabelScoreRow(CamelModel):
    """One detector's verdict counts; precision and recall are null without enough verdicts."""

    correct: int
    wrong: int
    missed: int
    unsure: int
    precision: float | None
    recall: float | None


class DetectorAgreement(CamelModel):
    n: int
    agree: int


class LabelAgreement(CamelModel):
    """How often two labellers gave the same verdict on the same finding."""

    a: str
    b: str
    shared_findings: int = Field(alias="sharedFindings")
    raw_agreement: float | None = Field(alias="rawAgreement")
    kappa: float | None
    per_detector: dict[str, DetectorAgreement] = Field(alias="perDetector")


class LabelsSummary(CamelModel):
    """Rounds labelled per labeller; the scores need ``eval/label_tool.py`` and are absent without it."""

    labellers: dict[str, int]
    rounds: int
    tool: bool
    score: dict[str, LabelScoreRow] | None = None  # detector -> counts over every label
    by_split: dict[str, dict[str, LabelScoreRow]] | None = Field(None, alias="bySplit")
    test_split_verdicts: int | None = Field(None, alias="testSplitVerdicts")
    agreement: LabelAgreement | None = None  # only when two different labellers are asked for


class PickScore(CamelModel):
    """The labeller's moment picks against the coach's: overlap@6 and NDCG@6."""

    human_picks: int = Field(alias="humanPicks")
    coach_picks: int = Field(alias="coachPicks")
    overlap: int
    overlap_at6: float | None = Field(alias="overlapAt6")
    ndcg_at6: float | None = Field(alias="ndcgAt6")
    coach_source: Literal["ranker", "agent"] | None = Field(alias="coachSource")


class MomentPicksResult(CamelModel):
    """The labeller's saved picks and their score; both null until the picks are saved (blind)."""

    picks: MomentPicks | None
    score: PickScore | None


class DatasetExport(CamelModel):
    """Where the fine-tuning files were written, and the examples in each split."""

    folder: str
    counts: dict[str, int]  # "train", "val", "test"


class Features(CamelModel):
    """Switches the web app needs before it draws the nav."""

    lab: bool
    auth: bool
    share_links: bool = Field(alias="shareLinks")
    study_mode: bool = Field(alias="studyMode")


class AnalysisPolicy(CamelModel):
    """The review policy in use: detector profile, its version and limits."""

    version: str
    changes: str
    profile: str
    detectors: list[str]
    interpretation: str
    execution: str
    replay_hz: int = Field(alias="replayHz")
    maximum_moments: int = Field(alias="maximumMoments")
    trade_radius_m: float = Field(alias="tradeRadiusM")
    trade_window_s: float = Field(alias="tradeWindowS")
    uncertain_signals: str = Field(alias="uncertainSignals")
    recording: str


class Health(CamelModel):
    status: Literal["ok"]


class KnowledgePassage(CamelModel):
    """One knowledge passage, for a [K..] citation in the Studio."""

    id: str  # "K7"
    title: str
    map: str  # "de_ancient", or "all"
    source: str
    text: str
