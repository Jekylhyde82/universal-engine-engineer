"""Rank destinations for assets already universalized by the Engine.

This module does not screen third-party packages for compatibility or security.
Its input is a Universal Engine-native capability record produced by the
universal-upgrade process. Native standards are intrinsic to that process.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Set

WEIGHTS = {
    "function": 60,
    "complementarity": 20,
    "role_alignment": 10,
    "resource_fit": 10,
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


def score_candidate(native_asset: Dict[str, Any],
                    candidate: Dict[str, Any]) -> Dict[str, Any]:
    """Rank a native asset by functional ownership; do not re-audit its source."""
    asset_caps = _set(native_asset.get("native_capabilities",
                       native_asset.get("capabilities")))
    target_caps = _set(candidate.get("capabilities"))
    function = _ratio(asset_caps, target_caps)

    asset_complements = _set(native_asset.get("complements"))
    complementarity = _ratio(asset_complements, target_caps)

    asset_roles = _set(native_asset.get("roles"))
    target_roles = _set(candidate.get("roles"))
    role_alignment = _ratio(asset_roles, target_roles)

    resource_fit = 1.0 if candidate.get("resource_fit", True) else 0.0
    parts = {
        "function": function,
        "complementarity": complementarity,
        "role_alignment": role_alignment,
        "resource_fit": resource_fit,
    }
    score = round(sum(WEIGHTS[key] * value for key, value in parts.items()), 2)

    blockers: List[str] = []
    if not native_asset.get("universalized", False):
        blockers.append("asset has not completed the universal-upgrade process")
    if not asset_caps:
        blockers.append("native capability declaration is missing")

    return {
        "target_id": candidate.get("target_id", "UNASSIGNED"),
        "score": score,
        "components": {key: round(value * 100, 2)
                       for key, value in parts.items()},
        "blockers": blockers,
        "recommendation": "UPGRADE_REQUIRED" if blockers else (
            "PLACE" if score >= 60 else "NEW_OWNER_OR_CANDIDATE"
        ),
    }


def rank_placements(native_asset: Dict[str, Any],
                    registry: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Rank registry destinations for a universalized native asset."""
    results = [score_candidate(native_asset, candidate)
               for candidate in registry]
    return sorted(results, key=lambda row: row["score"], reverse=True)
