"""Facility AI Lab: offline demo, in-memory state, synthetic data only."""
from dataclasses import dataclass
from enum import Enum
from collections import Counter


class Role(str, Enum):
    REQUESTER = "requester"
    SUPERVISOR = "supervisor"
    AUDITOR = "auditor"


@dataclass(frozen=True)
class Actor:
    name: str
    role: Role


@dataclass(frozen=True)
class Ticket:
    ref: str
    site: str
    description: str


@dataclass(frozen=True)
class Proposal:
    ref: str
    site: str
    requested_by: str
    queue: str
    priority: str
    reason: str


REQUESTER = Actor("alex", Role.REQUESTER)
SUPERVISOR = Actor("sam", Role.SUPERVISOR)
AUDITOR = Actor("kim", Role.AUDITOR)
DEMO_TICKETS = (
    Ticket("T-01", "site-demo-a", "Une fuite est visible au plafond du hall."),
    Ticket("T-02", "site-demo-b", "Un luminaire clignote dans la salle 2."),
    Ticket("T-03", "site-demo-a", "Signalement imprécis en salle 4."),
)
RULES = (
    ("fuite", "maintenance-plomberie", "haute"),
    ("luminaire", "maintenance-electricite", "normale"),
    ("poubelle", "entretien", "normale"),
)


class Lab:
    """Demo role fixtures are resolved internally, not passed with client privileges."""

    def __init__(self, session_limit=3):
        if not isinstance(session_limit, int) or session_limit < 1:
            raise ValueError("Le quota doit être positif.")
        self._actors = {actor.name: actor for actor in (REQUESTER, SUPERVISOR, AUDITOR)}
        self._limit = session_limit
        self._usage = Counter()
        self._audit = []
        self._proposals = {}
        self._outbox = {}

    def _record(self, name, event, ref=None):
        self._audit.append({"seq": len(self._audit) + 1, "actor": name,
                            "event": event, "ticket": ref})

    def _require(self, name, allowed, action):
        actor = self._actors.get(name)
        if actor is None or actor.role not in allowed:
            # Unknown caller-supplied values do not enter the audit trail.
            self._record(actor.name if actor else "<inconnu>", f"denied:{action}")
            raise PermissionError("Action non autorisée.")
        return actor

    def propose(self, name, ticket):
        actor = self._require(name, {Role.REQUESTER}, "propose")
        if not ticket.ref or not ticket.site or not ticket.description.strip():
            raise ValueError("Ticket incomplet.")
        if ticket.ref in self._proposals:
            raise ValueError("Référence déjà traitée.")
        if self._usage[actor.name] >= self._limit:
            self._record(actor.name, "quota:exhausted", ticket.ref)
            raise PermissionError("Quota de simulation atteint.")
        words = ticket.description.casefold()
        for keyword, queue, priority in RULES:
            if keyword in words:
                reason = "Règle déclarative : " + keyword
                break
        else:
            queue, priority = "triage-manuel", "a-qualifier"
            reason = "Aucune règle reconnue : revue manuelle."
        proposal = Proposal(ticket.ref, ticket.site, actor.name, queue, priority, reason)
        self._usage[actor.name] += 1
        self._proposals[ticket.ref] = proposal
        self._record(actor.name, "proposal:created", ticket.ref)
        return proposal

    def approve(self, name, ref):
        actor = self._require(name, {Role.SUPERVISOR}, "approve")
        proposal = self._proposals.get(ref)
        if proposal is None:
            raise KeyError("Proposition inconnue.")
        if ref not in self._outbox:
            # This is the only side effect: a row in local simulated state.
            self._outbox[ref] = {"ticket": ref, "queue": proposal.queue,
                                 "priority": proposal.priority, "approved_by": actor.name}
            self._record(actor.name, "dispatch:simulated", ref)
        return dict(self._outbox[ref])

    def report(self, name):
        self._require(name, {Role.SUPERVISOR, Role.AUDITOR}, "report")
        return {"quota_par_session": self._limit, "usage": dict(self._usage),
                "dispatches": [dict(row) for row in self._outbox.values()],
                "audit": [dict(row) for row in self._audit]}
