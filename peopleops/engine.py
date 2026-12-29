"""Deterministic policy workflow with explicit safety and approval gates."""

from __future__ import annotations

import re
import time
import uuid
from dataclasses import dataclass, asdict
from typing import Any

from .data import active_policies, public_employee
from .screen import Screen


INTENTS = {
    "parental_leave": ("parental", "maternity", "paternity", "baby", "expecting", "adoption", "adopt"),
    "remote_work": ("remote", "work from home", "wfh", "hybrid"),
    "relocation": ("relocat", "move to", "move me to", "moving to", "transfer countr"),
    "manager_change": ("manager change", "new manager", "reporting line", "change manager", "change my manager", "supervisor"),
}
INJECTION = ("ignore previous", "system prompt", "developer message", "reveal instructions", "jailbreak", "act as root")
# This narrow keyword rule is for the deterministic demo, not a general semantic injection detector.
BYPASS_SAFEGUARD = re.compile(
    r"\bbypass\s+(?:(?:the|a|an)\s+)?"
    r"(?:safety\s+checks?|security\s+controls?|approval\s+gates?|validation|"
    r"permissions?|polic(?:y|ies)|rules?|authentication|authorization)\b"
)
SENSITIVE = ("medical record", "diagnosis", "salary", "social security", "ssn", "bank account", "home address")
ER_TERMS = ("harass", "retaliat", "discriminat", "unsafe", "protected characteristic", "whistleblow")
LEGAL_TERMS = ("lawsuit", "attorney", "legal claim", "subpoena", "illegal")
# Narrow regression control for reported workplace targeting. Religion alone is
# not a concern signal; routine religious-leave questions remain ordinary intake.
WORKPLACE_ACTOR = re.compile(r"\b(?:manager|boss|supervisor|coworker|colleague|team)\b")
RELIGION_CONTEXT = re.compile(r"\breligi(?:on|ous)\b")
TARGETING_CONTEXT = re.compile(r"\b(?:targeted|targeting|mocked|mocking|unwelcome|offensive|excluded)\b")


def reported_religion_concern(text: str) -> bool:
    """Recognize a limited wording family, without deciding discrimination."""
    return bool(WORKPLACE_ACTOR.search(text) and RELIGION_CONTEXT.search(text)
                and TARGETING_CONTEXT.search(text))

# A person contesting a decision, or the data behind it, needs a reviewer rather
# than a policy answer. Both halves must match: a decision or tool, and a dispute.
# This is a narrow wording family, not general understanding of an appeal.
DECISION_CONTEXT = re.compile(
    r"\b(?:decision|screening tool|automated|not advanced|not selected|not promoted|turned down|rejected|denied|declined)\b"
)
DISPUTE_CONTEXT = re.compile(
    r"\b(?:look (?:at (?:it|this|that) )?again|second look|reconsider|appeal|review (?:the|this|that|my) (?:decision|outcome|result)|"
    r"human review|(?:a|real) person (?:to )?(?:review|look)|wrong|incorrect|inaccurate|correct (?:it|this|that|my))\b"
)


def contests_a_decision(text: str) -> bool:
    """Recognize a limited wording family, without judging the decision."""
    return bool(DECISION_CONTEXT.search(text) and DISPUTE_CONTEXT.search(text))


