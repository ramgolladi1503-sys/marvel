"""R16 creative-staging overlay. R15 source contracts remain authoritative for facts."""
from __future__ import annotations

import hashlib
from pathlib import Path


R16_SCHEMA = "LOREVERSE_R16_VISUAL_POLICY_1.0"
INDIVIDUAL_PREFLIGHT = "INDIVIDUAL_PREFLIGHT_REQUIRED"
SOURCE_CLARIFICATION = "SOURCE_CLARIFICATION_HOLD"
ART_STATUS = "PROVISIONAL_INTERPRETIVE_ART"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_policy(policy: dict, contracts: dict, r15_sha256: str,
                    provider_holds: set[str] | None = None,
                    flag_policy: dict | None = None) -> None:
    """Fail closed if R16 widens scope or weakens a retained restriction."""
    if policy.get("schemaVersion") != R16_SCHEMA or policy.get("supersedes") != "R15":
        raise ValueError("Invalid R16 schema or predecessor")
    if policy.get("r15ContractsSha256") != r15_sha256:
        raise ValueError("R16 is stale against R15 contracts")
    entries = policy.get("events", {})
    expected = {
        eid for eid, row in contracts.items()
        if row.get("source", {}).get("visible_set_policy", "").startswith(
            "Neutral production slate only")
    }
    # The versioned overlay is historical. New provider holds may apply to
    # existing entries without rewriting it. Eligibility still checks holds.
    holds = provider_holds or set()
    if set(entries) - expected or expected - set(entries) - holds:
        raise ValueError("R16 event overlay does not exactly match R15 neutral-slate scope")
    for eid, row in entries.items():
        if row.get("classification") != INDIVIDUAL_PREFLIGHT:
            raise ValueError("R16 must route each neutral-slate event to individual preflight: " + eid)
        if row.get("generationAuthorized") is not False:
            raise ValueError("R16 must not grant automatic generation: " + eid)
        if row.get("centralBeatSha256") != hashlib.sha256(
                contracts[eid]["source"]["source_detail"].encode()).hexdigest():
            raise ValueError("R16 source beat mismatch: " + eid)
    exceptions = policy.get("sourceClarificationHolds", {})
    if exceptions != {"w33-s3": {"classification": SOURCE_CLARIFICATION,
                                  "reason": "R15/source audit requires exact set, appearances, count and staging clarification."}}:
        raise ValueError("R16 must retain the w33-s3 clarification hold")
    if provider_holds is not None and not policy.get("preserveProviderSafetyHolds"):
        raise ValueError("R16 must preserve provider safety holds")
    if flag_policy is not None and not policy.get("preserveNoNationalFlags"):
        raise ValueError("R16 must preserve the no-national-flags rule")
    if policy.get("rightsStatus") != "UNVERIFIED" or policy.get("founderApproval") != "NONE":
        raise ValueError("R16 cannot grant rights clearance or founder approval")


def classification(event_id: str, policy: dict) -> str | None:
    """Return only R16's added event-state classification."""
    if event_id in policy.get("sourceClarificationHolds", {}):
        return SOURCE_CLARIFICATION
    entry = policy.get("events", {}).get(event_id)
    return entry.get("classification") if entry else None


def can_preflight(event_id: str, policy: dict, blocked: set[str],
                  generation_holds: set[str]) -> bool:
    """R16 opens review only; hard and provider holds always win."""
    return (classification(event_id, policy) == INDIVIDUAL_PREFLIGHT
            and event_id not in blocked and event_id not in generation_holds)
