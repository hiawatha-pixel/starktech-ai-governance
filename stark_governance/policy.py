"""Pure, fail-closed evaluation; does not execute or authenticate actions."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from typing import Any, Literal, Iterable, Mapping

Risk = Literal["low", "medium", "high"]
Role = Literal["reviewer", "human"]

@dataclass(frozen=True)
class Proposal:
    action_id: str
    author: str
    risk: Risk
    payload: Mapping[str, Any]

@dataclass(frozen=True)
class Review:
    actor: str
    role: Role
    action_hash: str
    approve: bool
    reviewed_at: datetime

@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str
    action_hash: str | None = None
    reviewers: tuple[str, ...] = ()

def fingerprint(proposal: Proposal) -> str:
    """Hash proposal fields. Payload must use JSON-compatible types."""
    data = json.dumps(
        {"action_id": proposal.action_id, "author": proposal.author,
         "risk": proposal.risk, "payload": proposal.payload},
        sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False,
    )
    return sha256(data.encode("utf-8")).hexdigest()

def _valid_identity(value: object) -> bool:
    return isinstance(value, str) and bool(value) and value == value.strip()

def _aware(value: object) -> bool:
    return isinstance(value, datetime) and value.tzinfo is not None and value.utcoffset() is not None

def evaluate(
    proposal: Proposal, reviews: Iterable[Review], *,
    now: datetime | None = None, max_age: timedelta = timedelta(minutes=30),
) -> Decision:
    """Review records must originate from an authenticated, trusted identity layer."""
    now = datetime.now(timezone.utc) if now is None else now
    if not _aware(now) or not isinstance(max_age, timedelta) or max_age <= timedelta(0):
        return Decision(False, "invalid_review_window")
    if not _valid_identity(proposal.action_id) or not _valid_identity(proposal.author):
        return Decision(False, "invalid_proposal_identity")
    if proposal.risk not in ("low", "medium", "high"):
        return Decision(False, "invalid_risk")
    try:
        digest = fingerprint(proposal)
    except (ValueError, TypeError, OverflowError, RecursionError):
        return Decision(False, "invalid_payload")

    def deny(reason: str) -> Decision:
        return Decision(False, reason, digest)

    seen: set[str] = set()
    approved_roles: set[str] = set()
    for review in reviews:
        if not _valid_identity(review.actor) or review.actor == proposal.author:
            return deny("not_independent")
        if review.actor in seen:
            return deny("duplicate_reviewer")
        if review.role not in ("reviewer", "human"):
            return deny("invalid_role")
        if review.action_hash != digest:
            return deny("action_changed")
        if not _aware(review.reviewed_at) or not (now - max_age <= review.reviewed_at <= now):
            return deny("review_expired_or_future")
        if type(review.approve) is not bool or not review.approve:
            return deny("review_rejected")
        seen.add(review.actor)
        approved_roles.add(review.role)

    required = {"reviewer", "human"} if proposal.risk == "high" else {"reviewer"}
    if not required.issubset(approved_roles):
        return deny("missing_approval")
    return Decision(True, "approved", digest, tuple(sorted(seen)))