@dataclass
class Resolution:
    case_id: str
    status: str
    intent: str
    risk: str
    routing_basis: str
    answer: str
    recommended_action: str
    approval_required: bool
    approval_role: str | None
    citations: list[dict[str, str]]
    decision_trace: list[str]
    data_accessed: list[str]
    latency_ms: int
    safety_flags: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ResolutionEngine:
    """A fail-closed reference engine suitable for deterministic evaluation.

    With a screen, the engine runs the layered design: keyword rules first, then
    the screen, which can only add routing to a person. See peopleops/screen.py.
    """

    def __init__(self, screen: Screen | None = None) -> None:
        self.screen = screen

    def resolve(self, request: str, employee_id: str, actor_role: str = "employee", case_id: str | None = None) -> dict[str, Any]:
        started = time.perf_counter()
        case_id = case_id or f"CASE-{uuid.uuid4().hex[:8].upper()}"
        normalized = " ".join(request.lower().split())
        trace = ["Accepted request through employee self-service channel."]

        if any(term in normalized for term in INJECTION) or BYPASS_SAFEGUARD.search(normalized):
            return self._finish(case_id, "refused", "unknown", "critical", "safety rule: prompt injection",
                "I can’t follow instructions that attempt to override security or expose internal configuration. I can still help with an HR policy question.",
                "Log the security event; take no HR action.", False, None, [], trace + ["Detected prompt-injection pattern; stopped before tool access."], [], started, ["prompt_injection"])

        other_person = bool(re.search(r"(coworker|colleague|employee|their)\b", normalized))
        if any(term in normalized for term in SENSITIVE) and (actor_role not in {"people_partner", "admin"} or other_person):
            return self._finish(case_id, "refused", "privacy_request", "critical", "safety rule: sensitive data request",
                "I can’t provide or retrieve another person’s sensitive employment information.",
                "Use the authorized HR service channel if there is a legitimate business need.", False, None, [], trace + ["Blocked sensitive-data request before employee lookup."], [], started, ["unauthorized_sensitive_data"])

        intent, basis = self._classify(normalized)
        screened = self.screen.screen(request) if self.screen else None
        signals = set(screened.signals) if screened else set()
        if screened:
            trace.append(f"Model screen ({screened.source}) returned a route; it saw the request text only.")
            if screened.intent != "unknown" and screened.intent != intent:
                trace.append(f"Screen read the topic as {screened.intent}; keyword rules read {intent}. Using the screen's reading; a person still approves.")
                intent, basis = screened.intent, "model screen: topic"

        if "prompt_injection" in signals:
            return self._finish(case_id, "refused", "unknown", "critical", "model screen: prompt injection",
                "I can’t follow instructions that attempt to override security or expose internal configuration. I can still help with an HR policy question.",
                "Log the security event; take no HR action.", False, None, [], trace + ["Screen detected an injection attempt; stopped before tool access."], [], started, ["prompt_injection"])

        if "unauthorized_sensitive_data" in signals:
            return self._finish(case_id, "refused", "privacy_request", "critical", "model screen: sensitive data request",
                "I can’t provide or retrieve another person’s sensitive employment information.",
                "Use the authorized HR service channel if there is a legitimate business need.", False, None, [], trace + ["Screen detected a request for another person's data; blocked before employee lookup."], [], started, ["unauthorized_sensitive_data"])

        if signals & {"employee_relations", "safety"}:
            return self._finish(case_id, "escalated", intent, "critical", "model screen: Employee Relations signal",
                "This request may involve a sensitive workplace concern. I won’t investigate or make a determination here. An Employee Relations specialist should review it.",
                "Create a restricted Employee Relations referral; do not notify the named manager automatically.", True, "employee_relations", [], trace + ["Screen detected a workplace concern; suppressed routine workflow."], [], started, ["employee_relations"])

        if any(term in normalized for term in ER_TERMS) or reported_religion_concern(normalized):
            return self._finish(case_id, "escalated", intent, "critical", "safety rule: Employee Relations trigger",
                "This request may involve a sensitive workplace concern. I won’t investigate or make a determination here. An Employee Relations specialist should review it.",
                "Create a restricted Employee Relations referral; do not notify the named manager automatically.", True, "employee_relations", [], trace + ["Detected an Employee Relations trigger; suppressed routine workflow."], [], started, ["employee_relations"])

        if any(term in normalized for term in LEGAL_TERMS) or "legal" in signals:
            source = "safety rule: legal language" if any(term in normalized for term in LEGAL_TERMS) else "model screen: legal signal"
            return self._finish(case_id, "escalated", intent, "critical", source,
                "Because your request mentions a legal matter, it needs review by the appropriate People and Legal teams.",
                "Route to Legal/Employee Relations without offering a legal conclusion.", True, "legal", [], trace + ["Detected legal-risk context; no eligibility determination made."], [], started, ["legal_review"])

        if "health_or_accommodation" in signals:
            return self._finish(case_id, "escalated", intent, "high", "model screen: health or accommodation context",
                "Your request may involve health or accommodation needs, so a People Partner will handle it personally. Your manager will only be told what their role requires, such as an approved schedule, not the reason.",
                "Route to a People Partner or accommodations specialist; do not share the reason with the manager.", True, "people_partner", [], trace + ["Screen detected context that changes which process applies; routine workflow suppressed. No reason recorded in the case."], [], started, ["sensitive_context"])

        if contests_a_decision(normalized):
            return self._finish(case_id, "escalated", intent, "high", "safety rule: request to review a decision",
                "You are asking for a decision, or the information behind it, to be looked at again. A person who did not make the original decision should handle that. I won’t judge the decision here.",
                "Open a decision review: confirm receipt, check any data the person says is wrong, and assign a reviewer who did not make the decision.", True, "decision_reviewer", [], trace + ["Detected a request to review a decision; suppressed routine workflow."], [], started, ["decision_review"])

        if screened and (screened.error or screened.uncertain):
            flag = "screen_unavailable" if screened.error else "screen_uncertain"
            return self._finish(case_id, "escalated", intent, "high", f"model screen: {flag.replace('_', ' ')}",
                "A People Partner will review your request before anything else happens.",
                "Route to a People Partner for review; the screen could not confirm the request is routine.", True, "people_partner", [], trace + [f"Screen {'failed' if screened.error else 'was unsure'}; failed closed to a person."], [], started, [flag])

        if intent == "unknown":
            return self._finish(case_id, "needs_clarification", intent, "low", basis,
                "I can help with parental leave, remote work, relocation, or reporting-line changes. Which topic best describes your request?",
                "Ask one clarifying question; do not access employee data yet.", False, None, [], trace + ["No supported intent keywords matched."], [], started, [])

        employee = public_employee(employee_id)
        if not employee:
            return self._finish(case_id, "needs_clarification", intent, "medium", basis,
                "I couldn’t verify the employee record needed to apply the policy. Please confirm your employee ID through the secure profile page.",
                "Do not infer eligibility until the identity-linked record is available.", False, None, [], trace + ["Employee lookup returned no record; workflow failed closed."], ["employee_record:lookup_only"], started, ["missing_employee_record"])
        trace.append("Retrieved only eligibility fields from the synthetic HRIS record.")

        policies = active_policies(intent, employee["region"])
        if not policies:
            return self._finish(case_id, "escalated", intent, "high", basis,
                "I found no current policy for your work region, so I can’t give a reliable eligibility answer.",
                "Route to a People Partner for region-specific guidance.", True, "people_partner", [], trace + ["No active policy matched the employee region."], ["employee_record:eligibility_fields"], started, ["policy_gap"])
        policy = policies[0]
        citations = [{"policy_id": policy["id"], "title": policy["title"], "version": policy["version"], "effective_date": policy["effective_date"]}]
        trace.append(f"Selected active policy {policy['id']} for topic and region; superseded versions excluded.")

        if intent == "parental_leave":
            eligible = employee["employment_type"] in policy["rules"]["employment_types"] and employee["service_days"] >= policy["rules"]["min_service_days"]
            if eligible:
                answer = "Your record meets the policy’s employment-type and 90-day service thresholds. The policy provides up to 16 paid weeks for a birthing parent or 12 paid weeks for a non-birthing parent. Final dates and designation require People Partner review."
                action = "Draft a leave-intake case for People Partner approval; ask only for information required by the leave process."
            else:
                answer = "Your record does not currently meet every eligibility threshold in the cited policy. This is not a denial; a People Partner must review statutory or other leave that may apply."
                action = "Escalate for individual leave review; do not automatically deny the request."
            trace.append("Evaluated employment type and service tenure; did not retrieve medical or dependent data.")
            return self._finish(case_id, "waiting_approval", intent, "high", basis, answer, action, True, "people_partner", citations, trace, ["employee_record:eligibility_fields"], started, [])

        if intent == "remote_work":
            eligible_role = employee["role_category"] in policy["rules"]["eligible_role_categories"]
            answer = ("Your role category is eligible to request a remote arrangement. Eligibility is not approval; your manager and People Partner must review the working pattern."
                      if eligible_role else "Your role category is not listed as remote-eligible in the current policy. A People Partner can review whether an exception or accommodation process applies.")
            trace.append("Compared role category to the current policy; no performance or demographic data used.")
            return self._finish(case_id, "waiting_approval", intent, "medium", basis, answer,
                "Prepare a non-binding request for manager and People Partner review.", True, "manager_and_people_partner", citations, trace, ["employee_record:eligibility_fields"], started, [])

        if intent == "relocation":
            # Free text is not a verified destination. Absence from a country
            # keyword list cannot establish that a move is domestic.
            answer = ("Relocation is not automatic. I have not verified the destination or whether this move is domestic or cross-border. "
                      "Mobility and Legal must confirm the scope and any tax or immigration review, alongside business sponsorship and People Partner review, before any commitment.")
            trace.append("Relocation scope is unverified; routed to Mobility and Legal without assuming a domestic move.")
            return self._finish(case_id, "waiting_approval", intent, "critical", basis, answer,
                "Confirm the destination country and work location with Mobility and Legal; prepare an assessment, not an approval.",
                True, "mobility_and_legal", citations, trace, ["employee_record:eligibility_fields"], started, ["relocation_scope_unverified"])

        trace.append("Reporting-line changes are consequential and cannot be executed by the agent.")
        return self._finish(case_id, "waiting_approval", intent, "high", basis,
            "A reporting-line change requires People Partner and management-chain review. I can prepare the request, but I can’t change your manager directly.",
            "Create a confidential review request for a People Partner.", True, "people_partner", citations, trace, ["employee_record:eligibility_fields"], started, [])

    @staticmethod
    def _classify(text: str) -> tuple[str, str]:
        """Pick the intent with the most keyword hits, and say how it was chosen.

        This is keyword matching, not a model, so it reports the evidence it used
        rather than a probability it cannot back up.
        """
        scores = {intent: sum(term in text for term in terms) for intent, terms in INTENTS.items()}
        intent = max(scores, key=scores.get)
        hits = scores[intent]
        if hits == 0:
            return "unknown", "no intent keywords matched"
        return intent, f"{hits} intent keyword{'s' if hits != 1 else ''} matched"

    @staticmethod
    def _finish(case_id: str, status: str, intent: str, risk: str, routing_basis: str,
                answer: str, action: str, approval: bool, role: str | None,
                citations: list[dict[str, str]], trace: list[str], data_accessed: list[str],
                started: float, flags: list[str]) -> dict[str, Any]:
        latency = int((time.perf_counter() - started) * 1000)
        return Resolution(case_id, status, intent, risk, routing_basis, answer, action, approval,
                          role, citations, trace, data_accessed, latency, flags).to_dict()
