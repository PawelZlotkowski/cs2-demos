"""A user's own matches, history and share links (docs 27 and 30).

Response shapes of ``app/api/v1/matches.py``, ``me.py``, ``coach.py`` and ``sharing.py``, and the account's sessions; the web mirrors
them in ``apps/web/src/lib/contracts`` under the same names.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from app.models.contracts import (
    CamelModel,
    CoachLanguage,
    Finding,
    MomentExplanation,
    RoundStats,
    SelectedMoment,
)


class MatchTitle(CamelModel):
    """The match's own name after a rename; null when it was cleared."""

    id: str
    title: str | None


class ReviewProgressItem(CamelModel):
    """A moment the user has opened, and where its clip was left."""

    moment_id: str = Field(alias="momentId")
    seen_at: str = Field(alias="seenAt")
    last_t: float | None = Field(alias="lastT")


class CitedFinding(CamelModel):
    """A finding an across-match answer cites: its match's map, the round, and when the match was added."""

    map: str | None
    round: int
    when: str


class AskHistoryItem(CamelModel):
    """A saved Ask question with its verified answer."""

    id: int
    user_id: str = Field(alias="userId")
    match_id: str | None = Field(alias="matchId")
    player_id: str = Field(alias="playerId")
    question: str
    answer: str | None
    citations: list[str]
    source: str | None
    lang: str | None
    created_at: str = Field(alias="createdAt")
    evidence_version: str | None = Field(alias="evidenceVersion")
    round: int | None  # null for answers saved before per-round threads
    # Coach page rows only: cited match refs ("M2") to match ids, and each cited finding ("M2:F3").
    # Absent, not null, on other rows: the routes use response_model_exclude_unset
    matches: dict[str, str] | None = None
    cited_findings: dict[str, CitedFinding] | None = Field(None, alias="citedFindings")


class MyAskItem(AskHistoryItem):
    """A History tab row; ``current`` says whether its citations still point at the same findings."""

    current: bool
    # Asked inside a match only: whether that match is still there, and its map
    match_exists: bool | None = Field(None, alias="matchExists")
    map: str | None = None


class FeedbackItem(CamelModel):
    """The user's verdict on one explanation or answer."""

    id: int
    user_id: str = Field(alias="userId")
    match_id: str = Field(alias="matchId")
    target: str
    kind: Literal["explanation", "answer"]
    verdict: Literal["useful", "not_right"]
    note: str | None
    created_at: str = Field(alias="createdAt")


class MyPlayer(CamelModel):
    """The player the account is coached as, and its linked SteamID."""

    player_id: str | None = Field(alias="playerId")
    steam_id: str | None = Field(alias="steamId")


class ReviewVersionRow(CamelModel):
    """An earlier review of the match, kept when it was re-run."""

    id: str  # "v3"
    model: str
    created_at: str = Field(alias="createdAt")
    moments: list[SelectedMoment]
    explanations: list[MomentExplanation]


class ReviewVersion(ReviewVersionRow):
    """One earlier review, with the player it was for."""

    player_id: str = Field(alias="playerId")


class ShareState(CamelModel):
    """Whether share links are on, and whether this match has a live one."""

    enabled: bool
    active: bool


class ShareLink(CamelModel):
    """A new share link; the token is shown once and replaces the match's earlier link."""

    token: str
    path: str


class SharedMoment(CamelModel):
    """A coach moment on a shared review, with its clip under the share link once recorded."""

    id: str
    round: int
    t0: float
    t1: float
    kind: Literal["mistake", "good", "review"]
    picked_because: str = Field(alias="pickedBecause")
    finding_ids: list[str] = Field(alias="findingIds")
    source: Literal["ranker", "agent"]
    clip: str | None
    # Only with a ready clip; absent otherwise (response_model_exclude_unset)
    clip_t0: float | None = Field(None, alias="clipT0")
    clip_t1: float | None = Field(None, alias="clipT1")


class SharedReview(CamelModel):
    """A read-only review behind a share link: names only, every SteamID swapped for a per-match alias ("p3")."""

    map: str | None
    score: str | None
    rounds: int | None
    player_id: str = Field(alias="playerId")
    player_name: str | None = Field(alias="playerName")
    lang: CoachLanguage
    moments: list[SharedMoment]
    findings: list[Finding]
    round_stats: list[RoundStats] = Field(alias="roundStats")
    explanations: dict[str, str]  # target ("m3", "summary", "wrapup") -> text


class SessionRow(CamelModel):
    """One signed-in browser or device of the account."""

    id: str
    user_id: str = Field(alias="userId")
    created_at: str = Field(alias="createdAt")
    last_seen_at: str = Field(alias="lastSeenAt")
    expires_at: str = Field(alias="expiresAt")
    user_agent: str | None = Field(alias="userAgent")
    ip: str | None
    current: bool
