"""Response shapes of the admin panel's API (doc 30 §5), mirrored in apps/web/src/lib/contracts/."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field

from app.models.contracts import CamelModel, MatchStatus, Role, SystemStatus, UserOut

# --- audit log ---


class AuditItem(CamelModel):
    """One audit log row; names are looked up from user ids."""

    id: int
    at: str
    actor_id: str | None = Field(alias="actorId")
    actor_name: str | None = Field(alias="actorName")
    action: str
    target: str | None
    target_name: str | None = Field(alias="targetName")
    detail: dict[str, Any] | None
    ip: str | None


# --- storage ---


class StorageFolder(CamelModel):
    name: str
    path: str
    bytes: int


class DiskUsage(CamelModel):
    total: int
    free: int


class StorageInfo(CamelModel):
    """Folder sizes and free disk; ``disk`` is null when the data folder cannot be read."""

    folders: list[StorageFolder]
    disk: DiskUsage | None


class CleanupResult(CamelModel):
    freed_bytes: int = Field(alias="freedBytes")
    removed: dict[str, int]


class RestoreResult(CamelModel):
    """Files put back; the API must restart afterwards."""

    labels: int
    notes: int
    restart: bool


# --- overview ---


class AdminCounts(CamelModel):
    users: int
    matches: int
    reviewed: int
    failed: int
    processing: int
    gpu_waiting: int = Field(alias="gpuWaiting")
    gpu_running: int = Field(alias="gpuRunning")
    clips_failed: int = Field(alias="clipsFailed")


class AdminOverview(CamelModel):
    system: SystemStatus
    counts: AdminCounts
    storage: StorageInfo
    auth_enabled: bool = Field(alias="authEnabled")
    recent: list[AuditItem]


# --- users and invites ---


class AdminUser(UserOut):
    """A user with what they own: matches, bytes on disk, live sessions."""

    matches: int
    bytes: int
    sessions: int


class SignOutResult(CamelModel):
    ended: int


class ResetCode(CamelModel):
    """One-time code (24 hours) for the sign-in page."""

    code: str
    link: str


class Invite(CamelModel):
    """Only the last four characters of the code (``hint``) are kept."""

    id: str
    hint: str
    role: Role
    created_by: str | None = Field(alias="createdBy")
    created_at: str = Field(alias="createdAt")
    expires_at: str | None = Field(alias="expiresAt")
    used_by: str | None = Field(alias="usedBy")
    used_at: str | None = Field(alias="usedAt")
    revoked_at: str | None = Field(alias="revokedAt")
    used_by_name: str | None = Field(None, alias="usedByName")


class NewInvite(Invite):
    """A new invite with its code, shown once."""

    code: str


# --- matches ---


class AdminMatch(CamelModel):
    id: str
    title: str | None
    map: str | None
    score: str | None
    status: MatchStatus
    error: str | None
    owner_id: str = Field(alias="ownerId")
    owner_name: str = Field(alias="ownerName")
    player_id: str | None = Field(alias="playerId")
    player_name: str | None = Field(alias="playerName")
    model: str | None
    bytes: int
    created_at: str | None = Field(alias="createdAt")
    shared: bool


class MatchOwner(CamelModel):
    owner_id: str = Field(alias="ownerId")


class ReprocessResult(CamelModel):
    status: MatchStatus


# --- jobs ---


class GpuJob(CamelModel):
    """A coach job on the GPU queue; times are Unix seconds."""

    id: str
    kind: str
    match_id: str | None = Field(alias="matchId")
    player_id: str | None = Field(alias="playerId")
    user_id: str | None = Field(alias="userId")
    state: Literal["queued", "running", "done", "failed", "cancelled"]
    created_at: float = Field(alias="createdAt")
    started_at: float | None = Field(alias="startedAt")
    ended_at: float | None = Field(alias="endedAt")
    error: str | None


class GpuJobs(CamelModel):
    running: list[GpuJob]
    waiting: list[GpuJob]
    finished: list[GpuJob]


class PipelineJob(CamelModel):
    """A match still processing or failed; ``since`` is when its stage started (Unix seconds)."""

    match_id: str = Field(alias="matchId")
    status: MatchStatus
    error: str | None
    since: float | None


class ClipJob(CamelModel):
    id: str
    match_id: str = Field(alias="matchId")
    player_id: str = Field(alias="playerId")
    round: int
    t0: float
    t1: float
    status: str
    created_at: str = Field(alias="createdAt")
    error: str | None


class AdminJobs(CamelModel):
    gpu: GpuJobs
    pipeline: list[PipelineJob]
    clips: list[ClipJob]


# --- model and settings ---


class ModelStatsRow(CamelModel):
    model: str
    runs: int
    verified_rate: float | None = Field(alias="verifiedRate")
    avg_latency_s: float | None = Field(alias="avgLatencyS")
    tokens_per_second: float | None = Field(alias="tokensPerSecond")


class ModelStatsWindow(CamelModel):
    """Per model over the latest coach runs (``window`` traces)."""

    window: int
    models: list[ModelStatsRow]


class ModelStats(CamelModel):
    system: SystemStatus
    stats: ModelStatsWindow
    command: str
    sampling: str
    max_steps: int = Field(alias="maxSteps")


class RuntimeSetting(CamelModel):
    """A setting the admin can change while the API runs."""

    key: str
    env: str
    group: str
    label: str
    kind: Literal["bool", "number", "text"]
    choices: list[str] | None
    value: Any
    env_value: Any = Field(alias="envValue")
    source: Literal["env", "admin"]
    updated_at: str | None = Field(alias="updatedAt")


class RestartSetting(CamelModel):
    """A setting that needs .env and a restart; secrets show only as ``"set"`` or null."""

    key: str
    env: str
    value: Any


class AdminSettings(CamelModel):
    runtime: list[RuntimeSetting]
    restart: list[RestartSetting]


class SettingValue(CamelModel):
    key: str
    value: Any


# --- knowledge, study ---


class KnowledgeNote(CamelModel):
    map: str
    index: str
    title: str
    text: str


class KnowledgeFlag(CamelModel):
    id: int
    passage_id: str = Field(alias="passageId")
    note: str
    created_at: str = Field(alias="createdAt")
    title: str | None


class KnowledgeAdmin(CamelModel):
    notes: list[KnowledgeNote]
    flags: list[KnowledgeFlag]
    passages: int


class RebuildResult(CamelModel):
    passages: int


class StudyParticipant(CamelModel):
    participant: str
    user_id: str = Field(alias="userId")
    name: str
    role: Role
    consented: bool
    matches: int
    reviewed: int
    feedback: int
    useful: int
    asks: int


class StudySummary(CamelModel):
    study_mode: bool = Field(alias="studyMode")
    participants: list[StudyParticipant]


# --- security ---


class AdminSession(CamelModel):
    """A live session of any user; the token itself is never stored."""

    id: str
    user_id: str = Field(alias="userId")
    created_at: str = Field(alias="createdAt")
    last_seen_at: str = Field(alias="lastSeenAt")
    expires_at: str = Field(alias="expiresAt")
    user_agent: str | None = Field(alias="userAgent")
    ip: str | None
    user_name: str | None = Field(alias="userName")


class FailedLogin(CamelModel):
    username: str
    at: str
    ip: str | None


class ApiToken(CamelModel):
    """An API token's row; only its hash is stored."""

    id: str
    name: str
    scope: Literal["read", "write"]
    user_id: str = Field(alias="userId")
    created_at: str = Field(alias="createdAt")
    last_used_at: str | None = Field(alias="lastUsedAt")
    revoked_at: str | None = Field(alias="revokedAt")
    user_name: str | None = Field(None, alias="userName")


class NewApiToken(ApiToken):
    """A new token with its secret, shown once."""

    token: str


class SecurityInfo(CamelModel):
    sessions: list[AdminSession]
    failed_logins: list[FailedLogin] = Field(alias="failedLogins")
    tokens: list[ApiToken]
    auth_enabled: bool = Field(alias="authEnabled")
