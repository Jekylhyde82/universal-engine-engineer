"""Deterministic first-pass asset-to-architecture placement scorer.

Input is an asset record plus architecture registry candidates. The scorer ranks
candidate destinations; it never approves, installs, executes, or merges assets.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Set


WEIGHTS = {
    "function": 25,
    "interfaces": 15,
    "complementarity": 15,
    "dependencies": 10,
    "security": 15,
    "licence": 10,
    "maintenance": 5,
    "resources": 5,
}


def _set(value: Any) -> Set[str]:
    if value is None:
        return set()
    if isinstance(value, str):
        return {value.casefold()}
    return {str(item).casefold() for item in value}


def _ratio(left: Set[str], right: Set[str]) -> float:
    if not left:
        return 0.0
    return len(left & right) / len(left)


def score_candidate(asset: Dict[str, Any], candidate: Dict[str, Any]) -> Dict[str, Any]:
    """Return a 0-100 fit score, explicit blockers, and rationale."""
    asset_caps = _set(asset.get("capabilities"))
    target_caps = _set(candidate.get("capabilities"))
    interfaces = _ratio(_set(asset.get("interfaces")), _set(candidate.get("interfaces")))
    deps = _set(asset.get("dependencies"))
    supported_deps = _set(candidate.get("supported_dependencies"))
    dep_score = 1.0 if not deps else len(deps & supported_deps) / len(deps)

    function = _ratio(asset_caps, target_caps)
    complement = _ratio(target_caps - asset_caps, _set(asset.get("complements")))
    security = 1.0 if candidate.get("trust_boundary") == asset.get("trust_boundary") else 0.0
    licence = 1.0 if asset.get("licence") and asset.get("licence_status") == "verified" else 0.0
    maintenance = 1.0 if asset.get("maintenance_status") == "maintained" else 0.0
    resources = 1.0 if candidate.get("resource_fit") is True else 0.0

    parts = {
        "function": function,
        "interfaces": interfaces,
        "complementarity": complement,
        "dependencies": dep_score,
        "security": security,
        "licence": licence,
        "maintenance": maintenance,
        "resources": resources,
    }
    score = round(sum(WEIGHTS[key] * value for key, value in parts.items()), 2)

    blockers: List[str] = []
    if asset.get("licence_status") in {"incompatible", "unknown", "prohibited"}:
        blockers.append("licence is incompatible, unknown, or prohibited")
    if asset.get("security_status") in {"critical", "malicious", "unverified"}:
        blockers.append("security status blocks placement")
    if candidate.get("trust_boundary") != asset.get("trust_boundary"):
        blockers.append("trust-boundary mismatch requires security review")
    if asset.get("dependency_conflicts"):
        blockers.append("unresolved dependency conflict")
    if not asset.get("source_verified", False):
        blockers.append("source provenance is not verified")

    return {
        "target_id": candidate.get("target_id", "UNASSIGNED"),
        "score": score,
        "components": {key: round(value * 100, 2) for key, value in parts.items()},
        "blockers": blockers,
        "recommendation": "QUARANTINE" if blockers else (
            "EVALUATE" if score >= 60 else "LOW_FIT"
        ),
    }


def rank_placements(asset: Dict[str, Any],
                    registry: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Rank every registry candidate; return all results, including low-fit."""
    results = [score_candidate(asset, candidate) for candidate in registry]
    return sorted(results, key=lambda row: row["score"], reverse=True)
